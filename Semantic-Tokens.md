# Semantic tokens

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

The server emits token types and modifiers; the client chooses their visual
appearance. `BeginString(8)` and `MsgType(35)` have dedicated classifications.
Other values use a known enum label first, then the dictionary's datatype.

## Standard types

| Type | Applied to |
| --- | --- |
| `property` | Tag numbers. |
| `namespace` | `BeginString(8)` values. |
| `keyword` | `MsgType(35)` values. |
| `enumMember` | Values resolved to enum labels. |
| `number` | Numeric values, including lengths, sequence numbers, and group counts. |
| `string` | Text, character, boolean, raw-data, and otherwise unclassified values. |
| `comment` | Comment lines and log prefixes. |

## Custom types

| Type | Applied to |
| --- | --- |
| `price` | Price values. |
| `quantity` | Quantity values. |
| `money` | Amount and price-offset values. |
| `timestamp` | Date and time values. |
| `group` | An overlay spanning a repeating-group entry. |
| `flag` | Active PossDupFlag(43) = Y. |

Custom types need client/theme mappings. Do not assume that a theme's standard
numeric or string styling will automatically apply to them.

## Modifiers and repeating groups

| Modifier | Meaning |
| --- | --- |
| `deprecated` | Standard modifier: the dictionary marks the field deprecated. |
| `header`, `trailer` | Field belongs to the dictionary's session header or trailer. |
| `session` | Administrative message. |
| `possDup` | `PossDupFlag(43)` is `Y`. |
| `unknown` | Field is absent from the selected dictionary. |
| `count` | Repeating-group counter, including a zero count. |
| `group1a`, `group1b` | First nesting level, alternating by entry. |
| `group2a`, `group2b` | Second nesting level. |
| `group3a`, `group3b` | Third and deeper nesting levels. |
| `peer1`, `peer2` | SenderCompID(49) and TargetCompID(56), ordered lexicographically within a pair. Both values must be present, nonempty and distinct. |

Source tokens and styled summaries take `possDup` and the peer ordering from
the first occurrence of each of tags 43, 49 and 56 in the leading session
header. The lookup stops at the first field the decoder classifies outside
the header. A later `43=Y` still gives that field's value the `flag` type.
Summary templates look up fields across the whole line, so a late `43=Y` can
add `[POSS DUP]` to the summary text without setting the `possDup` modifier.

Every modifier except `deprecated` is custom. Group fields carry their
entry's modifier on both tag and value tokens. Whole-entry `group` overlays
are emitted only when the client advertises `overlappingTokenSupport`.
Style either those overlays or the individual group-modified fields to avoid
applying the same group background twice.

Group structure comes from the message definition, including expanded
components, and from the header and trailer: a group declared there, such as
`NoHops(627)`, is reconstructed like a message group. When the message and the
header declare a group with the same counter, the message's group is used.

## Request limits

One request can highlight up to `limits.semanticTokensBytes` source bytes
(default 65,536). The server visits lines in document order and counts only the
requested part of each line, excluding the line ending. If that part fits the
remaining budget, including an exact fit, the server spends its byte count.
Otherwise it silently skips that part and continues. For example, with 100 bytes left,
requested fragments of 30, 80 and 20 bytes yield highlighting for the first
and third fragments.

A line over `limits.lineBytes` is skipped before the budget check. Other
fragments that fit use their source bytes even when they produce no tokens,
including lines over `limits.fieldsPerLine`. The budget counts only the
accepted fragment, so intersecting tokens and any negotiated group overlays
keep their full spans even beyond the requested columns.

Range requests above `limits.rangeLines` return empty token data and a log
message. Advertised full and delta requests apply the same byte budget within
the first `limits.semanticTokensFullLines` lines. A range-only client may
not provide whole-file minimap coloring. See the
[LSP reference](https://github.com/sergluka/venue-reader/wiki/LSP-Reference) for how the server answers unadvertised full and delta requests.
`semanticTokens.enabled = false` disables token output without reconnecting.

## Summary metadata

A client can advertise `capabilities.experimental.venueReader.summaryTokens = 1`
and request `messageSummary.semanticTokens = true`. Summary inlay hints then
include `data.tokens`, aligned with standard `label` parts. Each entry is
`[typeCode, modifierMask]` or `null` for base styling. Modifier bits follow the
advertised legend; the extension does not add requests or resolve calls.

| Code | Type | Code | Type |
| --- | --- | --- | --- |
| F | property | E | enumMember |
| N | number | P | price |
| Q | quantity | M | money |
| S | string | K | keyword |
| U | namespace | C | comment |
| T | timestamp | G | group |
| B | flag | | |

Source tokens and summary values share classification. Tag selectors use
property; literals and fallback text use base styling. Literal markers under
exact positive PossDupFlag(43) = Y conditions use flag, including singleton
`in "Y"`. CodeLens stays plain text. Peer colors identify the pair consistently
when direction reverses; they do not identify a local endpoint or a FIX session.
