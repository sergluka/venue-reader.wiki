# Settings reference

[Home](Home.md)

This page contains the complete built-in defaults in two formats:

- [TOML for a personal file](#toml-file), with comments explaining each setting.
- [JSON for an LSP client](#json-for-lsp-clients).

For file locations, precedence, allowed scopes and reloads, use the
[configuration guide](Configuration.md). Keep only the settings you want to override.

## Built-in defaults

### TOML file

Use this format for a personal `fix-lsp/config.toml`. Keep only the settings you want
to override. A project `.fix-lsp.toml` cannot set all global options shown here.

TOML has no `null` value. `defaultApplVerID` is unset by default, so omit it.
To choose a default application release, set it explicitly at the top level.

```toml
# ~/.config/fix-lsp/config.toml
# Permit external dictionary XML reads. Bundled data needs no permission.
allowDictionaryPath = false
# Register custom bindings here; registration does not select a binding.
dictionaries = []
# defaultApplVerID is unset; omit it to keep that default.

[overrides]
# Read matching project .fix-lsp.toml files from the workspace to the document.
projectConfig = true
# Read "# fix:" comments in the first or last five content lines.
modeline = true

[hover]
enabled = true

[semanticTokens]
enabled = true

[inlayHints.tagNames]
# Add field names beside tag numbers.
enabled = true
# {} inserts the name or group path; {{ and }} are literal braces.
format = "({})"

[inlayHints.enumValues]
# Add labels beside known enum values.
enabled = true
# {} inserts the enum label.
format = "({})"

[inlayHints.groupPaths]
# Use group-entry paths in tag labels. Requires tag-name hints.
enabled = true

[messageSummary]
# Enable summaries through the channels selected below.
enabled = true
# Field placeholders use tag numbers; | supplies fallback text.
template = "{52|???}: {34|???}: {49|???}=>{56|???} | {35:name|???}{possDup}"
# Add available details for supported message types.
details = true

[messageSummary.channels]
# Show summaries above message lines, up to the codeLensLines limit.
codeLens = true
# Show summaries at line starts. The client can request them by range.
inlayHints = false

[documentSymbol]
# Provide an outline for clients that support hierarchical document symbols.
enabled = true
# Choose messages, fields, or full. Full includes nested repeating groups.
depth = "full"
# Set the title of each message in the outline.
template = "#{34} {49}→{56} {35:name} ({35})"

[documentLink]
# HTTP(S) reference URL; an empty string removes links from hover and hints.
# Placeholders: {tag}, {version}, {fixVersion}.
url = "https://www.onixs.biz/fix-dictionary/{version}/tagNum_{tag}.html"

[diagnostics]
# Control FIX diagnostics and integrity quick fixes. Config errors remain visible.
enabled = true

# Each rule can be disabled or use severity error, warning, info, or hint.
[diagnostics.rules.beginString]
# Report parsed fields without BeginString(8).
enabled = true
severity = "warning"

[diagnostics.rules.unknownVersion]
# Report missing, invalid, or unresolved transport/application identity.
enabled = true
severity = "warning"

[diagnostics.rules.dictionaryVersion]
# Report a selected dictionary that conflicts with the message identity.
enabled = true
severity = "warning"

[diagnostics.rules.integrity]
# Check and repair BodyLength(9) and CheckSum(10) together.
enabled = true
severity = "error"

[diagnostics.rules.unknownMsgType]
# Report missing MsgType(35) or a type absent from the resolved dictionary.
enabled = true
severity = "error"

[diagnostics.rules.unknownTag]
# Report fields that the resolved dictionary does not define.
enabled = true
severity = "info"

[limits]
# Maximum allowed size of each external XML dictionary, in bytes (16 MiB).
dictionaryBytes = 16777216
# Maximum diagnostics per document.
diagnosticsPerDocument = 10000
# Maximum lines per request for inlay hints, range semantic tokens and code actions.
# fix.decode adds the selected line counts from all ranges, including overlaps.
# Selection expansion counts distinct cursor lines.
rangeLines = 2000
# Documents above this line count have no code-lens summaries.
codeLensLines = 20000
# Outline symbol budget, including fields, groups, and a truncation marker.
documentSymbolItems = 50000
# Full/delta semantic tokens cover this many lines from the document start.
semanticTokensFullLines = 2000
# Target cached analyses per open document; the effective bound is at least rangeLines.
cachedLines = 4000
```

### JSON for LSP clients

Use this object as `initializationOptions.fix`. For
`workspace/didChangeConfiguration`, put it under `settings.fix`.
See the [configuration guide](Configuration.md#lsp-settings) for client examples.

```json
{
  "allowDictionaryPath": false,
  "defaultApplVerID": null,
  "dictionaries": [],
  "overrides": { "projectConfig": true, "modeline": true },
  "hover": { "enabled": true },
  "semanticTokens": { "enabled": true },
  "inlayHints": {
    "tagNames": { "enabled": true, "format": "({})" },
    "enumValues": { "enabled": true, "format": "({})" },
    "groupPaths": { "enabled": true }
  },
  "messageSummary": {
    "enabled": true,
    "template": "{52|???}: {34|???}: {49|???}=>{56|???} | {35:name|???}{possDup}",
    "details": true,
    "channels": { "codeLens": true, "inlayHints": false }
  },
  "documentSymbol": {
    "enabled": true,
    "depth": "full",
    "template": "#{34} {49}→{56} {35:name} ({35})"
  },
  "documentLink": {
    "url": "https://www.onixs.biz/fix-dictionary/{version}/tagNum_{tag}.html"
  },
  "diagnostics": {
    "enabled": true,
    "rules": {
      "beginString": { "enabled": true, "severity": "warning" },
      "unknownVersion": { "enabled": true, "severity": "warning" },
      "dictionaryVersion": { "enabled": true, "severity": "warning" },
      "integrity": { "enabled": true, "severity": "error" },
      "unknownMsgType": { "enabled": true, "severity": "error" },
      "unknownTag": { "enabled": true, "severity": "info" }
    }
  },
  "limits": {
    "dictionaryBytes": 16777216,
    "diagnosticsPerDocument": 10000,
    "rangeLines": 2000,
    "codeLensLines": 20000,
    "documentSymbolItems": 50000,
    "semanticTokensFullLines": 2000,
    "cachedLines": 4000
  }
}
```
