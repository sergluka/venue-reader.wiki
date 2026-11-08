# Configuration sources and examples

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

This guide explains where settings come from, which values take priority,
and how changes reach the server. Use the same setting names in LSP, TOML,
and modelines. Full default files are in the
[settings reference](https://github.com/sergluka/venue-reader/wiki/Configuration-Reference).

Only supplied values override lower-priority values. This also applies when
a supplied value equals a built-in default. Objects merge one setting at a
time. Dictionary declarations accumulate, subject to the
[name and default rules](https://github.com/sergluka/venue-reader/wiki/Dictionaries#registering-and-selecting-dictionaries).

## Sources and precedence

| Priority | Source | Scope |
| --- | --- | --- |
| 1 (lowest) | Built-in defaults | All documents. |
| 2 | Personal TOML (user config directory) | Personal defaults for the server user. |
| 3 | Global LSP `fix` settings | The editor's server session. |
| 4 | Matching `.venue-reader.toml` files | Workspace root to document directory; nearer files override ancestors. |
| 5 (highest) | Document modelines | Settings embedded in edge comments. |

The `fix.useDictionary` command changes only the session's dictionary selection.
Project configuration and modelines take precedence over this selection; the
command does not change any other settings. Use
[`fix.listDictionaries`](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#fixlistdictionaries)
to discover bundled and committed global choices without opening a
document. Project-only dictionary names are not session choices.

Project discovery starts at the most specific workspace folder that contains
the document. If none exists, it uses a containing `rootUri`. If neither exists,
it searches only the document's directory.

**Limit:** Non-file buffers use global settings and the session selection.
They do not use project files or modelines.

## LSP settings

Supply settings under `initializationOptions.fix` when starting the server.
For push updates, use `workspace/didChangeConfiguration` with this
`settings` object:

```json
{
  "fix": {
    "inlayHints": {
      "tagNames": { "enabled": true },
      "enumValues": { "enabled": true }
    },
    "messageSummary": {
      "channels": { "codeLens": false, "inlayHints": true }
    }
  }
}
```

If the client advertises `workspace.configuration`, the server requests
`workspace/configuration` on initialization and configuration changes,
using `{"section":"fix"}` without `scopeUri`. The response is a one-element
array containing the section object itself, without a second `fix` wrapper.

Use nested JSON objects. Literal dotted JSON keys such as
`"inlayHints.tagNames.enabled"` are not expanded.

## Personal and project TOML

Personal settings live in `venue-reader/config.toml` inside the server user's
configuration directory: `$XDG_CONFIG_HOME/venue-reader/config.toml`, or
`~/.config/venue-reader/config.toml` when that variable is unset, empty, or relative.

Start with the [commented TOML defaults](https://github.com/sergluka/venue-reader/wiki/Configuration-Reference#toml-file)
and keep only the settings you want to change.

Put project settings in `.venue-reader.toml`. Nested directories can have their own
files. For documents under `logs/archive/`, for example,
`logs/archive/.venue-reader.toml` can override `logs/.venue-reader.toml` and the root file.
The server merges matching files from the root toward the document. Each file
overrides only the settings it supplies.

Example configuration:

```toml
# .venue-reader.toml
files = ["*.fix", "logs/**/*.fix"]

[inlayHints.tagNames]
format = "[{}]"

[messageSummary.channels]
codeLens = false
inlayHints = true
```

The optional `files` array filters document paths relative to the directory
containing the configuration file. Patterns are case-sensitive and match from
the start of that relative path. `*` does not cross directory separators;
`**` does. Omit `files` to apply settings to all documents below that directory.
Empty arrays, absolute patterns, and `..` components are rejected.

A file whose patterns do not match contributes no settings. Other matching
files above or below it still apply.

TOML has no format-version field. Unknown server keys reject the file's
settings. Known editor-owned settings are ignored; duplicate TOML keys are
invalid. See the [personal schema](https://github.com/sergluka/venue-reader/blob/master/schema/venue-reader-user.schema.json) and
[project schema](https://github.com/sergluka/venue-reader/blob/master/schema/venue-reader-project.schema.json).

## Modelines

Place `# fix:` comments within the first or last five content lines.
A terminal newline does not add a line to that scan:

```text
# fix: inlayHints.tagNames.enabled=true: inlayHints.tagNames.format="[{}]":
# fix: dictionary=FIX.4.4 diagnostics.rules.integrity.severity=warning
```

Assignments use `key=value`, separated by whitespace or colons. Quote values
containing spaces or colons; `\:` also escapes a colon. A trailing colon is
allowed. Only comment lines are scanned, never FIX payload fields.
The `fix: set` form is not supported.

`unset` removes a modeline setting so the lower-priority value applies.
`"unset"` is a literal string. All scanned modelines form one scope. If a key
occurs more than once, the server rejects that key's modeline override and
reports an error. Other valid assignments still apply.

TOML has no `unset` value. Remove the key instead.

## Setting scope

| Settings | Personal TOML / global LSP | Project TOML | Modelines |
| --- | --- | --- | --- |
| `hover.*`, `semanticTokens.*`, `inlayHints.*`, `messageSummary.*` except `template`, `documentSymbol.*`, `diagnostics.*` | Yes | Yes | Yes |
| `messageSummary.template` | Yes | Yes | No |
| `allowDictionaryPath`, `documentLink.url`, `overrides.*`, `limits.*` | Yes | No | No |
| `defaultApplVerID` | Yes | Yes | Yes |
| `dictionaries[]` | Yes | Yes | No |
| `dictionary` selector | Session command only | Yes | Yes |
| `files` filter | No | Yes | No |

The server ignores global-only settings in project files or modelines and
reports a configuration warning. A document cannot grant itself dictionary
file access or redirect reference links. See [Security](https://github.com/sergluka/venue-reader/wiki/Security).

## Applying changes and troubleshooting

There is no filesystem watcher or reload command. Personal TOML is read at
startup and global configuration refresh. Project TOML is checked on document
open, configuration changes, and workspace-folder changes. Modelines are
reevaluated on edits; those edits do not reload unchanged TOML files.
Send a configuration-change notification or restart the server after editing
configuration or dictionary files.

Use `fix.describeOverrides` to inspect committed effective settings and
their winning sources. It does not reload anything.

The server applies each update as one operation. Existing documents keep
their previous settings while the update is pending. Configuration-dependent
requests for a new document wait for its first valid configuration. Base commands
also wait for initial readiness; after that, they use committed settings during
refreshes. Waiting is bounded by a shared queue of 64 requests, 1 MiB of logical
payload, and 5 seconds per request. See the
[LSP waiting rules](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#waiting-for-configuration) for errors,
cancellation, and document-change behavior.

The server sends annotation refresh requests only when the client supports them.

Configuration errors remain visible when FIX diagnostics are disabled.
Unknown rule IDs produce warnings and are omitted. Other valid settings still
apply. Malformed TOML rejects the settings from that file.

Malformed or type-invalid LSP settings reject the update. The last committed
configuration remains active. Invalid string templates, label formats, and
reference URLs behave differently: the server omits those values with warnings.
Other valid settings in the update apply, and lower-priority values remain
available for the omitted settings.

Unknown global JSON keys do not reject the update as unknown TOML keys do.
Use the [global schema](https://github.com/sergluka/venue-reader/blob/master/schema/venue-reader.schema.json) to find misspellings.

Missing optional configuration files are normal. A missing configured XML
file, a permission error, another configuration I/O failure, or a failed LSP
configuration request terminates the server.

**Limit:** Each configuration update has a 500 ms deadline. This includes the
client response, file loading, and preparation. Exceeding the deadline also
terminates the server. Check paths, file access, and client responsiveness
before restarting. See [Troubleshooting](https://github.com/sergluka/venue-reader/wiki/Troubleshooting).
