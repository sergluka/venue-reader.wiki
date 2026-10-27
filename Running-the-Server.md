# Running the server

[Home](Home.md)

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
come from the [configuration sources](Configuration.md).
See [Security](Security.md#local-logging) before sharing debug or trace logs.
