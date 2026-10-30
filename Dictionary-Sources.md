# Bundled dictionary sources

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

The dictionaries are built from public sources and compiled into the binary:

| Source | Contribution | License |
| --- | --- | --- |
| [QuickFIX/J](https://github.com/quickfix-j/quickfixj) | Per-version fields, messages, header/trailer definitions, repeating groups, and declared enum values. | QuickFIX Software License 1.0. |
| [FIX Trading Community Orchestra](https://github.com/FIXTradingCommunity/orchestrations) | Descriptions, enum labels, lifecycle metadata, and selected missing enum values. | Apache-2.0, © FIX Protocol Ltd. |

QuickFIX/J defines which fields, messages, and groups belong to each version.
FIXT 1.1 remains a standalone transport source; FIX 5.0/SP1/SP2 tables retain
their original application membership. Metadata is projected from the FIX
Latest Orchestra file; descriptions
therefore come from that source rather than an exact historical manual for
every version.

Enum enrichment adds codes from a field's own code set only when Orchestra
dates them to that version or earlier and does not attribute them to an
extension pack. Shared code sets only relabel existing values. `MsgType(35)`
is never extended beyond the version's message definitions.
QuickFIX/J values already present remain, even where they reflect a later
extension pack.

Pinned commits, source hashes, projection rules, and regeneration instructions
are in [Bundled dictionary data](https://github.com/sergluka/venue-reader/blob/master/xml/README.md). Licensing and attribution are
preserved in [THIRD_PARTY_LICENSES.txt](https://github.com/sergluka/venue-reader/blob/master/THIRD_PARTY_LICENSES.txt) and
[NOTICE](https://github.com/sergluka/venue-reader/blob/master/NOTICE). Dictionaries are not downloaded at runtime.

## Standard status

The two sources disagree in places, and neither is always right. FIX Latest
says what is standard FIX; the QuickFIX/J files say what each version
contained. Hover states only what both support or what only one could know, and
says nothing where they disagree:

- 4,751 extension-pack tags are only in FIX Latest: standard, newer than any
  bundled dictionary.
- 40 retired tags are only in QuickFIX/J: standard once, removed since.
- 6 tags in the user-defined range (5000–39999) are only in QuickFIX/J's FIX 5.0
  file: not standard. They read *Custom field* even under the bundled FIX 5.0
  dictionary.
- 39 application (version, tag) pairs are dated differently by the two: no
  claim is made, and 38 application tags show no introduction date. Transport membership is checked
  against standalone FIXT, separately from application chronology; it has no
  such disagreements.
- Enum values: QuickFIX/J lists them unevenly and the bundled tables complete
  them from FIX Latest where release metadata permits, so no claim is made
  about values yet.

Examples and how the counts are pinned are in
[Bundled dictionary data](https://github.com/sergluka/venue-reader/blob/master/xml/README.md#standard-status--two-witnesses).
