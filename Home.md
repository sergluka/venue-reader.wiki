# Venue Reader documentation

Venue Reader helps you read FIX logs in an editor. It shows field names, values,
message details, and repeating groups. All analysis runs locally.

Start with the [project README](../venue-reader/README.md) for a short introduction
and build instructions. These pages describe the current implementation.
The project is evolving; its features and settings may change.

**Local documentation:** Keep `venue-reader` and `venue-reader.wiki` in sibling directories.
GitHub Wiki is not published yet. Links between these checkouts currently work
in local Markdown viewers; they are not hosted GitHub links.

## Find what you need


**Getting started**

- [Running the server](Running-the-Server.md)
- [Inspecting logs](Inspecting-Logs.md)

**Configuration**

- [Configuration sources and examples](Configuration.md)
- [Settings reference](Configuration-Reference.md)

**Dictionaries**

- [FIX versions](FIX-Versions.md)
- [Loading custom dictionaries](Dictionaries.md)
- [Venue examples](Venue-Dictionaries.md)
- [Bundled dictionary sources](Dictionary-Sources.md)

**Technical reference**

- [Diagnostics and quick fixes](Diagnostics.md)
- [LSP methods and commands](LSP-Reference.md)
- [Semantic tokens](Semantic-Tokens.md)
- [Security](Security.md)

**Help and contribution**

- [Troubleshooting](Troubleshooting.md)
- [Contributing](Contributing.md)

## Choose a starting point

- First use: [run the server](Running-the-Server.md), then
  [inspect a log](Inspecting-Logs.md).
- Change its behavior: read the [configuration guide](Configuration.md).
  Use the [settings reference](Configuration-Reference.md) to check defaults.
- Load an XML dictionary: read [dictionary bindings](Dictionaries.md) and
  [file-access permissions](Security.md#dictionary-file-access).
- Missing labels or diagnostics: start with [troubleshooting](Troubleshooting.md).
- Connect an LSP client: use the [protocol reference](LSP-Reference.md).

## License and sources

The project uses the [Apache-2.0 license](../venue-reader/LICENSE).
See [NOTICE](../venue-reader/NOTICE) and
[third-party licenses](../venue-reader/THIRD_PARTY_LICENSES.txt) for attribution
and the licenses of bundled data. Public dictionary sources are described in
[Bundled dictionary sources](Dictionary-Sources.md).
