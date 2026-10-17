# Diagnostics and quick fixes

[Home](Home.md)

Six FIX rules are implemented. All are enabled by default:

| Rule | Default severity | Diagnostic code(s) | Condition |
| --- | --- | --- | --- |
| `beginString` | `warning` | `beginString` | Recognized fields without `BeginString(8)`. |
| `unknownVersion` | `warning` | `unknownVersion` | Unsupported transport, missing or unregistered application identity, invalid or repeated selectors, selectors inside a repeating group or with unresolved structural ownership, or prohibited application selectors on administrative messages. |
| `dictionaryVersion` | `warning` | `dictionaryVersion` | The selected dictionary is incompatible with the resolved message version. Reported once per mismatching version in a document. |
| `integrity` | `error` | `bodyLength`, `checkSum` | Missing or incorrect `BodyLength(9)` or `CheckSum(10)`. |
| `unknownMsgType` | `error` | `missingMsgType`, `unknownMsgType` | Missing `MsgType(35)`, or the resolved source does not list it. |
| `unknownTag` | `info` | `unknownTag` | The line's dictionary does not define a tag. Every occurrence is reported. |

Each `diagnostics.rules.<rule>` accepts a boolean or an object with
`enabled` and `severity`. For example:

```toml
# .fix-lsp.toml
[diagnostics.rules]
beginString = false

[diagnostics.rules.integrity]
enabled = true
severity = "warning"
```

**Limit:** Integrity checks require `BeginString(8)` and at least two parsed
fields. They normalize separators to wire SOH and exclude log prefixes and
trailing non-field text from the calculation.
A quick fix corrects or inserts both dependent values together, preserves the
line's separator, and uses a versioned edit. Disabling diagnostics or the
integrity rule also disables its quick fix.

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
required fields, tags not allowed in a message or group, enum values,
group-count consistency, or sequence gaps. Ordinary duplicate fields outside
a group are not reported. The version resolver separately rejects duplicate
identity selectors.

Configuration errors are reported separately and remain visible when
`diagnostics.enabled = false`. See [Configuration](Configuration.md).
