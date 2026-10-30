# Running the server

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

## Installation

The server README lists installer commands for the latest stable release and
platform baselines under **Build and launch**. The download URLs use
`releases/latest/download/`; replace `latest/download` with `download/v<version>`
to select a specific release. Until the first public release,
install from source. The release shell installer supports Linux/macOS; the
PowerShell installer supports Windows. Both install a prebuilt executable
without requiring Rust or Cargo. Cargo source installation stays optional.

The default installation directory is `~/.local/bin`, including the user's home
directory on Windows. The installers update shell configuration or the user PATH;
open a new terminal afterward. No administrator privileges are needed.

The installers use standard cargo-dist behavior: shell checks archive SHA-256
only when `sha256sum` is available, and PowerShell does not check archive hashes.
For explicit verification, follow the README's
[manual archive instructions](https://github.com/sergluka/venue-reader/blob/master/README.md#manual-archive-installation)
before extracting the downloaded archive.

Install into a custom directory without modifying PATH or shell configuration:

```sh
export VENUE_READER_UNMANAGED_INSTALL="$PWD/venue-reader-bin"
sh ./venue-reader-installer.sh
```

```powershell
$env:VENUE_READER_UNMANAGED_INSTALL = Join-Path $PWD 'venue-reader-bin'
powershell -NoProfile -ExecutionPolicy Bypass -File .\venue-reader-installer.ps1
```

Configure the LSP client with that executable's full path, or add the directory
to PATH yourself. To keep the default directory but skip automatic PATH changes,
set `VENUE_READER_NO_MODIFY_PATH=1` instead.

For releases with artifact attestations, verify the downloaded archive with the
GitHub CLI, using your platform's archive name:

```sh
gh attestation verify venue-reader-x86_64-unknown-linux-gnu.tar.gz --repo sergluka/venue-reader
```

Review the source revision and workflow reported by the command.

## Build and launch

Build from the `venue-reader` checkout with Rust 1.91 or later:

```sh
cargo build --release
./target/release/venue-reader --stdio
```

The binary is a standalone LSP process. An editor or another LSP client starts
it and exchanges framed JSON-RPC messages over stdin/stdout. It does not accept
raw FIX logs on stdin as a command-line decoder. Only stdio transport is
supported; there is no TCP listener.

Configure your editor's LSP client to launch the binary with `--stdio`
and use language ID `fix` for FIX logs. The editor must know the binary's path,
or the binary must be on `PATH`. Editor setup depends on the client; this
repository does not yet provide installation recipes or an editor extension.

## Command-line options

Once the binary is on `PATH`:

```sh
venue-reader --stdio --log-level debug --log-file /tmp/venue-reader.log
venue-reader --version
venue-reader --help
```

| Option | Purpose / default |
| --- | --- |
| `--stdio` | Required to run the LSP server. |
| `--log-level <level>` | `off`, `error`, `warn`, `info`, `debug`, or `trace`; default `info`. |
| `--log-file <path>` | Append server logs to a file; default is stderr. |
| `--version` | Print the version and exit. |
| `--help`, `-h` | Print usage and exit. |

Stdout is reserved for LSP traffic. There is no `--config` option; settings
come from the [configuration sources](https://github.com/sergluka/venue-reader/wiki/Configuration).
See [Security](https://github.com/sergluka/venue-reader/wiki/Security#local-logging) before sharing debug or trace logs.
