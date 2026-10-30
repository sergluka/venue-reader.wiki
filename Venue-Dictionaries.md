# Venue examples

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

Choose the dictionary for the exact API, session type and release that produced
the log. Order entry, market data and drop copy can have different dictionaries
at the same venue. The examples below are original configuration snippets;
paths and registration names are illustrative. They describe dictionary loading,
not venue certification or session connectivity.

Obtain files from the publisher under the terms applicable to those files.
This section links to official resources without reproducing venue XML, field
tables or logs. Public availability does not establish redistribution permission,
and this project's license does not relicense externally obtained dictionaries.

Enable `allowDictionaryPath = true` in personal TOML or global LSP settings
before using file sources; a project file or modeline cannot grant file access.
Each example below is an independent `.venue-reader.toml` configuration. Paths are
relative to that file. Adjust them to your locally obtained files. If combining
examples, keep one top-level `dictionary` selector and unique binding names.
The server attempts to load every registered file.

## Binance Spot

Publisher: [FIX API and schema links](https://developers.binance.com/en/docs/products/spot/fix-api).

The FIX4.4 order-entry schema covers order entry and drop copy; market data has
its own schema. A FIX4 `path` supplies both transport and application definitions.

```toml
# .venue-reader.toml
dictionary = "binance-spot-oe"

[[dictionaries]]
name = "binance-spot-oe"
path = "dict/binance/spot-fix-oe.xml"
```

For market-data logs, register `spot-fix-md.xml` under a separate name and
select that binding. Do not assume the order-entry schema covers market data.

## Coinbase Exchange

Publisher: [Dictionary downloads](https://docs.cdp.coinbase.com/exchange/fix-api/dictionary-downloads).

The FIX5.0 interfaces publish separate transport and application files. Use both
files from the same session directory and dictionary release.

```toml
# .venue-reader.toml
dictionary = "coinbase-exchange-oe"

[[dictionaries]]
name = "coinbase-exchange-oe"
transport = "dict/coinbase-exchange/order-entry/FIXT11-prod-sand.xml"
application = "dict/coinbase-exchange/order-entry/FIX50-prod-sand.xml"
```

For market data, register a separate pair from the `market-data` directory.
The supplied FIX4.2 order-entry file `FIX42-prod-sand.xml` instead uses a single
`path`, with no `transport` or `application` fields. Its application release
comes from the XML root; no `applicationVersion` annotation is needed.

## Coinbase International Exchange

Publisher: [Dictionary downloads](https://docs.cdp.coinbase.com/international-exchange/fix-api/dictionary-downloads).

Register the matching FIXT1.1/FIX5.0 pair from `order`, `marketdata` or `dropcopy`.
These API profiles are separate from Coinbase Exchange.

```toml
# .venue-reader.toml
dictionary = "coinbase-intx-oe"

[[dictionaries]]
name = "coinbase-intx-oe"
transport = "dict/coinbase-intx/order/FIXT11.xml"
application = "dict/coinbase-intx/order/FIX50.xml"
```

For market data or drop copy, use both files from the corresponding directory
and register a distinct binding. The shared filenames do not mean the files
are interchangeable between session types.

## Kalshi

Publisher: [FIX documentation](https://docs.kalshi.com/fix/common-components),
[dictionary download](https://assets.kalshi.com/fix/kalshi-fix-dictionary.xml).

The combined dictionary has a FIXT1.1 root and supplies both transport and
application definitions. Its root does not identify the SP2 application release,
so the binding needs `applicationVersion`.

```toml
# .venue-reader.toml
dictionary = "kalshi"

[[dictionaries]]
name = "kalshi"
path = "dict/kalshi/kalshi-fix-dictionary.xml"
applicationVersion = "FIX.5.0SP2"
```

Without the application identity, this combined `path` registration is rejected.
Do not assign an extension pack or custom-profile identifier merely because the
file contains venue-specific definitions.

## Nadex / CDNA

Publisher: [repository at the inspected revision](https://github.com/NadexWeb/cdna-quickfixj-customization/tree/4d022b972e657bafea7fb4e9fb462d8195c9afd8).

The published combined `fixt11-dcm-schema-client (2).xml` has a FIXT1.1 root.
The following recipe uses its definitions for the publisher's SP2 application
profile; it refers to the pinned revision, not every Nadex/CDNA release.

```toml
# .venue-reader.toml
dictionary = "nadex-cdna"

[[dictionaries]]
name = "nadex-cdna"
path = "dict/nadex/fixt11-dcm-schema-client (2).xml"
applicationVersion = "FIX.5.0SP2"
```

In that revision, the separate `FIX50SP2.modified.xml` file declares a FIX5.0
root without SP2 metadata. Assigning `applicationVersion = "FIX.5.0SP2"` to
that file is rejected because it contradicts the XML root. The combined-file
recipe supplies the missing application identity without changing publisher XML.

## Nasdaq INET Nordic

Publisher: [protocol specifications](https://www.nasdaq.com/products/european-markets/inet-nordic-protocol-specifications).

Obtain a matching QuickFIX XML dictionary through an authorized publisher source
for the exact interface and release. Choose the binding from the file's XML root
and source roles: a conventional FIX4 file uses `path`; separate transport and
application files use a pair; a combined FIXT file needs `applicationVersion`.

A specification's interface revision is not its FIX application release. The
linked specifications alone do not establish that a loadable QuickFIX XML file
is available, or that one dictionary covers every Nasdaq market/interface.

## Euronext Optiq

Publisher: [IT documentation](https://connect2.euronext.com/en/it-documentation).

Use a QuickFIX XML dictionary for the exact Optiq interface and release when
available under applicable terms. Register separate transport/application files
as a pair, or annotate a combined FIXT file with its documented application
release. Determine the form from the actual files, not the venue name.

A FIX message specification PDF cannot be loaded as a dictionary. The publisher
link is a documentation entry point, not a claim that a public QuickFIX XML
file exists for every Optiq interface or that its redistribution is permitted.

## Other supported dictionary arrangements

These generic recipes complete the [supported binding forms](https://github.com/sergluka/venue-reader/wiki/Dictionaries#registering-and-selecting-dictionaries).
They are not attributed to a particular venue. The SP2 application file must
have XML metadata declaring SP2; the Latest file must be QuickFIX XML with
`version="FIX.Latest"`, not an Orchestra or Unified Repository source.

```toml
# .venue-reader.toml
dictionary = "application-sp2"

# Application-only FIX5 XML: use bundled FIXT transport.
[[dictionaries]]
name = "application-sp2"
path = "dict/FIX50SP2.xml"

# Pure FIXT XML with only administrative messages.
[[dictionaries]]
name = "session-dictionary"
path = "dict/FIXT11.xml"

# Transport family: resolve the application separately for each message.
[[dictionaries]]
name = "transport-family"
transport = "dict/FIXT11.xml"

# Modern application definitions carried over FIX4 transport.
[[dictionaries]]
name = "modern-fix44"
transport = "FIX.4.4"
application = "dict/FIXLatest.xml"
```

For an explicit pair, either source can also be a canonical bundled identifier:
for example, `transport = "FIXT.1.1"` with a local `application` file. Preserve
a venue's transport dictionary when its header or administrative definitions
are needed. Definitions may also be registered in personal TOML or global LSP
settings; the project `dictionary` selector is separate from registration.

For another log, select a registered binding by name, for example with
`# fix: dictionary=coinbase-exchange-oe` in a document modeline. A named binding
can represent a complete pair; a direct XML path cannot supply a second source
or the required identity annotation for a combined FIXT dictionary. For global
registrations, `fix.useDictionary` can select the registered name.

## Identity and selection pitfalls


- **Read the XML root, not the filename.** FIX application roots supply their
  release, including a declared service pack. A FIXT root identifies transport
  only: a combined file needs `applicationVersion`, including when it is used
  as an explicit `application` source. Without that annotation a combined
  FIXT `path` registration is rejected, not treated as transport-only.
- **Omit extra identifiers unless the profile actually uses them.**
  `extensionPack` identifies an official FIX Extension Pack; `customVersion`
  identifies an agreed application profile. Custom fields alone imply neither.
  Their values must come from the profile's specification, not an example or
  filename. The loader takes these two identifiers from configuration; they
  describe definitions already present in the XML, rather than applying patches.
  Absent `extensionPack` and explicit zero are distinct identities.
- **Registering is not selecting.** Choose `dictionary` for a project/modeline,
  or add `default = true` for automatic matching of that binding's exact identity.
  Multiple venue profiles for the same identity should normally remain named
  selections; competing defaults are disabled. A default registration does not
  supply a missing FIXT application version. A selected complete pair does;
  otherwise configure `defaultApplVerID` when needed. Logon-derived defaults
  and full session processing are not implemented.
- **Selection still checks message identity.** `BeginString(8)` must be valid;
  FIX5 messages use `FIXT.1.1`, not `FIX.5.0SP2`. Explicit `ApplVerID(1128)`,
  `ApplExtID(1156)` and `CstmApplVerID(1129)` must match a selected complete pair.
  A mismatch discards that pair and resolves matching defaults, with a
  `dictionaryVersion` diagnostic. Selection currently cannot force a mismatch.
  A transport family instead keeps transport while resolving the application.
- **Exact identities require exact dictionaries.** FIX.Latest, extension packs,
  custom profiles and older unbundled application releases require external
  definitions. The server does not substitute the nearest bundled release.
  If an application source cannot be resolved, its body remains raw; available
  transport definitions can still describe the header and trailer.
- **Not every XML file is a QuickFIX dictionary.** FIX Orchestra, Unified
  Repository XML, FIXML, SBE schemas and publisher PDFs are not directly loaded
  by the QuickFIX XML loader. Imported definitions aid decoding; they do not
  certify venue compatibility or provide full schema/session validation.
