use std::io::Read;
use unkernel_core::wasm_manifest::scan;

fn quoted(value: &str) -> String {
    let mut out = String::from("\"");
    for character in value.chars() {
        match character {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            c if c.is_control() => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}
fn run() -> Result<(), Box<dyn std::error::Error>> {
    let path = std::env::args_os().nth(1).ok_or("usage: wasm-manifest MODULE.wasm")?;
    let mut bytes = Vec::new();
    std::fs::File::open(path)?.take(64 * 1024 * 1024 + 1).read_to_end(&mut bytes)?;
    let imports = scan(&bytes)?;
    println!("{{\"scanner_only\":true,\"imports\":[");
    for (index, import) in imports.iter().enumerate() {
        if index > 0 { println!(","); }
        print!("{{\"module\":{},\"name\":{},\"kind\":{}", quoted(&import.module), quoted(&import.name), quoted(import.kind));
        if let Some(kind) = import.function_type { print!(",\"function_type_index\":{kind}"); }
        if let Some(signature) = &import.function_signature {
            let parameters = signature.parameters.iter().map(|value| quoted(value.name())).collect::<Vec<_>>().join(",");
            let results = signature.results.iter().map(|value| quoted(value.name())).collect::<Vec<_>>().join(",");
            print!(",\"function_signature\":{{\"parameters\":[{parameters}],\"results\":[{results}]}}");
        }
        if let Some(memory) = &import.memory {
            let maximum = memory.maximum_pages.map(|m| quoted(&m.to_string())).unwrap_or_else(|| "null".into());
            print!(",\"memory\":{{\"minimum_pages\":{},\"maximum_pages\":{},\"shared\":{},\"memory64\":{}}}",
                quoted(&memory.minimum_pages.to_string()), maximum, memory.shared, memory.memory64);
        }
        print!("}}");
    }
    println!("]}}");
    Ok(())
}
fn main() {
    if let Err(error) = run() {
        eprintln!("{error}");
        std::process::exit(1);
    }
}
