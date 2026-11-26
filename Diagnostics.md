# Diagnostics and quick fixes

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

Five FIX rules are implemented. All are enabled by default:

| Rule | Default severity | Diagnostic code(s) | Condition |
| --- | --- | --- | --- |
| `unknownVersion` | `warning` | `unknownVersion` | Unsupported transport, missing or unregistered application identity, invalid or repeated selectors, selectors inside a repeating group or with unresolved structural ownership, or prohibited application selectors on administrative messages. |
| `dictionaryVersion` | `warning` | `dictionaryVersion` | The selected dictionary is incompatible with the resolved message version. Reported once per mismatching version in a document. |
| `integrity` | `error` | `beginString`, `bodyLength`, `checkSum` | Missing `BeginString(8)`, `BodyLength(9)`, or `CheckSum(10)`; incorrect length or checksum. |
| `unknownMsgType` | `error` | `missingMsgType`, `unknownMsgType` | Missing `MsgType(35)`, or the resolved source does not list it. |
| `unknownTag` | `info` | `unknownTag` | The line's dictionary does not define a tag. Every occurrence is reported. |

Each `diagnostics.rules.<rule>` accepts a boolean or an object with
`enabled` and `severity`. For example:

```toml
# .venue-reader.toml
[diagnostics.rules.integrity]
enabled = true
severity = "warning"
```

Integrity checks the presence of all three envelope fields on every line
with parsed fields, including a single field. For example, `55=X` produces
`beginString`, `bodyLength`, and `checkSum` findings. Empty lines and lines
without parsed fields produce none.

**Limit:** Value calculations and quick fixes require `BeginString(8)` and at
least two parsed fields. Calculations normalize separators to wire SOH and
exclude log prefixes and trailing non-field text. A fragment without
`BeginString(8)` receives only presence findings; the server does not calculate
expected values or guess a protocol version.
A quick fix corrects or inserts both dependent values together, preserves the
line's separator, and uses a versioned edit. It never inserts `BeginString(8)`.
If the first parsed `CheckSum(10)` precedes the first parsed `BeginString(8)`,
neither quickfix nor fix-all repairs that line. Diagnostics remain visible, and
fix-all can still repair other eligible lines in the document.
`diagnostics.rules.integrity` controls all three codes. Disabling diagnostics
or the integrity rule disables its presence checks, value checks, and repairs
in both quickfix and fix-all.

## Lines skipped during analysis

A line over `limits.lineBytes` or `limits.fieldsPerLine` receives one
`analysisLimit` warning at column zero. It names the threshold that was exceeded.
The warning follows `diagnostics.enabled` and the document diagnostic quota.
It applies even when every individual FIX rule is disabled.

Shorten the line or raise the global limit to restore FIX features. If a
proposed repair would put a line over either limit, an explicit quick-fix
request fails for the entire range. An automatic request logs the reason and
omits all quick fixes for that range. When building a fix-all edit, the server
stops at the first such repair and returns an error with its line number.

## Fix all repairable issues

The `source.fixAll` action applies all eligible repairs from enabled rules across
an open document. It shares the repair registry with individual quick fixes.
Integrity is the only current repair provider: both actions correct or insert
`BodyLength(9)` and `CheckSum(10)` under the conditions above. Other findings remain
visible; fix-all does not guess message identity, business values or dictionaries,
and does not remove duplicate tags.

Changing diagnostic severity does not change repair eligibility. Diagnostic
publication caps do not reduce the repair scan. A disabled rule cannot run as a
dependency of another repair; a repair that needs that dependency is ineligible.
Independent eligible repairs can still proceed. A composition failure returns
an error instead of a partial set of edits.

Fix-all returns one versioned document edit, or no action when no eligible change
exists. The client applies the edit. See the
[LSP request contract](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#code-action-requests)
for explicit source selection, cancellation and range behavior.

## Unknown fields and messages

`unknownTag` and `unknownMsgType` identify the dictionary that lacks a
field or message. They use its configured name, or its file name if no name
is configured. Bundled dictionaries use their FIX version. Example messages:

- `FIX.4.4 does not define tag 9000`
- `"custom_dict" does not define MsgType(35) = U1`
- `FIX.5.0 does not define RejectText(1328); introduced in FIX.5.0SP1`

For a known standard tag, the diagnostic adds its standard status, using the
same wording as hover. Both rules check only definitions whose source is
resolved. They do not guess unknown application fields or messages when the
application is unresolved.

Missing or unknown `MsgType(35)` disables group annotation, including header
and trailer groups. A group conflict between sources, or a group/plain-field
conflict, stops group annotation for the rest of the line. Safe annotations
before the conflict remain. Unresolved ownership does not produce an
`unknownTag` finding.

## Integrity and validation limits

Integrity does not depend on dictionary resolution. It still runs when the
transport is unsupported or the application is unresolved. The expected
`CheckSum(10)` uses the corrected or inserted `BodyLength(9)`, so a quick fix
can repair both fields together.
Selecting a dictionary does not decode a fragment without `BeginString(8)`.

**Limit:** This is not full FIX schema validation. There are no rules for
other required fields, tags not allowed in a message or group, enum values,
group-count consistency, or sequence gaps. Ordinary duplicate fields outside
a group are not reported. The version resolver separately rejects duplicate
identity selectors.

Configuration errors are reported separately and remain visible when
`diagnostics.enabled = false`. See [Configuration](https://github.com/sergluka/venue-reader/wiki/Configuration).
