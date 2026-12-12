use std::{collections::HashSet, env, fs, path::Path};

fn main() {
    println!("cargo::rerun-if-changed=leetcode");
    println!("cargo::rerun-if-changed=codeforces");

    let out_dir = env::var("OUT_DIR").expect("OUT_DIR not set");
    let manifest_dir = env::var("CARGO_MANIFEST_DIR").expect("CARGO_MANIFEST_DIR not set");
    let mut code = String::new();
    let mut seen = HashSet::new();

    // Mirror the Makefile: LeetCode files omit `struct Solution;` while Codeforces files are standalone.
    for (dir, prefix, with_solution) in [("leetcode", "lc", true), ("codeforces", "cf", false)] {
        let dir_path = Path::new(&manifest_dir).join(dir);
        let Ok(entries) = fs::read_dir(&dir_path) else {
            continue;
        };

        let mut files: Vec<_> = entries
            .filter_map(|e| e.ok().map(|e| e.path()))
            .filter(|p| p.extension().and_then(|s| s.to_str()) == Some("rs"))
            .collect();
        files.sort();

        for path in files {
            let stem = path.file_stem().unwrap().to_string_lossy();
            let sanitized: String = stem
                .chars()
                .map(|c| if c.is_ascii_alphanumeric() { c } else { '_' })
                .collect();

            let mut mod_name = format!("{prefix}_{sanitized}");
            let mut suffix = 1usize;
            while !seen.insert(mod_name.clone()) {
                mod_name = format!("{prefix}_{sanitized}_{suffix}");
                suffix += 1;
            }

            code.push_str(&format!("#[allow(dead_code)]\nmod {mod_name} {{\n"));
            if with_solution {
                code.push_str("    pub struct Solution;\n");
            }
            code.push_str(&format!("    include!({:?});\n}}\n", path.to_string_lossy()));
        }
    }

    fs::write(Path::new(&out_dir).join("solutions.rs"), code)
        .expect("failed to write solutions.rs");
}
