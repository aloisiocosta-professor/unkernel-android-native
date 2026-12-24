//! Native host bootstrap. Does not execute WebAssembly or boot Linux.
pub mod wasm_manifest;
use std::ffi::{c_char, CStr};
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::Path;
use std::sync::Mutex;

static PROBE_LOCK: Mutex<()> = Mutex::new(());
const MAGIC: &[u8; 8] = b"UKNPROBE";

/// Persist an incrementing diagnostic counter. Never touches a guest disk.
/// Returns -2 on I/O failure and -3 on invalid existing state.
fn probe(directory: &Path) -> Result<i64, i64> {
    let _guard = PROBE_LOCK.lock().map_err(|_| -4_i64)?;
    let state = directory.join("native-probe.bin");
    let previous = match File::open(&state) {
        Ok(mut file) => {
            let mut bytes = Vec::new();
            Read::by_ref(&mut file).take(17).read_to_end(&mut bytes).map_err(|_| -2_i64)?;
            if bytes.len() != 16 || &bytes[..8] != MAGIC {
                return Err(-3);
            }
            u64::from_le_bytes(bytes[8..16].try_into().map_err(|_| -3_i64)?)
        }
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => 0,
        Err(_) => return Err(-2),
    };
    let next = previous.checked_add(1).filter(|n| *n <= i64::MAX as u64).ok_or(-3_i64)?;
    let temporary = directory.join("native-probe.pending");
    // An interrupted previous write can be replaced: only `state` is committed.
    let mut file = OpenOptions::new().create(true).truncate(true).write(true)
        .open(&temporary).map_err(|_| -2_i64)?;
    file.write_all(MAGIC).map_err(|_| -2_i64)?;
    file.write_all(&next.to_le_bytes()).map_err(|_| -2_i64)?;
    file.sync_all().map_err(|_| -2_i64)?;
    drop(file);
    fs::rename(&temporary, &state).map_err(|_| -2_i64)?;
    File::open(directory).and_then(|d| d.sync_all()).map_err(|_| -2_i64)?;
    Ok(next as i64)
}

/// Run an actual Rust disk probe, not a guest command.
///
/// # Safety
/// `directory` must be null or point to a readable NUL-terminated UTF-8 string
/// that remains valid for this call. Caller must use an app-private directory.
#[no_mangle]
pub unsafe extern "C" fn unkernel_probe(directory: *const c_char) -> i64 {
    if directory.is_null() {
        return -1;
    }
    std::panic::catch_unwind(|| {
        // SAFETY: required by the function's public C ABI contract.
        let path = match unsafe { CStr::from_ptr(directory) }.to_str() {
            Ok(p) if !p.is_empty() => p,
            _ => return -1,
        };
        probe(Path::new(path)).unwrap_or_else(|code| code)
    }).unwrap_or(-4)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicU64, Ordering};
    static SEQUENCE: AtomicU64 = AtomicU64::new(0);

    struct Temp(std::path::PathBuf);
    impl Temp {
        fn new() -> Self {
            let path = std::env::temp_dir().join(format!("unkernel-{}-{}",
                std::process::id(), SEQUENCE.fetch_add(1, Ordering::Relaxed)));
            fs::create_dir(&path).unwrap();
            Self(path)
        }
    }
    impl Drop for Temp {
        fn drop(&mut self) { let _ = fs::remove_dir_all(&self.0); }
    }

    #[test]
    fn persists_between_independent_calls() {
        let temp = Temp::new();
        assert_eq!(probe(&temp.0), Ok(1));
        assert_eq!(probe(&temp.0), Ok(2));
        assert_eq!(fs::read(temp.0.join("native-probe.bin")).unwrap().len(), 16);
    }

    #[test]
    fn refuses_corrupt_state_without_overwriting_it() {
        let temp = Temp::new();
        let state = temp.0.join("native-probe.bin");
        fs::write(&state, b"corrupt").unwrap();
        assert_eq!(probe(&temp.0), Err(-3));
        assert_eq!(fs::read(state).unwrap(), b"corrupt");
    }

    #[test]
    fn ignores_uncommitted_temporary_file() {
        let temp = Temp::new();
        fs::write(temp.0.join("native-probe.pending"), b"interrupted").unwrap();
        assert_eq!(probe(&temp.0), Ok(1));
    }

    #[test]
    fn refuses_counter_overflow() {
        let temp = Temp::new();
        let mut bytes = MAGIC.to_vec();
        bytes.extend_from_slice(&u64::MAX.to_le_bytes());
        fs::write(temp.0.join("native-probe.bin"), bytes).unwrap();
        assert_eq!(probe(&temp.0), Err(-3));
    }

    #[test]
    fn null_pointer_returns_error() {
        assert_eq!(unsafe { unkernel_probe(std::ptr::null()) }, -1);
    }
}
