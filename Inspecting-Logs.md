# Inspecting logs

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

Venue Reader processes one FIX message per line. It accepts SOH, pipe (`|`), and
caret (`^`) separators, and can skip a log prefix before `BeginString(8)`.
Blank lines and `#` comments are supported.

The README has [expandable text previews](https://github.com/sergluka/venue-reader/blob/master/README.md#inspecting-messages)
for hover, labels, summaries, and outline.

**Limit:** The parser selects one separator for each line. If several separator
types occur, it chooses SOH first, then `|`, then `^`. It does not treat them
as interchangeable separators within that line.

The parser tries to skip a log prefix only if the initial parse finds no
fields. The first `8=` must start the line or follow a space, tab, `[`, `]`,
`>`, or the selected separator. It does not search past an earlier unanchored
`8=` to find a later message.

Bundled dictionaries cover FIX 4.0–4.4, FIX 5.0/SP1/SP2, and standalone
FIXT 1.1. Each line resolves its transport and application independently, so
one log can contain messages from different FIX versions. FIXT supplies the
header, trailer and administrative messages; the selected application supplies
application message bodies. Custom XML dictionaries can define their own
fields, values, messages, and groups.

## Inspecting messages

- **Hover:** field name, number, type, description, enum meaning, and available
  introduction/deprecation metadata. `MsgType(35)` also shows the message
  description and category. Fields inside repeating groups include their path.
  Under a custom dictionary, hover also says when a field is not what the
  version's standard dictionary defines.
- **Inlay hints:** tag names and enum labels alongside the original text.
  Group paths can identify which entry a field belongs to.
- **Message summaries:** configurable summaries above each line through code
  lens, or at the start of the line through inlay hints. Optional details
  describe selected message types using fields on that line.
- **Document symbols (`textDocument/documentSymbol`):** an outline of messages,
  fields, and nested repeating-group entries.
  `documentSymbol.depth` selects `messages`, `fields`, or `full`.
- **Expand selection:** value → field → group entry → group → enclosing
  groups → message line.
- **Decoded selections:** `fix.decode` returns annotated text per selected
  range and source row, including empty results, for an editor to display or copy.
- **Diagnostics and quick fixes:** identify missing or incorrect
  `BodyLength(9)` and `CheckSum(10)`, and repair both together.

## Usage

Open a FIX log through your editor's LSP client with language ID `fix`.
For example, this synthetic Heartbeat has a valid length and checksum:

```text
8=FIX.4.4|9=61|35=0|49=DEMO_SENDER|56=DEMO_TARGET|34=1|52=20260919-12:00:00|10=149|
```

Hover over `MsgType(35)` to inspect the message definition. Enable tag and enum
hints to display `35(MsgType)=0(Heartbeat)` without changing the file.
Use the outline to navigate messages and groups, or `fix.decode` to obtain
annotated text with each selected source row identified. If `CheckSum(10)` is changed to `000`, the
editor offers an integrity diagnostic and a quick fix.

## Document symbols

The editor's outline exposes each message as a tree. Selecting a message,
field, group, or group entry navigates to its location in the log.
`documentSymbol.depth` controls the detail: `messages` shows message titles,
`fields` adds fields, and `full` nests repeating groups and their entries.

Clients supporting LSP partial results can display whole message subtrees before
the final response; ordinary outline commands still receive a final array.
Enumeration reuses cached line analyses without growing the analysis cache.
The configured item limit can omit fields/groups or messages. A trailing text
symbol explains omission and follows normal picker filtering and sorting.
See the [protocol rules](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#document-symbols).

With `documentSymbol.depth = "full"` and
`documentSymbol.template = "{msgName} ({35})"`, a synthetic FIX 4.4
`NewOrderSingle` excerpt with two parties and one nested party sub-ID produces:

```text
NewOrderSingle (D)
├── BeginString (8) = FIX.4.4
├── MsgType (35) = D (NewOrderSingle)
├── NoPartyIDs (453) = 2
│   ├── [1]
│   │   ├── PartyID (448) = A
│   │   ├── PartyIDSource (447) = D (Proprietary)
│   │   ├── PartyRole (452) = 1 (ExecutingFirm)
│   │   └── NoPartySubIDs (802) = 1
│   │       └── [1]
│   │           ├── PartySubID (523) = S1
│   │           └── PartySubIDType (803) = 1 (Firm)
│   └── [2]
│       ├── PartyID (448) = B
│       ├── PartyIDSource (447) = D (Proprietary)
│       └── PartyRole (452) = 2 (BrokerOfCredit)
└── Side (54) = 1 (Buy)
```

Entry numbers such as `[1]` are local to each group. This feature requires the
LSP client to advertise hierarchical document-symbol support.

## Labels and summaries

`inlayHints.tagNames.format` and `inlayHints.enumValues.format` use `{}`
for the resolved name or label. For example, `"[{}]"` produces `[MsgType]`.
Write literal braces as `{{` and `}}`. An unresolved placeholder suppresses
the label; a format containing only literal text applies to every field.
If the selected dictionary does not define a tag, the server can still show
its standard FIX name with a `?` mark. For example, `RejectText(1328)` on a
FIXT line with `ApplVerID(1128) = 7` has the label `RejectText?`. The mark means
the name comes from standard FIX. The tooltip names the dictionary that lacks
the tag. Where bundled tables are available, it also states which version
defines the tag. A tag unknown to both sources has no label.
With group paths enabled, a tag name can become
`NoMDEntries/1/MDEntryType`, identifying entry 1 of `NoMDEntries(268)` and its
`MDEntryType(269)` field.

Message summaries and outline message titles use a separate template grammar:

Examples use a FIX 4.4 dictionary.

| Form | Meaning | Example |
| --- | --- | --- |
| `{54}` or `{54.value}` | Raw Side(54) value. | Side(54) = 1 → `1`. |
| `{54.tag}` | Tag number, even when absent. | `54`. |
| `{54.tagName}` | Dictionary field name. | `Side`. |
| `{54.valueName}` | Enum label; MsgType(35) uses the message definition. | Side(54) = 1 → `Buy`. |
| `{54.valueName?:"UNKNOWN"}` | Fallback for missing/empty values or an unlisted closed enum value. | Missing Side(54) → `UNKNOWN`. |
| `{54?"present":"absent"}` | Test field presence, including an empty value. | Missing Side(54) → `absent`. |
| `{43="Y"?" [POSS DUP]"}` | Literal marker for active PossDupFlag(43). | PossDupFlag(43) = Y → ` [POSS DUP]`. |
| `{150 in "F","G"?"trade":"other"}` | Exact membership using raw ExecType(150) values. | ExecType(150) = F → `trade`. |
| `{msgName}`, `{sender}`, `{target}` | MsgType(35) name, SenderCompID(49) value, TargetCompID(56) value. | `NewOrderSingle`, `DEMO_SENDER`, `DEMO_TARGET`. |
| `{details}` | Place available built-in details. | Logout Text(58) = Session closed → `Session closed`. |
| `{{`, `}}` | Literal braces. | `{{35}}` → `{35}`. |

Values, branches and fallbacks accept optional quotes. These forms are equivalent:

```text
{54=1?{54.valueName?:UNKNOWN}:other}
{54="1"?"{54.valueName?:\"UNKNOWN\"}":"other"}
```

Bare branches preserve spaces and can contain nested placeholders/conditions.
A colon separates branches only at the current brace depth. Quote a whole
branch when its literal text contains a separator:

```text
{54=1?"Side: {54.valueName}":other}
{150 in F,G?trade:other}
```

Quotes use JSON escaping and do not disable nested placeholders. Bare comparison
values are trimmed and still compared as strings: `1` differs from `01`. Use
`""` for an explicit empty value or branch; an omitted else produces no text.
For literal braces, use `{{`/`}}`; quoted branches also protect delimiters from
the surrounding expression. Backslashes in bare text are literal.

Fallback is based on resolution, not truthiness: `0` and `N` remain values.
Without fallback, missing/empty values are empty and unlisted enum values retain
the raw spelling. If an enum list is unavailable or permits other values, a
nonempty raw value remains usable even when fallback is provided. No datatype
or business validation is performed by the formatter.

Set `messageSummary.template` through LSP settings or personal/project TOML;
modelines cannot set or unset it. Other setting scopes are unchanged.

The default summary includes `SendingTime(52)`, `MsgSeqNum(34)`,
`SenderCompID(49)`, `TargetCompID(56)`, and `MsgType(35)`. With
`messageSummary.details = true`, available detail text is appended unless
the template already contains `{details}`.

Details are available for `NewOrderSingle`, `ExecutionReport`, `Logout`,
`ResendRequest`, and `SequenceReset`. They summarize fields from one message; they do
not reconstruct order lifecycles or correlate session history.

Summary lenses are display-only: their command identifier is empty.
See [editor limitations](https://github.com/sergluka/venue-reader/wiki/Troubleshooting#editor-limitations) before trying
to run a summary as a command.

## Hover

Hover over a tag or its value to inspect the field's dictionary definition,
datatype, description, and decoded enum value. Available metadata shows when
the field or value was introduced, and when the field was deprecated or
removed. A field an extension pack introduced is dated by the release that
shipped that pack: `FIX.5.0 EP55` reads FIX.5.0SP1. A value's date is the one
FIX Latest records, which for a value an extension pack added is the release
the pack applied to. Fields inside repeating groups include their group path;
`MsgType(35)` also includes the message description and category.

For example, hovering over `35=0` (`MsgType(35)`) in the `Heartbeat` above
displays the following content. This example preserves the server's popup
formatting:

> **MsgType** (35) — String
>
> Defines message type ALWAYS THIRD FIELD IN MESSAGE. (Always unencrypted)
>
> *Introduced in FIX.2.7*
>
> ---
>
> Value: `0` — **Heartbeat**
>
> *Introduced in FIX.2.7*
>
> The Heartbeat monitors the status of the communication link and identifies when the last of a string of messages was not received.
>
> *Category: Session*
>
> ---
>
> [FIX Reference: onixs.biz](https://www.onixs.biz/fix-dictionary/4.4/tagNum_35.html)

The popup's appearance depends on the editor and theme. Reference links can
be disabled or redirected through `documentLink.url`.

Under a custom dictionary, hover also says how each field stands against
standard FIX for the line's version, in one line:

| Field | Note |
| --- | --- |
| Standard in this version | *Standard FIX.4.4* |
| Standard, but added later | *Not in FIX.4.4, introduced in FIX.5.0SP1* |
| Standard, but spelled differently by the dictionary | *Not in FIX.4.2, introduced in FIX.4.3 as "SecurityListRequestType"* |
| Retired from the standard | *Not in FIX.4.4, retired after FIX.4.3* |
| Not standard at all | *Custom field, introduced in "desk"* |

Versions are FIX releases; an extension pack only says how a field reached one.
A custom field shows no introduction or deprecation dates, and under a "Not in"
note the dictionary's own dates are left out. Only a field standard in that
version links into the reference site's pages for it. Where the two sources
disagree about a field, hover says nothing about it;
[Standard status](https://github.com/sergluka/venue-reader/wiki/Dictionary-Sources#standard-status) explains how this is decided.

A tag the selected dictionary does not define is still named and placed
against standard FIX when FIX Latest or a bundled version knows it: `1328=…`
on a FIXT line with `ApplVerID(1128) = 7` reads **RejectText** (1328), *Not in FIX.5.0, introduced in
FIX.5.0SP1*, and the raw value. Under a custom dictionary a line above the
note says the dictionary lacks it — *Not defined by "desk"*. Nothing else is
claimed: no datatype, description or lifecycle line, and a versioned link only
where the tag is standard in the line's version. A tag neither source knows,
or one the sources dispute, has no hover; the `unknownTag` diagnostic
([Diagnostics](https://github.com/sergluka/venue-reader/wiki/Diagnostics)) still says the dictionary lacks it.

For a tag no line carries, [`fix.describeTag`](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#fixdescribetag) answers from
FIXT 1.1 for a transport field and otherwise from the newest version that
defines the tag, with that tag's lifespan in place of a note about any one
version.
