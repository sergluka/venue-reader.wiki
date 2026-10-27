# Contributing

[Home](Home.md)

Issues and pull requests are welcome. Include the server/editor versions,
reproduction steps, expected behavior, and a minimal synthetic sample.
Discuss substantial changes before implementation.

Protocol behavior, dictionaries, and test cases must come from public
specifications or independently created synthetic data. Include source links
for protocol changes; do not submit private logs or dictionaries.
Keep server behavior independent of editor identity and adapt through
advertised LSP capabilities.

Run the repository checks before submitting changes:

```sh
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
ruff check tools
python3 -m unittest discover -s tools
```

Run `cargo deny check` after dependency changes.

## Check the documentation

Keep the `venue-reader` and `venue-reader.wiki` checkouts next to each other. Run these
commands from `venue-reader`:

```sh
cargo test --manifest-path ../venue-reader.wiki/tests/Cargo.toml --locked
python3 ../venue-reader.wiki/tools/check_docs.py
cargo fmt --manifest-path ../venue-reader.wiki/tests/Cargo.toml --check
cargo clippy --manifest-path ../venue-reader.wiki/tests/Cargo.toml --locked --all-targets -- -D warnings
```

The Rust tests read the wiki pages and the server README. They check the
examples against the server's real configuration parsers. They also compare the documented defaults with
`Config::default()`. The Python check validates local links, anchors, navigation,
and file-layout rules. Missing checkouts are errors, not skipped checks.

When server behavior changes, update the matching wiki page and run these checks
against that server checkout. The server's normal `cargo test` does not check
the wiki. Hosted wiki CI is not configured yet.

Do not add Markdown files under wiki test directories. They can appear as wiki
pages. Keep test data in source files or non-markup fixture formats.

Keep the local `AGENTS.md` ignored and untracked. Never stage, commit, or publish
it, including with `git add -f`.
