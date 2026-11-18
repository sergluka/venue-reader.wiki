use std::path::Path;

use serde_json::Value;
use venue_reader::config::Config;
use venue_reader::overrides::{modeline, parse_client, project};

fn wiki_root() -> std::path::PathBuf {
    if let Some(directory) = std::env::var_os("VENUE_READER_DOC_WIKI") {
        return directory.into();
    }
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .expect("wiki tests directory")
        .to_owned()
}

fn page(name: &str) -> String {
    std::fs::read_to_string(wiki_root().join(name))
        .unwrap_or_else(|error| panic!("cannot read {name}: {error}"))
}

fn readme() -> String {
    let server = std::env::var_os("VENUE_READER_DOC_SERVER")
        .map(std::path::PathBuf::from)
        .unwrap_or_else(|| {
            wiki_root()
                .parent()
                .expect("sibling checkout directory")
                .join("venue-reader")
        });
    let path = server.join("README.md");
    std::fs::read_to_string(&path)
        .unwrap_or_else(|error| panic!("cannot read {}: {error}", path.display()))
}

fn code_blocks(document: &str, language: &str) -> Vec<String> {
    let opening = format!("```{language}");
    let mut blocks = Vec::new();
    let mut current = None::<String>;
    for line in document.lines() {
        if let Some(block) = &mut current {
            if line == "```" {
                blocks.push(current.take().expect("open code block"));
            } else {
                block.push_str(line);
                block.push('\n');
            }
        } else if line == opening {
            current = Some(String::new());
        }
    }
    assert!(current.is_none(), "unclosed {language} code block");
    blocks
}

fn examples(language: &str) -> Vec<String> {
    let mut pages: Vec<_> = std::fs::read_dir(wiki_root())
        .expect("wiki directory")
        .map(|entry| entry.expect("wiki entry").path())
        .filter(|path| {
            path.is_file()
                && path
                    .extension()
                    .is_some_and(|extension| extension.to_string_lossy().eq_ignore_ascii_case("md"))
                && !path
                    .file_name()
                    .expect("file name")
                    .to_string_lossy()
                    .eq_ignore_ascii_case("AGENTS.md")
        })
        .collect();
    pages.sort();
    assert!(!pages.is_empty(), "wiki pages are required");
    pages
        .iter()
        .flat_map(|path| {
            let document = std::fs::read_to_string(path)
                .unwrap_or_else(|error| panic!("cannot read {}: {error}", path.display()));
            code_blocks(&document, language)
        })
        .collect()
}

#[test]
fn documentation_toml_examples_match_current_source_parsers() {
    let blocks = examples("toml");
    assert_eq!(blocks.len(), 11);
    let readme_blocks = code_blocks(&readme(), "toml");
    assert_eq!(readme_blocks.len(), 2);
    for example in blocks.into_iter().chain(readme_blocks) {
        // Dispatch on the project file name, which is fixed. The personal file's
        // location is not, so the example header must stay free to change.
        let header = format!("# {}", project::FILE_NAME);
        let parsed = if example.starts_with(&header) {
            project::parse(&example, Path::new("/work/.venue-reader.toml"))
                .expect("project example")
        } else {
            assert!(example.starts_with("# "), "{example}");
            venue_reader::config::user_file::parse(
                &example,
                Path::new("/home/test/.config/venue-reader/config.toml"),
            )
            .expect("personal defaults example")
        };
        assert!(
            parsed.layer.warnings.is_empty(),
            "{:?}",
            parsed.layer.warnings
        );
    }
}

#[test]
fn documentation_json_settings_match_the_global_parser() {
    for (blocks, expected) in [(examples("json"), 3), (code_blocks(&readme(), "json"), 0)] {
        let mut settings = 0;
        for example in blocks {
            let value: Value = serde_json::from_str(&example).expect("valid JSON example");
            if value.get("command").is_some() || value.get("jsonrpc").is_some() {
                continue;
            }
            let section = value.get("fix").cloned().unwrap_or(value);
            let parsed = parse_client(section).expect("global settings example");
            assert!(parsed.warnings.is_empty(), "{:?}", parsed.warnings);
            settings += 1;
        }
        assert_eq!(settings, expected);
    }
}

#[test]
fn wiki_defaults_match_the_complete_server_defaults() {
    let document = page("Configuration-Reference.md");
    let blocks = code_blocks(&document, "json");
    assert_eq!(blocks.len(), 1, "one canonical complete-defaults example");
    let example = &blocks[0];
    let documented: Value = serde_json::from_str(example).expect("valid defaults JSON");
    let mut defaults = venue_reader::overrides::public_config(&Config::default());
    for rule in venue_reader::rules::BUILTINS {
        defaults["diagnostics"]["rules"][rule.id()] = serde_json::json!({
            "enabled": true,
            "severity": rule.default_severity(),
        });
    }
    assert_eq!(documented, defaults);

    let blocks = code_blocks(&document, "toml");
    assert_eq!(blocks.len(), 1, "one canonical TOML defaults example");
    let parsed = venue_reader::config::user_file::parse(
        &blocks[0],
        Path::new("/home/test/.config/venue-reader/config.toml"),
    )
    .expect("valid personal TOML defaults");
    assert!(parsed.layer.warnings.is_empty());
    let resolved =
        venue_reader::overrides::merge(&[parsed.layer], venue_reader::rules::Registry::known_ids())
            .expect("TOML defaults resolve");
    assert!(resolved.warnings.is_empty());
    assert_eq!(
        venue_reader::overrides::public_config(&resolved.config),
        defaults
    );
}

#[test]
fn documentation_modelines_are_valid_together_at_one_level() {
    for blocks in [examples("text"), code_blocks(&readme(), "text")] {
        let modelines: Vec<_> = blocks
            .iter()
            .filter(|example| example.starts_with("# fix:"))
            .collect();
        assert_eq!(modelines.len(), 1, "one modeline example per source");
        let lines: Vec<_> = modelines[0].lines().map(str::as_bytes).collect();
        let layer = modeline::parse(&lines, "file:///work/example.fix");
        assert!(layer.warnings.is_empty(), "{:?}", layer.warnings);
        assert_eq!(
            layer.get("dictionary"),
            Some(&Value::String("FIX.4.4".into()))
        );
    }
}

#[test]
fn wiki_registration_examples_cover_each_binding_form() {
    let example = examples("toml")
        .into_iter()
        .find(|example| example.contains("name = \"custom-pair\""))
        .expect("binding examples");
    let parsed =
        project::parse(&example, Path::new("/work/.venue-reader.toml")).expect("project bindings");
    assert!(parsed.layer.warnings.is_empty());

    let entries = &parsed.layer.dictionaries;
    let named = |name: &str| {
        entries
            .iter()
            .find(|entry| entry.name == name)
            .expect("documented binding")
    };
    assert_eq!(
        named("custom44").path.as_deref(),
        Some("dict/custom-fix44.xml")
    );
    assert_eq!(
        named("custom-sp2").path.as_deref(),
        Some("dict/FIX50SP2.xml")
    );

    let pair = named("custom-pair");
    assert!(pair.path.is_none());
    assert_eq!(pair.transport.as_deref(), Some("dict/FIXT11.xml"));
    assert_eq!(pair.application.as_deref(), Some("dict/FIX50SP2.xml"));

    let family = named("custom-transport");
    assert!(family.path.is_none());
    assert_eq!(family.transport.as_deref(), Some("dict/FIXT11.xml"));
    assert!(family.application.is_none());
    assert!(family.application_version.is_none());

    let combined = named("combined");
    assert_eq!(combined.path.as_deref(), Some("dict/combined.xml"));
    assert_eq!(combined.application_version.as_deref(), Some("FIX.5.0SP2"));
    assert!(combined.extension_pack.is_none());
    assert!(combined.custom_version.is_none());

    let modern = named("fix44-latest");
    assert_eq!(modern.transport.as_deref(), Some("FIX.4.4"));
    assert_eq!(modern.application.as_deref(), Some("dict/latest.xml"));
    assert_eq!(modern.application_version.as_deref(), Some("FIX.Latest"));
    assert!(entries.iter().all(|entry| !entry.default));
}
