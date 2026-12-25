//! Bounded import inventory, not a WebAssembly instruction validator or runtime.
use std::fmt;

#[derive(Debug, PartialEq, Eq)]
pub struct ScanError(pub &'static str);
impl fmt::Display for ScanError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str(self.0) }
}
impl std::error::Error for ScanError {}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ValueType { I32, I64, F32, F64, V128, FuncRef, ExternRef }
impl ValueType {
    pub fn name(self) -> &'static str {
        match self {
            Self::I32 => "i32", Self::I64 => "i64", Self::F32 => "f32", Self::F64 => "f64",
            Self::V128 => "v128", Self::FuncRef => "funcref", Self::ExternRef => "externref",
        }
    }
}
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct FunctionType { pub parameters: Vec<ValueType>, pub results: Vec<ValueType> }

#[derive(Debug, PartialEq, Eq)]
pub struct Memory {
    pub minimum_pages: u64,
    pub maximum_pages: Option<u64>,
    pub shared: bool,
    pub memory64: bool,
}
#[derive(Debug, PartialEq, Eq)]
pub struct Import {
    pub module: String,
    pub name: String,
    pub kind: &'static str,
    pub function_type: Option<u32>,
    pub function_signature: Option<FunctionType>,
    pub memory: Option<Memory>,
}

struct Reader<'a> { bytes: &'a [u8], position: usize }
impl<'a> Reader<'a> {
    fn new(bytes: &'a [u8]) -> Self { Self { bytes, position: 0 } }
    fn take(&mut self, n: usize) -> Result<&'a [u8], ScanError> {
        let end = self.position.checked_add(n).ok_or(ScanError("offset overflow"))?;
        let value = self.bytes.get(self.position..end).ok_or(ScanError("truncated module"))?;
        self.position = end;
        Ok(value)
    }
    fn byte(&mut self) -> Result<u8, ScanError> { Ok(self.take(1)?[0]) }
    fn leb(&mut self, bits: u32) -> Result<u64, ScanError> {
        let mut value = 0_u64;
        for shift in (0..bits).step_by(7) {
            let byte = self.byte()?;
            let payload = (byte & 0x7f) as u64;
            if bits - shift < 7 && payload >= (1_u64 << (bits - shift)) {
                return Err(ScanError("LEB128 overflow"));
            }
            value |= payload << shift;
            if byte & 0x80 == 0 { return Ok(value); }
        }
        Err(ScanError("LEB128 overflow"))
    }
    fn u32(&mut self) -> Result<u32, ScanError> { Ok(self.leb(32)? as u32) }
    fn text(&mut self) -> Result<String, ScanError> {
        let size = self.u32()? as usize;
        let bytes = self.take(size)?;
        if size > 4096 { return Err(ScanError("import name exceeds limit")); }
        std::str::from_utf8(bytes).map(str::to_owned).map_err(|_| ScanError("invalid UTF-8"))
    }
    fn value_types(&mut self, budget: &mut u32) -> Result<Vec<ValueType>, ScanError> {
        let count = self.u32()?;
        if count > 256 { return Err(ScanError("signature arity exceeds limit")); }
        *budget = budget.checked_sub(count).ok_or(ScanError("total type values exceed limit"))?;
        let mut values = Vec::with_capacity(count as usize);
        for _ in 0..count {
            values.push(match self.byte()? {
                0x7f => ValueType::I32, 0x7e => ValueType::I64,
                0x7d => ValueType::F32, 0x7c => ValueType::F64,
                0x7b => ValueType::V128, 0x70 => ValueType::FuncRef, 0x6f => ValueType::ExternRef,
                _ => return Err(ScanError("unsupported value type; refusing partial signature")),
            });
        }
        Ok(values)
    }
    fn memory(&mut self) -> Result<Memory, ScanError> {
        let flags = self.u32()?;
        if flags & !7 != 0 { return Err(ScanError("unsupported memory flags")); }
        let memory64 = flags & 4 != 0;
        let shared = flags & 2 != 0;
        if shared && flags & 1 == 0 { return Err(ScanError("shared memory requires maximum")); }
        let bits = if memory64 { 64 } else { 32 };
        let minimum_pages = self.leb(bits)?;
        let maximum_pages = if flags & 1 != 0 { Some(self.leb(bits)?) } else { None };
        if maximum_pages.is_some_and(|max| max < minimum_pages) {
            return Err(ScanError("memory maximum below minimum"));
        }
        Ok(Memory { minimum_pages, maximum_pages, shared, memory64 })
    }
}

pub fn scan(bytes: &[u8]) -> Result<Vec<Import>, ScanError> {
    if bytes.len() > 64 * 1024 * 1024 { return Err(ScanError("module exceeds 64 MiB limit")); }
    let mut reader = Reader::new(bytes);
    if reader.take(8)? != b"\0asm\x01\0\0\0" { return Err(ScanError("invalid Wasm header")); }
    let mut imports = Vec::new();
    let mut types = Vec::new();
    let mut seen_types = false;
    let mut seen = false;
    while reader.position < bytes.len() {
        let id = reader.byte()?;
        let size = reader.u32()? as usize;
        let section = reader.take(size)?;
        if id == 1 {
            if seen_types || seen { return Err(ScanError("duplicate or out-of-order type section")); }
            seen_types = true;
            let mut section = Reader::new(section);
            let count = section.u32()?;
            if count > 16384 { return Err(ScanError("function type count exceeds limit")); }
            let mut budget = 65536;
            for _ in 0..count {
                if section.byte()? != 0x60 { return Err(ScanError("unsupported type form; refusing partial inventory")); }
                types.push(FunctionType { parameters: section.value_types(&mut budget)?, results: section.value_types(&mut budget)? });
            }
            if section.position != section.bytes.len() { return Err(ScanError("trailing type bytes")); }
            continue;
        }
        if id != 2 { continue; }
        if seen { return Err(ScanError("duplicate import section")); }
        seen = true;
        let mut section = Reader::new(section);
        let count = section.u32()?;
        if count > 4096 { return Err(ScanError("import count exceeds limit")); }
        for _ in 0..count {
            let module = section.text()?;
            let name = section.text()?;
            let (kind, function_type, memory) = match section.byte()? {
                0 => ("function", Some(section.u32()?), None),
                2 => ("memory", None, Some(section.memory()?)),
                _ => return Err(ScanError("unsupported import kind; refusing partial inventory")),
            };
            let function_signature = match function_type {
                Some(index) => Some(types.get(index as usize).ok_or(ScanError("function type index out of bounds"))?.clone()),
                None => None,
            };
            imports.push(Import { module, name, kind, function_type, function_signature, memory });
        }
        if section.position != section.bytes.len() { return Err(ScanError("trailing import bytes")); }
    }
    Ok(imports)
}

#[cfg(test)]
mod tests {
    use super::*;
    fn module(payload: &[u8]) -> Vec<u8> {
        let mut result = b"\0asm\x01\0\0\0".to_vec();
        result.extend_from_slice(&[2, payload.len() as u8]);
        result.extend_from_slice(payload);
        result
    }
    #[test]
    fn scans_memory64_without_allocating_guest_memory() {
        let bytes = module(&[1, 3, b'e', b'n', b'v', 6, b'm', b'e', b'm', b'o', b'r', b'y', 2, 5, 1, 2]);
        let imports = scan(&bytes).unwrap();
        let memory = imports[0].memory.as_ref().unwrap();
        assert!(memory.memory64);
        assert_eq!(memory.minimum_pages, 1);
        assert_eq!(memory.maximum_pages, Some(2));
    }
    #[test]
    fn rejects_truncated_and_overflowing_sections() {
        assert!(scan(b"\0asm\x01\0\0\0\x02\x10\x00").is_err());
        assert!(scan(b"\0asm\x01\0\0\0\x02\xff\xff\xff\xff\x1f").is_err());
    }
    #[test]
    fn refuses_unknown_import_kind_instead_of_skipping() {
        assert!(scan(&module(&[1, 0, 0, 1])).is_err());
    }
    #[test]
    fn rejects_shared_memory_without_maximum() {
        assert!(Reader::new(&[2, 1]).memory().is_err());
    }
    #[test]
    fn rejects_memory64_overflow() {
        assert!(Reader::new(&[0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 2]).leb(64).is_err());
    }
    #[test]
    fn rejects_duplicate_import_section() {
        let mut bytes = module(&[0]);
        bytes.extend_from_slice(&[2, 1, 0]);
        assert!(scan(&bytes).is_err());
    }
    fn typed_module(types: &[u8], imports: &[u8]) -> Vec<u8> {
        let mut bytes = b"\0asm\x01\0\0\0".to_vec();
        for (id, payload) in [(1, types), (2, imports)] {
            assert!(payload.len() < 128);
            bytes.extend_from_slice(&[id, payload.len() as u8]);
            bytes.extend_from_slice(payload);
        }
        bytes
    }
    const FUNCTION_IMPORT: &[u8] = &[1, 1, b'm', 1, b'f', 0, 0];
    #[test]
    fn resolves_integer_signature_without_instantiating_module() {
        let imports = scan(&typed_module(&[1, 0x60, 2, 0x7e, 0x7f, 1, 0x7f], FUNCTION_IMPORT)).unwrap();
        assert_eq!(imports[0].function_signature, Some(FunctionType {
            parameters: vec![ValueType::I64, ValueType::I32], results: vec![ValueType::I32],
        }));
    }
    #[test]
    fn resolves_vector_float_and_simple_reference_types() {
        let imports = scan(&typed_module(&[1, 0x60, 5, 0x7b, 0x7d, 0x7c, 0x70, 0x6f, 0], FUNCTION_IMPORT)).unwrap();
        let signature = imports[0].function_signature.as_ref().unwrap();
        assert_eq!(signature.parameters.iter().map(|v| v.name()).collect::<Vec<_>>(),
                   vec!["v128", "f32", "f64", "funcref", "externref"]);
        assert!(signature.results.is_empty());
    }
    #[test]
    fn rejects_missing_type_table_and_invalid_type_index() {
        assert!(scan(&module(FUNCTION_IMPORT)).is_err());
        let mut imports = FUNCTION_IMPORT.to_vec();
        *imports.last_mut().unwrap() = 1;
        assert!(scan(&typed_module(&[1, 0x60, 0, 0], &imports)).is_err());
    }
    #[test]
    fn rejects_unsupported_type_form_and_value_type() {
        assert!(scan(&typed_module(&[1, 0x4e], FUNCTION_IMPORT)).is_err());
        assert!(scan(&typed_module(&[1, 0x60, 1, 0x63, 0], FUNCTION_IMPORT)).is_err());
    }
    #[test]
    fn enforces_arity_and_total_type_value_budgets() {
        assert!(Reader::new(&[0x81, 2]).value_types(&mut 65536).is_err());
        assert!(Reader::new(&[1, 0x7f]).value_types(&mut 0).is_err());
    }
    #[test]
    fn rejects_duplicate_out_of_order_and_trailing_type_sections() {
        let mut bytes = typed_module(&[1, 0x60, 0, 0], FUNCTION_IMPORT);
        bytes.extend_from_slice(&[1, 1, 0]);
        assert!(scan(&bytes).is_err());
        let mut bytes = module(&[0]);
        bytes.extend_from_slice(&[1, 1, 0]);
        assert!(scan(&bytes).is_err());
        assert!(scan(&typed_module(&[0, 0], &[0])).is_err());
    }
}
