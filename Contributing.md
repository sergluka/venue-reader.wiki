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

## Add a diagnostic or repair

Every rule and typed diagnostic cause must declare whether it has a safe
automatic repair or needs user judgment, with a reason. Keep cause classification
exhaustive, including version-resolution causes; do not add a default that hides
new findings. Keep typed causes local to their rules and emit `Diag.kind` with
an explicit `DiagnosticKind { code, fixability }`. Codes and judgment reasons may
be static or owned strings; new kinds require no shared enum variant. Keep `Rule`
object-safe and public codes stable. Classify `ResolutionIssue` exhaustively in
the rule that reports it.

Register safe providers through the shared rule contract. Range quickfix and
source.fixAll then include them automatically; do not add a separate handler
allowlist or fix-all opt-in. Specify original-input eligibility, dependencies
and progress toward completion. A successful parse after editing is not enough
to prove that the edit preserves meaning. Disabled rules cannot be run indirectly
as dependencies and do not disable other repairs. With integrity disabled, body
repairs leave BodyLength(9) and CheckSum(10) untouched, even if their values become
stale. Body edits require every enabled finalizer to remain eligible before
and after composition, including missing or already incorrect envelope fields.

Each contributing provider must reduce its own automatic findings in its round;
once it contributes, its remaining count must never increase. Untouched providers
may gain newly exposed findings. This permits dependency chains while proving
termination without a round limit. `Provider::claims` identifies the original
occurrences an action may claim as repaired.

Add aggregate-repair coverage for every provider, including eligible and
ineligible inputs, disabled dependencies and a second request after applying the
edit. Check that new providers need no changes to the fix-all handler.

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

Run these commands from the wiki checkout:

```sh
python3 -m unittest discover -s tools
python3 tools/check_docs.py
python3 tools/check_docs_tests.py test --locked
python3 tools/check_docs_tests.py fmt --check
python3 tools/check_docs_tests.py clippy --locked --all-targets -- -D warnings
```

The tools select an adjacent `venue-reader` checkout. Use `--server /path/to/server`
or `VENUE_READER_DOC_SERVER` to select a different checkout. `--wiki` or
`VENUE_READER_DOC_WIKI` can select the documentation checkout. Command-line
options take precedence over environment variables.

For a workspace with `repos/` and `workspaces/<task>/`, selection is explicit
override, then the selected feature checkout, then `repos/`. Feature context
comes from the current directory when inside `workspaces/<task>/`, otherwise
from the script checkout. A present but invalid selection is an error; it does
not fall back. Both tools print the selected paths. No dependency worktree or
symlink is needed.

The Cargo runner uses a temporary manifest and a copy of `tests/Cargo.lock`.
It reads the original test sources and selected wiki pages, and keeps build
output under `tests/target/` unless `CARGO_TARGET_DIR` is set. The checked-in
manifest and lockfile are not rewritten. If dependencies change, update the
checked-in lockfile before running locked checks.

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
