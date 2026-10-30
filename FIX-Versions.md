# FIX versions

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

Each line selects its own transport and application dictionaries. One log
can contain different FIX versions. The transport supplies the header, trailer,
and administrative messages. The application supplies application message bodies.

## Transport and application release

`BeginString(8)` selects the transport. Conventional FIX4 messages use the same
source for both roles. FIX5 application messages use `BeginString(8) = FIXT.1.1`
and `ApplVerID(1128)` to identify the application release.

**Limit:** `FIX.5.0`, `FIX.5.0SP1`, and `FIX.5.0SP2` are dictionary identifiers.
The server does not accept them as values of `BeginString(8)`.

| `ApplVerID(1128)` | Application release |
| --- | --- |
| `0`, `1` | `FIX.2.7`, `FIX.3.0` (external dictionaries required) |
| `2`–`6` | `FIX.4.0`–`FIX.4.4` |
| `7` | `FIX.5.0` |
| `8` | `FIX.5.0SP1` |
| `9` | `FIX.5.0SP2` |
| `10` | `FIX.Latest` (external dictionary required) |

For example, `8=FIXT.1.1|35=D|1128=8|54=1|` decodes `Side(54)` using FIX 5.0
SP1 and the header using FIXT 1.1. This abbreviated example omits integrity
fields. FIXT can also carry a FIX4 application, such as `ApplVerID(1128) = 6`.

## Default application identity

If a FIXT application message has no `ApplVerID(1128)`, the server uses:

1. The application identity of the selected complete dictionary pair, if present.
2. Otherwise, `defaultApplVerID`, if configured.

Neither is set by default. Without an application identity, transport fields
remain decoded and application values remain raw. The `unknownVersion` rule
reports the missing identity.

A registration with `default = true` supplies a dictionary for a known identity.
It does not supply a missing application release. See
[dictionary registration and selection](https://github.com/sergluka/venue-reader/wiki/Dictionaries#registering-and-selecting-dictionaries).

## Extension packs and custom versions

`ApplExtID(1156)` and `CstmApplVerID(1129)` identify an extension pack and custom
version separately from the release. Explicit message values override the
corresponding configured identity defaults. Absence differs from explicit
zero. The exact identity must have a registered dictionary. Otherwise it stays
unresolved. The server does not drop an unknown identifier, infer an extension
pack, or choose a nearby release.

## Selected dictionaries and conflicts

If a selected complete pair conflicts with a message, the server discards
the whole pair for that line. This includes its transport and identity defaults.
The server then resolves the matching default pair and reports
`dictionaryVersion`.

A selected transport-only family keeps its transport. Its application can
change for each message.

For FIX4 messages, the server normally uses the same FIX4 dictionary for
transport and application data. To use a newer application dictionary, such as
FIX Latest, register a dictionary pair. The pair must contain the FIX4 transport
dictionary and the required application dictionary. Select this pair by name
with the `dictionary` setting. Setting `default = true` and
`ApplVerID(1128) = 10` alone does not select this pair.

## Administrative messages

FIXT administrative messages need only transport. The server reports application
selectors on these messages without selecting an application.

**Limit:** `Logon` fields, including `DefaultApplVerID(1137)`, do not affect
another line or document. The server does not track or negotiate sessions.

## Invalid or unresolved selectors

A missing, invalid, repeated, or unsupported `BeginString(8)` prevents dictionary
interpretation, even when a dictionary is selected. Standard tag names may
still appear. The server does not infer enum labels, group paths, or
version-dependent links.

Missing application identity preserves available transport decoding. Malformed
or repeated selectors are rejected, including identical repetitions. Selectors
inside groups, or selectors whose structural ownership is unresolved, invalidate
the interpretation that depends on them. See [Diagnostics](https://github.com/sergluka/venue-reader/wiki/Diagnostics).
