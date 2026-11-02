# Loading custom dictionaries

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

Each dictionary source must contain the definitions needed for its role.
A custom source does not inherit missing fields, enum values, messages, or
groups from bundled dictionaries.

You can bind separate transport and application sources. The server keeps each
field associated with its source, including inside nested groups. The same tag
can have different types or enum labels in the two sources. See
[FIX versions](https://github.com/sergluka/venue-reader/wiki/FIX-Versions) for transport and application roles.

Hover compares each field of a custom dictionary with standard FIX for the
line's version and marks the ones that version does not define; see
[Hover](https://github.com/sergluka/venue-reader/wiki/Inspecting-Logs#hover).

## Supported format

Use a QuickFIX XML file with a `<fix>` root. The loader reads fields, enums,
header and trailer definitions, messages, components, and nested groups. It
expands component references. Header and trailer definitions can contain groups.

**Limit:** The loader accepts files, not directories. Each external file is
limited by `limits.dictionaryBytes`; the default is 16 MiB.

A declared message or group with no members is complete and empty. It does not
mean that definitions are missing. An empty `<group/>` is still a group, so
its counter is marked as a count. The first member of a group identifies the
start of each entry.

A dictionary with one of these defects is refused. The error starts with the
file's path and says where the defect is. Other dictionaries in the same
configuration still load.

| Defect | Error |
|---|---|
| Malformed XML | the XML parser's message |
| No `<fix>` root, or no `<fields>` section | `expected <fix> root element`, `expected <fields> root element` |
| A field number that is not a number | `tag is not a number: "abc"` |
| A field numbered 0 or 4294967295 | `field A has number 0, outside the tag range 1 to 4294967294` |
| A group counter or component that the file does not define, referenced from any component, used or not | `component AttrbGrp refers to group counter "NoInstrAttrib", which the file does not define` |
| A component that contains itself | `component A contains itself (A → B → A)` |
| A message without `msgtype`, without `name`, or without both | `message NewOrderSingle has no msgtype`, `the message with MsgType(35) = D has no name`, `a message has neither a name nor a msgtype` |
| No `<messages>` section, or an empty one | `declares no messages` |
| Components and groups nested deeper than 32 levels | `component/group nesting deeper than 32` |
| A dictionary that expands to more than 1 048 576 member declarations | `expands to more than 1048576 member declarations` |
| More than 65 535 fields, messages or groups, or as many members or component rows in one scope | `too many fields (more than 65535)` |
| More than 65 535 enum values in one field | `field 35 has too many enum values (more than 65535)` |

The following defects do not prevent loading. The server reports an error
when it must drop a declaration or choose between conflicting declarations.
It reports a warning when no declared information is lost.

Reports start with `dictionary "x.xml" loaded with an error: …` or
`dictionary "x.xml" loaded with a warning: …`. At most 20 defects are listed,
with errors first. If more remain, `… and N more` uses the highest severity
among the omitted defects.

| Defect | What the server does | Severity | Message |
|---|---|---|---|
| A reference to a field that the file does not define, from any component, used or not | Skips the reference | Error | `message MarketDataRequest refers to field "PriceAggregation", which the file does not define; skipped` |
| A field name defined with two numbers | The name refers to the last number; both tags stay defined | Error | `field TargetStrategy is defined with two numbers, TargetStrategy(847) and TargetStrategy(50001); the name refers to TargetStrategy(50001)` |
| A message type defined more than once | Merges every definition, named after the first | Warning under one name, error when a definition has another name | `message NewOrderSingle, MsgType(35) = D, is defined twice; merged into one`, `message NewOrderSingle, MsgType(35) = D, is defined 3 times, also as OrderSingle, NOS; merged into one under NewOrderSingle` |
| A tag listed twice in one header, trailer, message or group entry, directly or through components | Keeps one member at the first position, with the strictest declaration's requiredness, group and components; a field marked `repeating="Y"` may be listed again, identically, without a report | Warning when every declaration is the same, error when they differ | `message RegistrationInstructions, MsgType(35) = o, lists OwnershipType(517) twice; merged into one` |
| A group counter listed in one scope both as a plain field and as a group | Keeps the group, with its requiredness and components, at the first position | Warning | `message ExecutionReport, MsgType(35) = 8, lists NoPartyIDs(453) as a plain field and as a group; the group is kept` |

One discrepancy loads without a report: a tag number defined under two
names keeps the last definition, and both names resolve.

The source's FIX version comes from XML metadata, for example
`<fix type="FIX" major="4" minor="4">`. It is not inferred from filenames.
`applicationVersion` declares binding identity, without changing this metadata;
a declaration contradicting a non-FIXT application source is rejected.
There is no `dictionaries[].version` option. Direct loading of FIX
Orchestra XML is not supported; Orchestra is used to build bundled metadata.

A working synthetic example is
[included](https://github.com/sergluka/venue-reader/blob/master/xml/custom/synthetic/oe-fix44.xml).

## Registering and selecting dictionaries

**Requires explicit permission:** To read XML files, enable `allowDictionaryPath`
in personal TOML or global LSP settings. A project file or modeline cannot
grant this permission. See [dictionary file access](https://github.com/sergluka/venue-reader/wiki/Security#dictionary-file-access).

Bindings that use only bundled sources do not need file access. The following
is a global LSP `fix` section:

```json
{
  "allowDictionaryPath": true,
  "dictionaries": [
    {
      "name": "custom44",
      "path": "/path/to/custom-fix44.xml",
      "default": true
    }
  ]
}
```

| Binding form | Sources and identity |
| --- | --- |
| FIX4 `path` | One XML source supplies transport and application. |
| FIX5 `path` | XML application plus bundled `FIXT.1.1`. |
| Transport-only FIXT `path` | One transport source; no application default. |
| Combined FIXT `path` | One source supplies both roles; requires `applicationVersion`. |
| `transport` + `application` | Complete pair with independent sources. |
| `transport` alone | Family retaining transport while application resolves per line. |
| `transport = "FIX.4.4"` + modern `application` | Explicit modern FIX4 profile. |

An entry supports `name`, `path`, `transport`, `application`,
`applicationVersion`, `extensionPack`, `customVersion`, and `default`.
Optional strings and identity fields are absent unless supplied. An omitted
`path` is absent; an explicitly blank path is rejected.

`extensionPack` is a nonnegative integer, including explicit zero.
`customVersion` is a nonblank string. Bindings do not modify the XML source.
Separate bindings can use the same file with different names or identities.

Every definition requires a nonblank, unique `name` and either `path` or
`transport`. Do not combine `path` with `transport` or `application`. The table
above shows how each binding form supplies the two roles.

Explicit bindings use `transport` and optional `application`, each naming a
bundled source or an XML file, never another registration. An explicit
`transport = "FIX.4.4"` can accompany a `FIX.Latest` application source.
An explicit `application` source supplies application bodies even if its XML
also declares a header or trailer; those definitions do not replace the
selected transport.

The following fields describe the application identity used to match messages
to the binding:

| Field | Meaning |
| --- | --- |
| `applicationVersion` | Canonical application release, such as `FIX.5.0SP2`, corresponding to `ApplVerID(1128)`. Normally read from the application XML root. Required for a combined FIXT-rooted source, whose root identifies only the transport. |
| `extensionPack` | Optional official FIX Extension Pack number, corresponding to `ApplExtID(1156)`. Extension packs introduce changes between FIX releases. |
| `customVersion` | Optional agreed application-profile identifier, corresponding to `CstmApplVerID(1129)`. It identifies a profile that extends or restricts the base FIX definitions; its string format is defined by the integration. |

Omit `extensionPack` and `customVersion` unless the dictionary describes an
application identity with those additional identifiers. A dictionary containing
custom fields does not automatically require `customVersion`. The binding's
`name` is a separate server-local selector.

The XML must already contain the definitions for the declared release,
extension pack and custom profile. These settings describe that identity;
they do not add definitions or rewrite XML metadata. An explicit
`applicationVersion` must agree with non-FIXT application XML metadata.
The current loader reads the release from the XML root and takes extension-pack
and custom-profile identity from these configuration fields.
See [FIXT 1.1, Extension Pack Support and Custom Application Version Support](https://www.fixtrading.org/wp-content/uploads/download-manager-files/FIX_Transport_1.1.pdf#page=9).

By default, a registered dictionary must be selected by name. Set
`default = true` to use it automatically for messages with its exact
transport/application identity. Registration alone does not replace bundled
defaults. File sources require `allowDictionaryPath`; bindings using only
bundled sources are available without it.

To keep multiple dictionaries available and select one per project:

```toml
# .venue-reader.toml
dictionary = "custom44"

[[dictionaries]]
name = "custom44"
path = "dict/custom-fix44.xml"

[[dictionaries]]
name = "alternate44"
path = "dict/alternate-fix44.xml"

# FIX5 path shorthand pairs the application with bundled FIXT.
[[dictionaries]]
name = "custom-sp2"
path = "dict/FIX50SP2.xml"

# Sources are canonical bundled identifiers or XML files, never binding names.
[[dictionaries]]
name = "custom-pair"
transport = "dict/FIXT11.xml"
application = "dict/FIX50SP2.xml"

# Transport family: resolve the application from each message or explicit default.
[[dictionaries]]
name = "custom-transport"
transport = "dict/FIXT11.xml"

# A combined FIXT-rooted file needs application identity.
[[dictionaries]]
name = "combined"
path = "dict/combined.xml"
applicationVersion = "FIX.5.0SP2"

# Modern FIX4 profile: select it explicitly.
[[dictionaries]]
name = "fix44-latest"
transport = "FIX.4.4"
application = "dict/latest.xml"
applicationVersion = "FIX.Latest"
```

Use this project example instead of registering the same names globally.
Names must be unique across the applicable global and project files. They
cannot reuse bundled names.

Before validating defaults, a higher-priority layer replaces lower-priority
default claims for the same exact identity. The server then rejects conflicting
claims that remain. It also rejects defaults that assign different physical
transport sources to the same `BeginString(8)`.

These conflicts disable the affected custom defaults and produce errors.
Their named bindings remain selectable. Bundled defaults remain available.

The same definition arrays are supported in personal TOML, but a top-level
`dictionary` selector is not. Selection can come from project TOML, a
modeline such as `# fix: dictionary=custom44`, or `fix.useDictionary` for a
globally registered name. Bundled names such as `FIX.4.4` always select
bundled data even when a custom version default exists.

A project or modeline selector can also be a path when file access is enabled.
Absolute paths and prefixes `./`, `../`, or `~/` identify path selectors;
other strings are dictionary names. Modelines cannot declare dictionary
arrays. Direct paths use the same shorthand rules as `path`; they cannot
express a separate two-file pair. `fix.useDictionary` accepts canonical
bundled names and committed global binding names only and does not load XML.

Use [`fix.listDictionaries`](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#fixlistdictionaries)
to discover those session choices. It includes all nine bundled choices
and successfully registered personal/global names, with display labels and
binding source information. It excludes project-only names and registrations
blocked by path policy. The earliest successful registration wins a duplicate
name; a personal definition therefore wins over a later global LSP definition.
Listing neither reloads XML nor changes the session selection.

Selection does not change `BeginString(8)`. A selected complete pair supplies
application identity before `defaultApplVerID`. Explicit message selectors must
match that exact identity. On a mismatch, the server discards the whole pair
and its defaults for that line, resolves the matching default pair, and reports
`dictionaryVersion`.

Only a transport-only family lets the application change for each message.
Selecting a dictionary does not enable dictionary decoding for fragments that
lack `BeginString(8)`. See [FIX versions](https://github.com/sergluka/venue-reader/wiki/FIX-Versions).

## Path resolution

| Source | Relative dictionary paths resolve against |
| --- | --- |
| Personal/project TOML definition | The directory containing that TOML file. |
| Modeline path selector | The document's directory. |
| Global LSP definition | The initialization root: first workspace folder, otherwise `rootUri`. |

Only a leading `~/` is expanded. There is no shell, environment-variable,
or glob expansion. Global relative paths without an initialization root are
rejected; the process working directory is not used as a fallback.
Paths refer to the server's filesystem.
