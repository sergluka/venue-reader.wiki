# LSP methods and commands

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

| Method | Function / requirement |
| --- | --- |
| `textDocument/didOpen`, `didChange`, `didClose` | Incremental document synchronization. |
| `textDocument/hover` | Dictionary descriptions and field context. |
| `textDocument/inlayHint`, `inlayHint/resolve` | Labels, group paths, summaries, and resolved hover content. |
| `textDocument/codeLens`, `codeLens/resolve` | Message-summary titles. Disabled if the client explicitly cannot resolve the `command` property. |
| `textDocument/selectionRange` | Structural selection expansion. |
| `textDocument/documentSymbol` | Nested outline; requires `hierarchicalDocumentSymbolSupport`. |
| `textDocument/codeAction` | Integrity quick fixes; requires code-action literals and `workspaceEdit.documentChanges`. |
| `textDocument/semanticTokens/range` | Advertised when the client declares range requests. |
| `textDocument/semanticTokens/full`, `textDocument/semanticTokens/full/delta` | Advertised instead of range mode when range requests are not declared. |
| `textDocument/publishDiagnostics` | Server-pushed diagnostics. |
| `workspace/executeCommand` | The four commands below. |
| `workspace/configuration`, `workspace/didChangeConfiguration` | Global settings retrieval and refresh. |
| `workspace/didChangeWorkspaceFolders` | Update project configuration discovery. |

The server negotiates UTF-8 positions when supported and otherwise uses
UTF-16. It supports the standard initialization/shutdown lifecycle,
`$/cancelRequest`, `$/setTrace`, and diagnostic work-done progress.
It requests inlay-hint, code-lens, and semantic-token refreshes only when
supported by the client.

There is no completion, formatting, rename, definition/reference navigation,
pull diagnostics, or `source.fixAll`. Despite the `documentLink.url`
setting name, `textDocument/documentLink` is not a capability: reference
links are embedded in hover and hint content.

## Quick-fix requests

Integrity quick fixes require code-action literals and versioned document
edits (`workspaceEdit.documentChanges`). Automatic requests must explicitly
include `quickfix` in `context.only`. Manually invoked requests may omit
`context.only`. A request that asks only for another action kind returns no
quick fixes.

See [Diagnostics](https://github.com/sergluka/venue-reader/wiki/Diagnostics) for repair conditions and
[Settings reference](https://github.com/sergluka/venue-reader/wiki/Configuration-Reference) for range limits.

## Custom commands

Commands are invoked through `workspace/executeCommand`. Examples below show
JSON-RPC requests and matching responses, without LSP `Content-Length` headers.
Initialize the server and let configuration finish loading first. For
`fix.decode` and `fix.describeOverrides`, open the
[synthetic Heartbeat](https://github.com/sergluka/venue-reader/wiki/Inspecting-Logs#usage)
as `file:///work/example.fix`. Examples use default settings and no custom
dictionaries; results depend on the active configuration.

### `fix.decode`

Arguments: `[uri, ranges]`, with a nonempty array of LSP ranges.
Returns a single string of decoded fields:

Request:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "workspace/executeCommand",
  "params": {
    "command": "fix.decode",
    "arguments": [
      "file:///work/example.fix",
      [
        {
          "start": {
            "line": 0,
            "character": 15
          },
          "end": {
            "line": 0,
            "character": 19
          }
        }
      ]
    ]
  }
}
```

Response:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": "35(MsgType)=0(Heartbeat)"
}
```

For the [Heartbeat example](https://github.com/sergluka/venue-reader/wiki/Inspecting-Logs#usage), this selects `MsgType(35)` and returns
`35(MsgType)=0(Heartbeat)` with the default label formats.
Output uses `|` between fields and newlines between lines.

Every field touched by a selection is returned in full, even if the selection
covers only part of its tag or value.

Ranges are processed independently in the supplied order; overlapping ranges
repeat output. An empty range selects the field under the cursor. Send
multiple ranges for rectangular or multicursor selections. The total selected
line count must fit `limits.rangeLines`; oversized selections fail rather
than return partial text.

The command uses tag/enum label formats and group-path settings regardless
of whether the corresponding inlay hints are enabled. A tag the dictionary
does not define but standard FIX names carries the same marked name the hint
draws: `1328(RejectText?)=…`.

### `fix.describeTag`

Arguments: `[tag]` or `[tag, value]` — a tag number, and optionally one value
as a string. Returns the tag description as one Markdown string:

Request:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "workspace/executeCommand",
  "params": {
    "command": "fix.describeTag",
    "arguments": [
      150,
      "F"
    ]
  }
}
```

Response:

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": "**ExecType** (150) — char\n\nDescribes the specific ExecutionRpt (e.g. Pending Cancel) while OrdStatus(39) will always identify the current order status (e.g. Partially Filled).\n\n*Introduced in FIX.4.1*\n\n---\n\nValue: `F` — **Trade**\n\nTrade (partial fill or fill)\n\n*Introduced in FIX.4.3*\n\n---\n\n[FIX Reference: onixs.biz](https://www.onixs.biz/fix-dictionary/5.0.SP2/tagNum_150.html)"
}
```

No document is involved, so the command works with none open: a client may
start the server, send `initialize` and `initialized`, and ask. In Neovim,
`vim.lsp.start(config, { attach = false })` starts such a client and
`client:exec_cmd()` sends the command.

The command names no version, because the question is what a tag means rather
than whether some version has it. FIXT 1.1 answers for a transport field: one
that the FIXT header or trailer declares, or one that no FIX 5 release defines,
such as `DefaultApplExtID(1407)`. Hover on a FIXT line places such a field the same way.
Otherwise the newest bundled version that defines the tag answers — the current
meaning, and the fullest code set. The answer carries that tag's own lifespan: when it entered the protocol, when it was
deprecated, and for a tag the protocol dropped, the version that removed it.
Hover's "not in this version" note belongs to a line and is not shown here.
Neither the session's dictionary selection nor `fix.defaultApplVerID` is
consulted, and only bundled tables are read, so a custom dictionary's own
definitions never answer. The reference link points at the pages of the version
that answered.

With a value, hover's value paragraph for it follows: the enum label, its
description and date, and for `MsgType(35)` the message it names. A tag no bundled
version defines but FIX Latest knows is answered with its name and when it
arrived, which is all that source carries.

A tag no bundled version and not FIX Latest defines fails with
`fix.describeTag: no bundled dictionary defines tag N`. Until the client's
configuration has been received and committed, the command fails with
`configuration is not ready, retry later`. The reference link depends on this
configuration, so a client that sends the command on `initialized` must retry.

If the initial configuration was rejected, the error is
`configuration is not ready; send a valid configuration update`.
Retrying the command alone cannot fix this state. Send valid settings first.

### `fix.useDictionary`

Arguments: one bundled or committed global dictionary name:

Request:

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "workspace/executeCommand",
  "params": {
    "command": "fix.useDictionary",
    "arguments": [
      "FIX.4.4"
    ]
  }
}
```

Response:

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "application": {
      "customVersion": null,
      "extensionPack": null,
      "source": "FIX.4.4",
      "version": "FIX.4.4"
    },
    "name": "FIX.4.4",
    "source": "FIX.4.4",
    "transport": {
      "source": "FIX.4.4",
      "version": "FIX.4.4"
    },
    "version": "FIX.4.4"
  }
}
```

Selects that dictionary for the session, below project and modeline selectors.
Personal and global LSP definitions are
available; project-only names and paths are not. The command selects from the
committed registry without reading or reloading XML.

The result preserves `name`, `version`, and `source` and adds both source roles:

| Field | Contents |
| --- | --- |
| `name` | Selected canonical bundled identifier or registered name. |
| `version` | Application release for a complete pair; transport version for a family. |
| `source` | Application source for a complete pair; transport source for a family. |
| `transport` | `{version, source}` for the transport. |
| `application` | `null` for a transport-only family; otherwise `{version, extensionPack, customVersion, source}`. Absent optional identity dimensions are `null`. |

Sources are canonical bundled identifiers or resolved filesystem paths.
For `FIX.5.0SP2`, transport is `{version: "FIXT.1.1", source: "FIXT.1.1"}`;
application is `{version: "FIX.5.0SP2", extensionPack: null, customVersion: null,
source: "FIX.5.0SP2"}`. These describe the selected binding; per-line identity
resolution and mismatch fallback still apply. Conventional single-source
bindings report the same physical source for both roles.

The choice survives configuration updates while its name remains registered.
Removing that name clears the selection; adding it back does not restore the
old choice. Restarting also clears it.

### `fix.describeOverrides`

Arguments: one open document URI:

Request:

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "workspace/executeCommand",
  "params": {
    "command": "fix.describeOverrides",
    "arguments": [
      "file:///work/example.fix"
    ]
  }
}
```

Response excerpt (other `effective` and `sources` entries omitted):

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "dictionaries": [],
    "effective": {
      "hover.enabled": true
    },
    "sources": {
      "hover.enabled": {
        "layer": "default",
        "source": "default"
      }
    },
    "warnings": []
  }
}
```

Returns:

| Field | Contents |
| --- | --- |
| `effective` | Effective settings under canonical dotted keys, including defaults. |
| `sources` | Winning layer and source for each key; modelines also include the assignment's LSP range. |
| `warnings` | Applicable configuration warnings. |
| `dictionaries` | Available dictionary definitions and their source information. |

Each `dictionaries` entry exposes the same `transport` and `application`
objects as `fix.useDictionary`. Its `path` remains the resolved application
source (transport source for a family), and `source` identifies the
configuration layer that registered it, rather than the XML or bundled source.

It reports the last committed configuration, including while an update is
pending. A document with no committed configuration returns `RequestFailed`.
The response can contain canonical filesystem paths, but not document or XML
contents.
