# Troubleshooting

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

## Missing labels or message details

- Tag-name and enum hints are on by default. If they are missing, check
  whether your editor displays inlay hints and whether your
  [configuration](https://github.com/sergluka/venue-reader/wiki/Configuration) disables `inlayHints.tagNames.enabled`
  or `inlayHints.enumValues.enabled`.
- A FIXT application message needs an application identity. Check
  `ApplVerID(1128)`, the selected dictionary pair, or `defaultApplVerID`.
  The server does not infer a default from another log line.
- Check [FIX versions](https://github.com/sergluka/venue-reader/wiki/FIX-Versions) for missing, repeated, unsupported,
  or conflicting identity fields.
- A custom XML file needs `allowDictionaryPath = true` in personal or global
  settings. A project file cannot enable this permission.
- Use `fix.describeOverrides` to inspect the settings and dictionary bindings
  that actually apply to the document.

## Configuration errors

Use the [configuration guide](https://github.com/sergluka/venue-reader/wiki/Configuration#applying-changes-and-troubleshooting)
to distinguish rejected updates from settings omitted with warnings.
Missing configured XML files, file-access failures, and configuration-request
failures are fatal. Configuration batches also have a 500 ms deadline.
Check file paths, permissions, and client responsiveness before restarting.

Configuration-dependent requests wait on the server for initial readiness.
Clients do not need to poll; document requests require an open document. During
later updates, ready requests use the last committed settings. The shared queue
holds up to 64 requests and 1 MiB of logical payload; each request can wait up to
5 seconds. Capacity and deadline errors have distinct messages. Rejected settings
fail waiting requests and base commands, while ready document requests keep using
committed settings. Send a valid settings update to recover. Fatal configuration
errors can close the connection without delivering a waiting request's response.
See [waiting rules and errors](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#waiting-for-configuration).

## Large logs

Requests are bounded to keep large logs usable. The default limits are listed
under [Configuration](https://github.com/sergluka/venue-reader/wiki/Configuration-Reference).

- Code lens returns no summaries for documents above `limits.codeLensLines`.
  For larger logs, use `messageSummary.channels.codeLens = false` and
  `messageSummary.channels.inlayHints = true` to request summaries by range.
- Full and delta highlighting consider the first `limits.semanticTokensFullLines`
  lines and share one `limits.semanticTokensBytes` budget across that prefix.
  A full request logs the line cutoff when the document exceeds the prefix.
  See [semantic token request limits](https://github.com/sergluka/venue-reader/wiki/Semantic-Tokens#request-limits) for how lines share the budget.
- The outline reduces detail when its symbol budget is exhausted, then
  truncates message entries. A text marker explains omitted fields/groups and/or
  messages. It counts inside the cap and may replace the final message root;
  normal picker filtering can hide it. Partial-result support changes delivery,
  not the item cap. Queued output is unbounded, so a slow reader can still use
  substantial memory; one large message can exceed normal batching targets.
- Diagnostics are capped, with a final entry reporting omitted diagnostics.
  More severe findings take priority; within one severity, findings earlier
  in line order are kept first.

Features depend on the client's advertised capabilities. In particular, a
hierarchical outline requires hierarchical document-symbol support. Quickfix
and fix-all require both code-action literals and versioned document edits
(`workspace.workspaceEdit.documentChanges`). Fix-all in the ordinary menu also
needs code-action `dataSupport` and resolve support for `edit`; otherwise a client
with disabled-action support can show why it is unavailable. Custom token colors
depend on the editor's theme configuration.

### Missing annotations

If a line has no hover, summary or highlighting, or `fix.decode` returns
empty text for it, check its first column for an `analysisLimit` warning.
The defaults permit 50 MiB and 1,000,000 FIX fields per line.
The source remains available for editing. A modeline beyond
the byte limit is also skipped. Shortening it or raising the global limit
restores its settings.

If hover works but highlighting disappears on some lines, check
`limits.semanticTokensBytes`. By default one request can highlight 64 KiB
of source.
A range-capable client can request a smaller range. For a full/delta-only
client, raise the byte budget to cover more text within the prefix. Raise
`limits.semanticTokensFullLines` if the missing lines are beyond that prefix.

### Range requests

Above `limits.rangeLines`, inlay hints and range semantic tokens return no data.
Invoked range quickfix requests and `fix.decode` fail instead of returning
partial results. The range limit also applies to mixed quickfix/fix-all requests;
it does not apply to source-only fix-all requests. Automatic range quickfix
requests return no range quickfixes above the limit. If repair construction fails,
an automatic request drops its range quickfixes and logs the reason through
`window/logMessage`; an independently discovered fix-all remains available.
Check the client's server log. Selection expansion still answers every cursor,
but returns whole-line ranges only.

`fix.decode` also rejects answers above `limits.decodeResultBytes`, including
result metadata and JSON escaping. The response includes the version of the
snapshot used for decoding. It does not require an input version or guarantee
that the snapshot is still current when the client receives it.
See [decode arguments and limits](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#fixdecode).

## Editor limitations

The [compatibility matrix](https://github.com/sergluka/venue-reader/wiki/Editor-Compatibility)
is the source for current support statuses and tested editor versions. This
section explains limitations and workarounds; older observations apply only
to their named versions.

### Helix

The current matrix links runtime and source evidence for summary display and
custom command results. A workspace command can reach the server without giving
the editor a way to display the returned text. Hover remains a way to inspect a
field that exists in the document; it does not replace arbitrary-tag lookup or
decoded yank.

For line-start summaries, enable the server's inlay-hint channel and the editor's
inlay-hint display. Long hints consume horizontal space. Check the editor's hint
length limit and window width before treating clipped text as missing server data.
The server has no editor-specific rendering workaround.

The Helix quick-fix smoke check applied the edit but also logged
`codeAction/resolve requires a fix-all action returned by this server`.
The client attempted to resolve an action that already carried its edit, then
used that edit. Check the resulting text and diagnostics; the resolve error alone
does not mean that the quick fix was unapplied. The whole-document `Fix all`
path resolves the server's deferred action normally.

### Neovim

On Neovim **0.12.2 and 0.12.5**, an action requested for the initial state of a
document can apply stale edits if the buffer changes before selection. If the
buffer changes while the action menu is open, dismiss it and request actions
again. This initial-version limitation is separate from positive-version stale
edit rejection; a passing positive-version test does not prove the initial case.

Summary lenses are display-only. Neovim 0.12.0 and 0.12.6 were recorded as
warning when native CodeLens run selects a summary, whose command identifier
is empty. No server command runs. These editor observations are version-specific;
they are not a guarantee about every current client release.

### VS Code

The compatibility matrix intentionally leaves all VSCode cells as `TODO`.

### All editors

For missing actions, check the client's capabilities and `context.only` filter.
Omitting `only` discovers all applicable implemented kinds. Fix-all is calculated
on selection through `codeAction/resolve` when the client supports lazy edits.
Clients without that support can explicitly request `source.fixAll` or `source`
with an invoked request to calculate it eagerly. Automatic requests never use
that eager fallback. See
[code-action requests](https://github.com/sergluka/venue-reader/wiki/LSP-Reference#code-action-requests).

Use synthetic messages when reporting a problem. Do not share private logs.
Debug and trace logs can also contain protocol payloads; see
[local logging](https://github.com/sergluka/venue-reader/wiki/Security#local-logging).
