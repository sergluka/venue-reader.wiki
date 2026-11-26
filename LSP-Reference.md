# LSP methods and commands

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

For user-facing functions and their native or plugin access paths, see
[Editor compatibility](https://github.com/sergluka/venue-reader/wiki/Editor-Compatibility).
This page defines the protocol contract; client support is recorded in that matrix.

| Method | Function / requirement |
| --- | --- |
| `textDocument/didOpen`, `didChange`, `didClose` | Incremental document synchronization. |
| `textDocument/hover` | Dictionary descriptions and field context. |
| `textDocument/inlayHint`, `inlayHint/resolve` | Labels, group paths, summaries, and resolved hover content. |
| `textDocument/codeLens`, `codeLens/resolve` | Message-summary titles. Disabled if the client explicitly cannot resolve the `command` property. |
| `textDocument/selectionRange` | Structural selection expansion. |
| `textDocument/documentSymbol` | Nested outline; requires `hierarchicalDocumentSymbolSupport`. |
| `textDocument/codeAction`, `codeAction/resolve` | Range quick fixes and whole-document `source.fixAll`; requires code-action literals and `workspaceEdit.documentChanges`. Lazy edits also require `dataSupport` and resolve support for `edit`. |
| `textDocument/semanticTokens/range` | Advertised when the client declares range requests. |
| `textDocument/semanticTokens/full`, `textDocument/semanticTokens/full/delta` | Advertised instead of range mode when range requests are not declared. |
| `textDocument/publishDiagnostics` | Server-pushed diagnostics. |
| `workspace/executeCommand` | The commands below. |
| `workspace/configuration`, `workspace/didChangeConfiguration` | Global settings retrieval and refresh. |
| `workspace/didChangeWorkspaceFolders` | Update project configuration discovery. |

The server negotiates UTF-8 positions when supported and otherwise uses
UTF-16. It supports the standard initialization/shutdown lifecycle,
`$/cancelRequest`, `$/setTrace`, and work-done progress for diagnostics, document
symbols and eagerly calculated fix-all requests.
It requests inlay-hint, code-lens, and semantic-token refreshes only when
supported by the client.

When only range semantic tokens are advertised, a full or delta request
succeeds with JSON `null`. Advertised range, full and delta requests use the
same source-byte budget. See the
[semantic token request limits](https://github.com/sergluka/venue-reader/wiki/Semantic-Tokens#request-limits).

There is no completion, formatting, rename, definition/reference navigation,
or pull diagnostics. Despite the `documentLink.url`
setting name, `textDocument/documentLink` is not a capability: reference
links are embedded in hover and hint content.

## Document symbols

`textDocument/documentSymbol` requires the client's
`hierarchicalDocumentSymbolSupport` capability. The server advertises
`documentSymbolProvider: { workDoneProgress: true }`.

A `partialResultToken` requests incremental arrays of complete message-root
subtrees in document order. Every result item is then sent through `$/progress`
with that token; the final successful result is an empty array. Without that
token, the server returns one final array. Result and work-done tokens must be
separate.

With a `workDoneToken`, the server begins progress when the job is queued,
reports waiting while it remains queued, and ends progress on every terminal
path. Classification of the captured lines fills the first 10 percent. The
build of the answered message roots fills the remainder, in proportion to the
roots built. The percentage measures generation, not elapsed time, received
symbols or exhaustive coverage. Work-done end does not terminate the
request; the final response does.

One dedicated worker enumerates immutable snapshots. It reads valid line
analyses without populating cache slots or refreshing eviction marks, and uses
transient analysis on misses. The initial classification pass reserves the
item budget for message roots before allocating children.

The request-wide recursive `limits.documentSymbolItems` cap includes the human
truncation marker. Marker names are:

- `… N more messages` for omitted message roots;
- `… Some fields/groups omitted` for omitted children;
- `… N more messages; some fields/groups omitted` for both.

Its zero-width range points at the first affected physical line. If a necessary
marker cannot fit, it replaces the last otherwise returned root and its whole
subtree; that root counts as omitted. Earlier children are not redistributed.
Complete results exactly at the cap need no marker. The marker is an ordinary
symbol subject to search, kind filters and sorting. There is no separate
completeness notification, and absence of a visible marker is not proof of
exhaustive coverage.

Normal batches target 256 recursive items or 64 KiB, with a 20 ms active-work
flush target checked at root boundaries. The first safe root is flushed after
classification. An indivisible larger root is sent alone, with no new total or
single-root byte ceiling. Prepared-job/output queues are unbounded; a slow
consumer can accumulate queued data. These are batching targets, not strict
memory or latency bounds.

Explicit cancellation returns `RequestCancelled` (-32800). An edit, close or
reopen after a snapshot job starts returns `ContentModified` (-32801), for both
token and final-only requests. Clients must discard partial results after a
non-cancellation error. Requests still waiting for initial configuration retain
their existing deferred behavior, including an empty outline after close.

## Code-action requests

The server advertises `quickfix` and `source.fixAll` when the client supports
code-action literals and versioned document edits
(`workspace.workspaceEdit.documentChanges`). Both use the same enabled repair
providers. Integrity is the only current provider. See
[Diagnostics](https://github.com/sergluka/venue-reader/wiki/Diagnostics) for eligibility.

`context.only` filters the available kinds:

| `context.only` | Response scope |
| --- | --- |
| Omitted | All applicable implemented kinds: range quick fixes and fix-all. |
| `["quickfix"]` | Individual quick fixes in the requested range. |
| `["source.fixAll"]` or `["source"]` | At most one whole-document fix-all action. |
| `["quickfix", "source.fixAll"]` or `[""]` | Range quick fixes and at most one whole-document action. |
| `[]` or unrelated kinds | No actions. |

Kind matching is hierarchical: a parent includes its descendants. An unsupported
child such as `source.fixAll.other` does not select `source.fixAll`.
Both invoked and automatic requests can discover fix-all. Automatic requests
never start an eager whole-document scan.

With `textDocument.codeAction.dataSupport: true` and resolve support for `edit`,
the server advertises `codeActionProvider.resolveProvider: true`. Discovery returns
fix-all with its title, kind and opaque `data`, without calculating document edits.
The client sends that action to `codeAction/resolve` when selected. Resolution
preserves the action's properties and adds one versioned `TextDocumentEdit`.
Fix-all combines repairs into one `TextEdit` spanning the first through last
changed bytes, preserving intervening text and exact line endings. This avoids
thousands of client buffer mutations. Range quickfixes retain compact,
non-overlapping edits. Repaired lines and text copied into the enclosing edit
must be valid UTF-8; invalid text fails the action without partial edits.
The calculation runs on the background worker.
The server does not apply the edits itself or return a command to apply them.

Discovery checks whether any safe repair provider is enabled, without scanning
for individual findings. If none is enabled, it returns a disabled action with
a reason when the client supports disabled actions, otherwise omits it. An enabled
lazy action can resolve to an empty edit when no line needs an eligible repair.

Clients without lazy-edit support receive a disabled fix-all with a reason in
ordinary discovery when they support disabled actions; otherwise fix-all is
omitted there. An explicit source-kind request with `Invoked` or no `triggerKind`
retains eager background calculation for these clients. An automatic request does
not use that fallback. An eager scan with no eligible changes returns no fix-all.

A mixed response contains separate individual actions and the aggregate action,
each independently applicable. Each range quickfix combines all eligible repairs
for one line and claims only its original repairable diagnostics; there is no
competing integrity quickfix for that same line. Every range quickfix includes
`isPreferred: true`; the server does not gate this field on the client's
`isPreferredSupport` capability.

If range repair construction fails, an automatic request discards its range
quickfixes and reports the reason through `window/logMessage`. An independently
discovered fix-all remains available; no partial range repair is returned.
Explicitly invoked requests still return `RequestFailed`; cancellation retains
its error response.

Fix-all computes from the document snapshot, ignoring the supplied diagnostic
list and diagnostic publication caps. It covers the whole document regardless of
`range` or `limits.rangeLines`. That range limit still applies to individual
quickfix collection, including mixed discovery requests; an oversized invoked
range makes the mixed request fail. The scan reuses cached analyses without
refreshing eviction marks and analyzes uncached or modified text transiently,
without populating the line cache. Output memory grows with the resulting edits;
there are no repair-specific byte, count or round limits, or automatic repair timeout.

Disabling a rule suppresses only its own checks and repairs. Other enabled repairs
can still run. With integrity disabled, body repairs leave BodyLength(9) and
CheckSum(10) untouched, even if their values become stale.

Cancellation returns `RequestCancelled` (-32800). Fix-all data identifies the
document version, open/close lifetime and repair configuration. Resolving an
action after an edit, close/reopen or relevant configuration change returns
`ContentModified` (-32801). Relevant configuration includes the analysis context,
`limits.lineBytes`, `limits.fieldsPerLine`, diagnostic rule settings and dictionary names. Unchanged refreshes, rendering-only
changes and changes to `limits.rangeLines` leave a discovered fix-all valid.
Malformed action data returns `InvalidParams` (-32602).

The same document and configuration checks invalidate queued or running repair
calculations. Changing `limits.rangeLines` invalidates eager mixed requests that
also collect quickfixes, but not source-only calculations or resolution. Composition
failures return an error; full-document repair errors include the one-based line
number. Repair composition uses UTF-8 text and cannot split Unicode characters.
Composition failures return no partial edit or partial mixed response. After
an edit is delivered, the client enforces its document version; later
configuration-only changes cannot revoke it.

Code-action options advertise `workDoneProgress: true`. Eager requests use their
`workDoneToken` when supplied. Otherwise, including `codeAction/resolve`, the
server creates a token when the client supports `window.workDoneProgress`.
Calculation starts without waiting for token creation; progress notifications
start only after the client accepts it. Progress covers queued and calculating
work, ends on completion or failure, and supports `window/workDoneProgress/cancel`.
Resolution never reuses the discovery request's token. Applying the resulting
edit is the client's responsibility and is outside server progress.
`partialResultToken` does not stream edit fragments: actions and resolved edits
are returned only in the final response.

## Custom commands

Commands are invoked through `workspace/executeCommand`. Examples below show
JSON-RPC requests and matching responses, without LSP `Content-Length` headers.
Initialize the server first. Configuration-dependent requests wait on the server
for their initial configuration. For `fix.decode` and `fix.describeOverrides`,
open the
[synthetic Heartbeat](https://github.com/sergluka/venue-reader/wiki/Inspecting-Logs#usage)
as `file:///work/example.fix`. Examples use default settings and no custom
dictionaries; results depend on the active configuration.
`fix.describeTag` and `fix.listDictionaries` work without an open document.
Discover available command names through
`initialize.capabilities.executeCommandProvider.commands`.

### `fix.decode`

Arguments: `[{textDocument: {uri}, ranges}]`, with a document URI and a nonempty
array of LSP ranges. No input document version is required.
Check for `fix.decode` in
`initialize.capabilities.executeCommandProvider.commands` before invoking it.

The result identifies every requested range and every visited source row,
including empty answers. For this example, open the Heartbeat above at version
1 and include its final newline. Source row 1 is then empty.

Request:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "workspace/executeCommand",
  "params": {
    "command": "fix.decode",
    "arguments": [{
      "textDocument": { "uri": "file:///work/example.fix" },
      "ranges": [
        {
          "start": { "line": 0, "character": 15 },
          "end": { "line": 0, "character": 19 }
        },
        {
          "start": { "line": 1, "character": 0 },
          "end": { "line": 1, "character": 0 }
        }
      ]
    }]
  }
}
```

Response:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "textDocument": { "uri": "file:///work/example.fix", "version": 1 },
    "results": [
      {
        "rangeIndex": 0,
        "lines": [{ "line": 0, "text": "35(MsgType)=0(Heartbeat)" }]
      },
      {
        "rangeIndex": 1,
        "lines": [{ "line": 1, "text": "" }]
      }
    ]
  }
}
```

`rangeIndex` is the zero-based input index. Results keep request order;
overlapping and duplicate ranges repeat output. Within each result, `lines`
includes every selected physical row in ascending order with its zero-based row
number. Blank, non-message and separator-only selections have `text: ""`, as do
lines over `limits.lineBytes` or `limits.fieldsPerLine`. An empty range selects
the field under the cursor. Clients can display the returned row text or filter
empty strings and join the remaining text when row attribution is not needed.

Multiline ranges include both endpoint rows. For example, `(0,0)..(1,0)` has
an entry for row 1 with empty text because the half-open selection touches none
of that row's fields. Reversed endpoints are normalized. A normalized start
row must exist; an end row beyond EOF is clamped to the last physical row.
Columns use the negotiated UTF-8 or UTF-16 encoding and clamp to the row end.

Every field touched by a selection is returned in full. Field text uses `|`
between fields, tag/enum label formats, and group-path settings, regardless of
whether the corresponding inlay hints are enabled. Values that are not valid
UTF-8 use replacement characters. A tag the resolved dictionary lacks but
standard FIX names carries the same marked name as the hints, such as
`1328(RejectText?)=…`.

A label format can itself contain a newline, so use the structured row entries
for attribution instead of splitting `text` on newline.

The sum of inclusive visited rows across all ranges, including overlaps,
cursors, empty rows, and endpoint rows, must fit `limits.rangeLines`.
`limits.decodeResultBytes` limits the compact JSON result value, including
metadata, quoting, and escaping. Its default is 8 MiB (8,388,608 bytes); the
JSON-RPC envelope and framing are excluded. Exactly the byte limit is accepted;
zero refuses every result. Limits are global-only. A limit failure rejects the
whole request without partial text. The byte setting is not a process-memory
limit.

| Error | Cause |
| --- | --- |
| `InvalidParams` (-32602) | Malformed arguments or ranges, a missing or invalid URI, empty ranges, or a normalized start row beyond EOF. |
| `RequestFailed` (-32803) | The document is closed, a configuration-wait limit is reached, or a range-count, visited-row, or result-byte limit is exceeded. |

Validation checks the outer argument shape and typed range elements before
document/configuration availability or the range-count limit. Malformed range
elements therefore return `InvalidParams` even when configuration is still loading,
the document is closed, or the raw range count exceeds its limit. Once the document
is ready, validation checks range count, normalized start rows, then aggregate row
and byte budgets. The first failure determines the error.

A queued decode whose document changes returns `ContentModified` (-32801), rather
than applying its ranges to different text. Cancellation returns `RequestCancelled`
(-32800). See [waiting rules](#waiting-for-configuration) for queue limits.

All rows use the current snapshot of text, dictionaries, and rendering settings
captured when the request is dispatched. The response identifies that snapshot's
version, which can differ from the document version when the response arrives.
The server does not relabel older decoded data with a newer version.

Clients decide whether a snapshot result still applies to their operation. They
can compare the returned version with their request state and check local edits,
document lifetime, URI, attachment, request replacement, or timeout. A version
number alone cannot identify a close/reopen that reuses the same number.

Cancellation is best effort. The current server completes this synchronous
decode before it reads a following `$/cancelRequest`, so cancellation does not
preempt decoding and a successful response can still arrive. Clients must ignore
a late result after cancellation or timeout.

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
Displaying its return value requires a callback or adapter. Native hover answers
for a field under the cursor, not an arbitrary tag without a document. See
[tag-reference access](https://github.com/sergluka/venue-reader/wiki/Editor-Compatibility#message-inspection).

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
`fix.describeTag: no bundled dictionary defines tag N`. The reference link depends
on base configuration. If configuration is not ready, the command waits on the
server instead of requiring a client retry. The waiting rules and limits below
apply to all configuration-dependent requests.

#### Waiting for configuration

`fix.describeTag`, `fix.listDictionaries`, and `fix.useDictionary` wait for initial
base configuration. With configuration-pull support, readiness requires committing
the first successful pull result; initialization settings alone are not enough.
Without pull support, the first successful configuration batch establishes readiness.
No open document is required for these commands.

Document requests wait for the effective configuration of their open document.
This includes hover, code actions, code lenses, inlay hints, resolve requests,
selection ranges, document symbols, semantic tokens, `fix.decode`, and
`fix.describeOverrides`. A closed document does not wait for a future open.

After initial readiness, requests use the last committed configuration while
subsequent updates load, including while a configuration-pull reply is outstanding.
A response does not acknowledge completion of a particular configuration update.
Configuration responses, document notifications, cancellation, and shutdown remain
processable while requests wait.

The shared queue accepts up to 64 requests with a combined logical payload budget
of 1 MiB (1,048,576 bytes), including request IDs and retained variable-size data.
This is not an exact process-memory limit. Each request can wait up to 5 seconds
from admission; further updates do not reset its deadline. Startup bursts exceeding
these limits receive errors rather than unlimited buffering.

| Error | Cause |
| --- | --- |
| `InvalidParams` (-32602) | Invalid arguments; configuration-independent validation precedes waiting. |
| `RequestFailed` (-32803) | Rejected configuration, queue capacity exceeded, waiting deadline reached, or shutdown. |
| `RequestCancelled` (-32800) | The client cancelled the waiting request. |
| `ContentModified` (-32801) | A waiting position/range request no longer matches the text, a code lens or fix-all action is stale, or the document of a waiting source-action request changed, closed or reopened. |

On edits, waiting position/range requests fail rather than apply old positions to
new text. Waiting source fix-all requests also return `ContentModified` after an
edit, close or reopen, including reopening at the same numeric version. This
applies to source-only and mixed requests. Other whole-document requests, such as
document symbols, can use the current version of the same document lifetime.
Resolve requests preserve their stale-item behavior: an outdated inlay hint
returns unchanged, while a stale code lens or fix-all action fails. Other requests retain their
method's closed-document result after close or reopen; no waiting request runs
against a replacement document.

Rejected configuration fails queued requests and base commands with
`configuration is not ready; send a valid configuration update`. Ready document
requests continue using committed settings. Retrying alone cannot repair rejected
settings; send a valid update first.

Cancellation removes a request and releases its queue budget. Normal shutdown fails
queued requests before its own response. Configuration failures and the existing
500 ms configuration-batch deadline can terminate the server before a request's
5-second deadline. Error responses before fatal exit are best-effort; stdio clients
must not assume those responses arrive before the connection closes.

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
committed registry without reading or reloading XML. Use
[`fix.listDictionaries`](#fixlistdictionaries) to discover these session
choices.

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

### `fix.listDictionaries`

Lists the dictionary names accepted by `fix.useDictionary` in one committed
global registry. No open document is required. Check for the command in
`initialize.capabilities.executeCommandProvider.commands` before invoking it.

Arguments: omit `arguments` or send an empty array. The command accepts no
document URI, filter, path or version argument.

Request:

```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "method": "workspace/executeCommand",
  "params": {
    "command": "fix.listDictionaries",
    "arguments": []
  }
}
```

Response excerpt (the other bundled entries are omitted):

```json
{
  "jsonrpc": "2.0",
  "id": 6,
  "result": {
    "dictionaries": [
      {
        "name": "FIX.4.4",
        "label": "FIX.4.4 (bundled)",
        "kind": "bundled",
        "definedIn": null,
        "version": "FIX.4.4",
        "source": "FIX.4.4",
        "transport": { "version": "FIX.4.4", "source": "FIX.4.4" },
        "application": {
          "version": "FIX.4.4",
          "extensionPack": null,
          "customVersion": null,
          "source": "FIX.4.4"
        }
      },
      {
        "name": "FIXT.1.1",
        "label": "FIXT.1.1 (bundled)",
        "kind": "bundled",
        "definedIn": null,
        "version": "FIXT.1.1",
        "source": "FIXT.1.1",
        "transport": { "version": "FIXT.1.1", "source": "FIXT.1.1" },
        "application": null
      }
    ]
  }
}
```

The full response first lists `FIX.4.0`, `FIX.4.1`, `FIX.4.2`, `FIX.4.3`,
`FIX.4.4`, `FIX.5.0`, `FIX.5.0SP1`, `FIX.5.0SP2`, then `FIXT.1.1`.
Committed global names follow in ascending, case-sensitive string order.
An empty custom registry still has these nine bundled choices. Known releases
without bundled dictionaries, paths and version aliases are not extra choices.

| Field | Contents |
| --- | --- |
| `name` | Unique, exact selector. Pass it unchanged to `fix.useDictionary`. |
| `label` | Display text: the name followed by ` (bundled)` or ` (global)`. This format is stable within 0.1.x. Do not parse the label. |
| `kind` | `bundled` or `global`. A global registration can itself use bundled sources. |
| `definedIn` | `null` for bundled choices; otherwise an informational configuration source, such as `client` or a user-file URI/path. Do not parse it or use it as identity. |
| `version`, `source`, `transport`, `application` | The same binding metadata as the selection response from `fix.useDictionary`. Optional application identity dimensions are explicit `null` values. |

Here, `source` identifies dictionary bytes: a canonical bundled identifier or
a resolved file path. `definedIn` identifies the registration origin. In
`fix.describeOverrides.dictionaries`, the same information instead uses `path`
for dictionary bytes and `source` for the configuration origin. Use each
command's documented schema.

Only successfully registered global names are included. These come from personal
TOML and global LSP settings. Project-only names are excluded. The earliest
successful registration wins a duplicate name, so a personal definition wins
over a later global LSP definition of that name. Distinct names for the same
dictionary bytes remain separate choices. A conflicting default claim does not
remove its named choice. Failed registrations, reserved-name collisions and
path registrations blocked by `allowDictionaryPath` are absent.

Listing does not change selection, read XML or refresh configuration. All choices
have session scope. Selecting one remains below project and modeline selectors;
use `fix.describeOverrides` to inspect a document's effective configuration.

The result describes one committed registry, not a reservation. If that registry
stays unchanged and configuration is not rejected, every returned name is accepted
by `fix.useDictionary`. If a configuration update removes the name before
selection, selection fails. If it
rebinds the name, selection uses the new binding. The selection response is
authoritative. Refresh choices on a later invocation and handle selection errors.

Listing and dictionary selection wait for initial base readiness, including
bundled selections. During later refreshes they use the last committed registry,
even while a pull reply is outstanding. See
[waiting rules and limits](#waiting-for-configuration). Do not substitute an empty
or client-maintained list while the server prepares configuration. If configuration
was rejected, send valid settings before requesting a new list or selection.

The compact serialized result has a fixed 1 MiB (1,048,576 byte) maximum,
including metadata, delimiters, quoting and escaping. The JSON-RPC envelope and
framing are excluded. Exactly the maximum is accepted. Excess rejects the whole
request; choices are never truncated. There is no setting, request argument or
pagination to raise this maximum. A larger registry cannot be listed unless its
result is reduced.

| Error | Cause |
| --- | --- |
| `InvalidParams` (-32602) | Malformed command parameters or any nonempty argument array. |
| `RequestFailed` (-32803) | Configuration was rejected, a waiting limit was reached, shutdown began, or the compact result exceeds 1,048,576 bytes. |
| `RequestCancelled` (-32800) | The client cancelled the waiting request. |

The size error is `fix.listDictionaries: result exceeds 1048576 bytes`.
Argument validation comes first, followed by rejected configuration, base
readiness and the result-byte limit.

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
This document registry can contain project-only names and does not list
bundled choices. Use `fix.listDictionaries` for session selection.

It reports the last committed configuration, including while an update is
pending. An open document with no committed configuration waits within the shared
[queue limits](#waiting-for-configuration).
The response can contain canonical filesystem paths, but not document or XML
contents.
