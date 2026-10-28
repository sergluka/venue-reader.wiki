# Contributing

[Home](Home.md)

Issues and pull requests are welcome. Include the server/editor versions,
reproduction steps, expected behavior, and a minimal synthetic sample.
Discuss substantial changes before implementation.

Start with the [contributor guide](../venue-reader/CONTRIBUTING.md) and use the
[bug report form](https://github.com/sergluka/venue-reader/issues/new?template=bug_report.yml)
for reproducible problems. Report suspected vulnerabilities through the
[security policy](../venue-reader/SECURITY.md).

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

`dependency-checks.yml` shares the pinned cargo-deny check between normal CI
and a Monday 06:17 UTC schedule. The scheduled run checks for newly reported
advisories even when the source has not changed. Scheduled runs start from the
default branch after the workflow is delivered there.

Dependabot checks Cargo and GitHub Actions on Mondays at 07:17 UTC. It groups
minor/patch version updates by ecosystem and leaves major updates separate.
Review each update before merging; auto-merge is not part of this setup. For
Cargo changes, regenerate dependency notices. For generated release-workflow
Actions, update the matching pins in dist-workspace.toml and regenerate the
workflow so dist generate --check continues to pass.

## Release packaging

Release builds use the pinned Rust toolchain and Cargo.lock. The four targets,
archive formats, notices, and runner labels are in `dist-workspace.toml`.
Generated workflows must not be edited by hand.

The configuration-check workflow keeps tool versions, download targets and
SHA-256 pins together in its top-level `env` section. Update a version and its
verified upstream checksum together; keep the cargo-dist version consistent with
`dist-workspace.toml`. Tool installation remains inline Bash.

Install the pinned maintainer tools:

```sh
cargo install cargo-dist --version 0.33.1 --locked
cargo install cargo-about --version 0.9.3 --locked
cargo install cargo-release --version 1.1.7 --locked
```

Check that `dist --version` reports `cargo-dist 0.33.1`. Regenerate dependency
licences after changing Cargo.lock, dependency features, or supported targets:

```sh
cargo about generate --locked --fail about.hbs --output-file DEPENDENCY_LICENSES.txt
```

`about.toml` covers runtime dependencies across all four targets. Bundled FIX
metadata keeps its separate attribution in `THIRD_PARTY_LICENSES.txt`. Every
binary archive includes both files, LICENSE, and NOTICE.

Regenerate the release workflow after changing dist configuration or
`.github/release-build-setup.yml`, then check it:

```sh
dist generate
dist generate --check
dist plan --output-format=json
```

Build an archive locally for a selected target:

```sh
dist build --artifacts=local --target x86_64-unknown-linux-gnu
```

The archive and its SHA-256 file are written to `target/distrib/`. Local builds
do not prove that macOS or Windows artifacts work; those need native CI checks.
These commands do not publish a release. Commits, pushes, release tags, and
publication require explicit owner permission. The repository remains private
until the final publication stage.

### Prepare a release

Keep curated notes in CHANGELOG.md under `Unreleased`. The two standard
`pre-release-replacements` in `release.toml` create the stable version heading
and UTC date, then restore an empty Unreleased heading for later changes.
Prereleases keep the notes in Unreleased; cargo-dist can use them for RC notes.

From a clean server checkout, preview the first stable release:

```sh
cargo release 0.1.0
```

This is cargo-release's default dry-run: it previews version/changelog changes
and tag `v0.1.0` without changing files or creating commits/tags. Dirty checkouts
are rejected. `release.toml` sets `publish = false` and `push = false`; registry
publication remains owned by the GitHub Release pipeline. The pre-release hook
regenerates dependency notices during actual preparation and skips the dry-run.

Actual preparation with `--execute` creates local commits and tags and requires
explicit owner permission. A later push needs separate permission. Review the
prepared changelog and run `dist plan` before approving the release. Cargo-dist
checks which package version the tag selects, creates archives/installers and
includes the curated changelog in its release body. Keep checks against the
actual extracted binaries in the archive gate.

### Source and archive gates

`source-gate.yml` reuses the existing CI checks, release configuration check
and source-package check. Standalone CI runs on branch pushes and pull requests; release tags call
it through cargo-dist without a second standalone tag run. Source and archive
gates use read-only repository permissions, and their Actions use commit pins.

`check-package.yml` runs `cargo package --locked` and retains the `.crate` as a
CI artifact. Cargo creates and extracts the package, then builds it to verify
its contents. The package includes source, XML dictionaries/provenance, JSON
schemas, tests/fixtures, README/changelog and licence/notice files; local
instructions and workflow configuration are excluded.

The regular CI workflow also runs `cargo check --locked --all-targets` on the
minimum Rust version declared in Cargo.toml. A two-component version such as
1.91 selects 1.91.0 explicitly. Full tests stay in the existing platform matrix.
Installation from an extracted crate and installed-binary stdio smoke are
separate first-release acceptance checks, not repeated by the package workflow.
Repeat them for the final release candidate; actual registry installation waits
for the final publication stage.

`verify-archives.yml` uses the four native runners from cargo-dist's plan. It
checks each downloaded archive's SHA-256, executable, README, changelog and licence/notice
files, plus Unix execute permissions. It builds the existing stdio test harness
and runs it against the extracted executable before the host job can proceed.

To exercise a Linux archive locally from the server checkout, extract it first:

```sh
mkdir -p /tmp/venue-reader-archive-check
tar -xzf target/distrib/venue-reader-x86_64-unknown-linux-gnu.tar.gz --strip-components=1 -C /tmp/venue-reader-archive-check
VENUE_READER_TEST_BINARY=/tmp/venue-reader-archive-check/venue-reader cargo test --locked --test stdio_e2e release_artifact_smoke -- --exact
```

The smoke checks the version, initialize/serverInfo, hover, CodeLens resolution,
required custom-command capabilities, decoded fields and shutdown/exit using a
synthetic FIX message. CLI and exit waits are bounded by five seconds; LSP waits
are bounded by ten seconds. An explicit missing binary path fails rather than
falling back to Cargo's executable. Ordinary tests without the environment
variable still use Cargo's binary. CI requires the override before artifact smoke.

These are archive gates. Native macOS/Windows execution still needs hosted CI;
generated-installer and published-registry acceptance remain separate release gates.

`verify-installers.yml` downloads the current target archive and generated
installer scripts from workflow artifacts. Each native shell runs its stock
installer against local `file://` archives and installs into the runner's temporary
directory without profile/PATH changes. A shared step runs the same stdio smoke
against the installed executable. Its four native runners come from the dist
plan; Windows uses Windows PowerShell. Local file checks do not prove real GitHub
download URLs or private-release authentication.

The installer check uses the custom publish-job phase, which runs after global
artifacts and the host gate. With `github-release = "announce"`, the GitHub Release
is created only after successful installer checks. `publish-prereleases = true`
keeps those checks active for RC tags. These are read-only validation jobs;
registry upload remains a separate final-stage gate. Ordinary PR archive checks
stay in verify-archives.yml. Native macOS/Windows installer execution still needs
hosted CI; local Linux results do not complete platform acceptance.

### Installer artifacts

`dist-workspace.toml` enables `shell` and `powershell` installers. After the native
archive builds, the global build generates `venue-reader-installer.sh` and
`venue-reader-installer.ps1` in `target/distrib/`:

```sh
dist build --artifacts=global --output-format=json
```

Collect every native build's `*-dist-manifest.json` into `target/distrib/` before
this step. The shell installer obtains archive checksums from those manifests;
a plan alone does not contain the built payload hashes. Use actual native
artifacts and manifests for acceptance, not invented cross-platform checksums.

The scripts install to `~/.local/bin` without needing Cargo. Test with
`VENUE_READER_UNMANAGED_INSTALL` and `VENUE_READER_NO_MODIFY_PATH=1` to avoid
changing the test machine's profiles or user PATH. Override the artifact base
URL with `VENUE_READER_DOWNLOAD_URL` when testing an isolated download server.
The scripts also accept `VENUE_READER_GITHUB_TOKEN`; authenticated private GitHub
release downloads still require separate acceptance before publication.

Use the standard cargo-dist 0.33.1 installers. Shell skips SHA-256 verification
when `sha256sum` is absent, and PowerShell does not check archive hashes. These
are accepted upstream limitations; do not maintain a custom installer patch.
README documents explicit manual archive verification. Revisit the limitations
when a released cargo-dist version addresses them; track
[upstream checksum support](https://github.com/axodotdev/cargo-dist/issues/2397).

Archive checksum checks in CI and native installation smoke remain release
gates. Do not require the stock installers to reject corrupt payloads where
upstream skips verification. Generating scripts or passing a Linux-only smoke
check does not prove native macOS/Windows installation.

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
Canonical GitHub wiki links are checked against the sibling wiki pages and
anchors locally, so the same README works in source packages and on GitHub.

When server behavior changes, update the matching wiki page and run these checks
against that server checkout. The server's normal `cargo test` does not check
the wiki. Hosted wiki CI is not configured yet.

Do not add Markdown files under wiki test directories. They can appear as wiki
pages. Keep test data in source files or non-markup fixture formats.

Keep the local `AGENTS.md` ignored and untracked. Never stage, commit, or publish
it, including with `git add -f`.
