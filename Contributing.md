# Contributing

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

This guide is for developers preparing pull requests. Start with the
[contributor guide](https://github.com/sergluka/venue-reader/blob/master/CONTRIBUTING.md). Discuss substantial changes
in an issue before implementation.

Use the [bug report form](https://github.com/sergluka/venue-reader/issues/new?template=bug_report.yml)
for reproducible problems and the [security policy](https://github.com/sergluka/venue-reader/blob/master/SECURITY.md)
for suspected vulnerabilities.

## Prepare a change

Create a branch from the default branch and keep the change focused. Use the
Rust toolchain in `rust-toolchain.toml`; Python 3 and Ruff are needed for tool
checks.

Protocol behavior, dictionaries and tests must come from public specifications
or independently created synthetic data. Include source links for protocol
changes. Do not submit private logs or dictionaries, even with names removed.
Keep the server independent of editor identity and adapt through advertised LSP
capabilities.

For behavior changes, add a regression test using observable LSP requests and
responses where practical. Update the affected README/wiki documentation.

Use single-line Conventional Commit messages, such as `fix: describe the fix`
or `feat: describe the feature`. Release notes are generated from commit messages.

## Run the checks

From the server checkout:

```sh
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
ruff check tools
python3 -m unittest discover -s tools
```

After dependency changes, run `cargo deny check` and update dependency notices:

```sh
cargo install cargo-about --version 0.9.3 --locked --features cli
cargo about generate --locked --fail about.hbs --output-file DEPENDENCY_LICENSES.txt
```

`about.toml` selects runtime dependencies across the supported targets. Bundled
FIX data attribution stays in `THIRD_PARTY_LICENSES.txt`.

## Generated files

When changing release-workflow configuration, edit `dist-workspace.toml` or
`.github/release-build-setup.yml`. Use the cargo-dist version specified in
`dist-workspace.toml` and regenerate the workflow:

```sh
dist generate
dist generate --check
```

Generated workflows must not be edited by hand.

## Check documentation changes

Keep the `venue-reader` and `venue-reader.wiki` checkouts next to each other.
Run these commands from the server checkout:

```sh
cargo test --manifest-path ../venue-reader.wiki/tests/Cargo.toml --locked
python3 ../venue-reader.wiki/tools/check_docs.py
cargo fmt --manifest-path ../venue-reader.wiki/tests/Cargo.toml --check
cargo clippy --manifest-path ../venue-reader.wiki/tests/Cargo.toml --locked --all-targets -- -D warnings
```

The Rust tests validate documentation examples against the server's configuration
parsers and defaults. The Python checker validates local links, anchors,
navigation and file layout. The server's normal `cargo test` does not run these
wiki checks.

Keep wiki fixture data in source files or non-Markdown formats. Markdown under
wiki test directories can appear as documentation pages.

## Open the pull request

Describe the problem, resulting behavior and checks you ran. Link the related
issue when there is one. Include a minimal synthetic reproduction for bug fixes
and identify affected documentation. Keep unrelated changes in separate pull
requests.
