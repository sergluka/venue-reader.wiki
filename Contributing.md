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
cargo install cargo-about --version 0.9.3 --locked --features cli
cargo install cargo-release --version 1.1.7 --locked
cargo install git-cliff --version 2.14.2 --locked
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
These commands build artifacts without publishing a release.

### Create a release

Use a clean checkout containing the changes to release. Commit messages follow
Conventional Commits: `feat` entries become Added, `fix` entries become Fixed,
and `perf` entries become Performance. Breaking changes are retained for every
commit type; other maintenance entries are omitted. Preserve exact technical
identifiers in commit messages.

Preview a selected version:

```sh
cargo release 0.1.0
```

Dry-run is the default and changes no files or refs. To execute the release:

```sh
cargo release 0.1.0 --execute
```

Cargo-release updates Cargo.toml/Cargo.lock, generates CHANGELOG.md with git-cliff,
regenerates dependency licences, and creates the local release commit and tag.
The hook skips file generation during dry-run. Existing
prerelease tags are ignored as changelog boundaries so their changes appear in
the stable notes. A separate tag push starts GitHub Actions, which builds and
verifies the tagged source before creating the GitHub Release with archives,
installers and checksums.

`publish = false` and `push = false` keep release preparation local. Uploading
the branch and tag is a separate operation.
The generated changelog supplies cargo-dist's release notes. A failed hook stops
preparation before commit/tag. Keep native archive and installer checks in
CI before GitHub Release creation.

### Workflow permissions

Cargo-dist grants `contents: write` to built-in release jobs. Custom source,
archive and installer gates use `contents: read`. Build scripts can access the
built-in jobs' `GH_TOKEN`; disabling checkout credential persistence does not
remove that environment variable.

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
The package workflow verifies the source build. Check installation from the
extracted crate and run the installed-binary stdio smoke for the release candidate.

`verify-archives.yml` uses the four native runners from cargo-dist's plan. It
checks each downloaded archive's SHA-256, executable, README, changelog and licence/notice
files, plus Unix execute permissions. It builds the existing stdio test harness
and runs it against the extracted executable before the host job can proceed.

After publication, `verify-release.yml` repeats those archive checks using
`gh release download` for the exact release tag. It uses the same native runners
and smoke test, with read-only authentication for private repositories. A failure
fails the pipeline; it does not remove the release or replace its immutable assets.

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
keeps those checks active for RC tags. These read-only jobs validate installation;
they do not publish to a package registry. PR archive checks run in
`verify-archives.yml`.

### Installer artifacts

`dist-workspace.toml` enables `shell` and `powershell` installers. After the native
archive builds, the global build generates `venue-reader-installer.sh` and
`venue-reader-installer.ps1` in `target/distrib/`:

```sh
dist build --artifacts=global --output-format=json
```

Collect every native build's `*-dist-manifest.json` into `target/distrib/` before
this step. The shell installer obtains archive checksums from those manifests;
a plan alone does not contain the built payload hashes.

The scripts install to `~/.local/bin` without needing Cargo. Test with
`VENUE_READER_UNMANAGED_INSTALL` and `VENUE_READER_NO_MODIFY_PATH=1` to avoid
changing the test machine's profiles or user PATH. Override the artifact base
URL with `VENUE_READER_DOWNLOAD_URL` when testing an isolated download server.
Use `VENUE_READER_GITHUB_TOKEN` for authenticated GitHub release downloads.

The cargo-dist 0.33.1 shell installer skips SHA-256 verification when
`sha256sum` is absent; its PowerShell installer does not check archive hashes.
See README for manual archive verification and
[upstream checksum support](https://github.com/axodotdev/cargo-dist/issues/2397).

CI checks archive checksums and runs the installation smoke on each target's
native runner.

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
the wiki.

Do not add Markdown files under wiki test directories. They can appear as wiki
pages. Keep test data in source files or non-markup fixture formats.

Keep the local `AGENTS.md` ignored and untracked. Never stage, commit, or publish
it, including with `git add -f`.
