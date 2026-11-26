# Settings reference

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

This page contains the complete built-in defaults in two formats:

- [TOML for a personal file](#toml-file), with comments explaining each setting.
- [JSON for an LSP client](#json-for-lsp-clients).

For file locations, precedence, allowed scopes and reloads, use the
[configuration guide](https://github.com/sergluka/venue-reader/wiki/Configuration). Keep only the settings you want to override.

## Built-in defaults

### TOML file

Use this format for a personal `venue-reader/config.toml`. Keep only the settings you want
to override. A project `.venue-reader.toml` cannot set all global options shown here.

TOML has no `null` value. `defaultApplVerID` is unset by default, so omit it.
To choose a default application release, set it explicitly at the top level.

```toml
# ~/.config/venue-reader/config.toml
# Permit external dictionary XML reads. Bundled data needs no permission.
allowDictionaryPath = false
# Register custom bindings here; registration does not select a binding.
dictionaries = []
# defaultApplVerID is unset; omit it to keep that default.

[overrides]
# Read matching project .venue-reader.toml files from the workspace to the document.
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
# Field placeholders use dot selectors and quoted ?: fallbacks.
template = '{52?:???}: {34?:???}: {sender?:???}=>{target?:???} | {msgName?:???}{43=Y? [POSS DUP]}'
# Add available details for supported message types.
details = true
# Supply semantic metadata to clients advertising summaryTokens support.
semanticTokens = false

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
template = "#{34} {49}→{56} {35.valueName} ({35})"

[documentLink]
# HTTP(S) reference URL; an empty string removes links from hover and hints.
# Placeholders: {tag}, {version}, {fixVersion}.
url = "https://www.onixs.biz/fix-dictionary/{version}/tagNum_{tag}.html"

[diagnostics]
# Control FIX diagnostics and all repair actions. Config errors remain visible.
enabled = true

# Each rule can be disabled or use severity error, warning, info, or hint.
[diagnostics.rules.unknownVersion]
# Report missing, invalid, or unresolved transport/application identity.
enabled = true
severity = "warning"

[diagnostics.rules.dictionaryVersion]
# Report a selected dictionary that conflicts with the message identity.
enabled = true
severity = "warning"

[diagnostics.rules.integrity]
# Check envelope presence; check and repair BodyLength(9) and CheckSum(10) values.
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
# Inclusive physical line size in bytes (default: 50 MiB, about 52.43 MB).
# Includes log prefixes and excludes the line ending.
lineBytes = 52428800
# Inclusive FIX field count per line, including repeats, empty values and envelope fields.
fieldsPerLine = 1000000
# Maximum allowed size of each external XML dictionary, in bytes (16 MiB).
dictionaryBytes = 16777216
# Maximum diagnostics per document.
diagnosticsPerDocument = 10000
# Maximum lines per request for inlay hints, range semantic tokens and range quickfixes.
# Whole-document source.fixAll ignores this limit.
# fix.decode adds inclusive row counts from all ranges, including overlaps.
# Selection expansion counts distinct cursor lines.
rangeLines = 2000
# Maximum compact JSON result bytes for fix.decode, including metadata and escaping.
# The JSON-RPC envelope is excluded; zero refuses all results.
decodeResultBytes = 8388608
# Documents above this line count have no code-lens summaries.
codeLensLines = 20000
# Outline symbol budget, including fields, groups, and a truncation marker.
documentSymbolItems = 50000
# Inclusive source-byte budget for one semantic-token request, excluding line endings.
semanticTokensBytes = 65536
# Full/delta semantic tokens consider this many lines from the document start.
semanticTokensFullLines = 2000
# Target cached analyses per open document; the effective bound is at least rangeLines.
cachedLines = 4000
```

### JSON for LSP clients

Use this object as `initializationOptions.fix`. For
`workspace/didChangeConfiguration`, put it under `settings.fix`.
See the [configuration guide](https://github.com/sergluka/venue-reader/wiki/Configuration#lsp-settings) for client examples.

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
    "template": "{52?:???}: {34?:???}: {sender?:???}=>{target?:???} | {msgName?:???}{43=Y? [POSS DUP]}",
    "details": true,
    "semanticTokens": false,
    "channels": { "codeLens": true, "inlayHints": false }
  },
  "documentSymbol": {
    "enabled": true,
    "depth": "full",
    "template": "#{34} {49}→{56} {35.valueName} ({35})"
  },
  "documentLink": {
    "url": "https://www.onixs.biz/fix-dictionary/{version}/tagNum_{tag}.html"
  },
  "diagnostics": {
    "enabled": true,
    "rules": {
      "unknownVersion": { "enabled": true, "severity": "warning" },
      "dictionaryVersion": { "enabled": true, "severity": "warning" },
      "integrity": { "enabled": true, "severity": "error" },
      "unknownMsgType": { "enabled": true, "severity": "error" },
      "unknownTag": { "enabled": true, "severity": "info" }
    }
  },
  "limits": {
    "lineBytes": 52428800,
    "fieldsPerLine": 1000000,
    "dictionaryBytes": 16777216,
    "diagnosticsPerDocument": 10000,
    "rangeLines": 2000,
    "decodeResultBytes": 8388608,
    "codeLensLines": 20000,
    "documentSymbolItems": 50000,
    "semanticTokensBytes": 65536,
    "semanticTokensFullLines": 2000,
    "cachedLines": 4000
  }
}
```

`limits.lineBytes`, `limits.fieldsPerLine` and `limits.semanticTokensBytes`
each accept integers from zero through 4,294,967,295, inclusive. See
[setting scope](https://github.com/sergluka/venue-reader/wiki/Configuration#setting-scope) for where to set them.

For FIX analysis, zero permits only zero bytes or zero fields respectively.
The byte check runs first and includes delimiters. The server reads the actual
line length independently of the value in BodyLength(9).

`limits.lineBytes` applies to one physical line. `limits.semanticTokensBytes`
is shared across one highlighting request and can be larger. For example,
with `lineBytes = 4096` (4 KiB) and `semanticTokensBytes = 65536` (64 KiB),
100 lines of 200 bytes each fit in one request. A 20 KiB line exceeds the
per-line limit and uses none of the highlighting budget. A zero highlighting
budget produces no semantic tokens. See the
[semantic token request limits](https://github.com/sergluka/venue-reader/wiki/Semantic-Tokens#request-limits).
