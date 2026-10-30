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

Every modifier except `deprecated` is custom. Group fields carry their
entry's modifier on both tag and value tokens. Whole-entry `group` overlays
are emitted only when the client advertises `overlappingTokenSupport`.
Style either those overlays or the individual group-modified fields to avoid
applying the same group background twice.

Group structure comes from the message definition, including expanded
components, and from the header and trailer: a group declared there, such as
`NoHops(627)`, is reconstructed like a message group. When the message and the
header declare a group with the same counter, the message's group is used.

Range requests above `limits.rangeLines` return empty token data and a log
message. Full/delta requests cover a bounded prefix, controlled by
`limits.semanticTokensFullLines`. A range-only client may not provide
whole-file minimap coloring. `semanticTokens.enabled = false` disables token
output without reconnecting.
