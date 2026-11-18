# Editor compatibility

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

Support for the latest server `master`. **Native** means Neovim's built-in LSP;
**plugin** means `venue-reader.nvim`. Both require a configured server.
Named access paths are supported; **partial** identifies a limitation and
**unverified** identifies missing evidence. VSCode has not been assessed.

## Message inspection

| Server functions | Neovim | Helix | VSCode |
| --- | --- | --- | --- |
| Field/enum labels, repeating groups and paths | Native hints and hover. | Hints supported; nested groups unverified. | TODO |
| Field/message reference, dictionary metadata and links | Native hover at cursor. Plugin `:VenueReader tag 35 0` also looks up arbitrary tags without an open message (`fix.describeTag`). | Hover via `Space-k`; custom/lifecycle metadata unverified. No viewer for arbitrary-tag command results. | TODO |
| Message tree, depth/titles and progressive results | Native symbols return the final tree; plugin `:VenueReader symbols` streams into a Snacks picker. Filters may hide truncation markers. | Unsupported: missing hierarchical-symbol capability prevents the server from offering an outline. | TODO |
| Structural selection | Native `vim.lsp.buf.selection_range(1)` expands; `-1` shrinks. | No LSP selection ranges. | TODO |
| Semantic source highlighting | Native tokens; plugin supplies price, quantity, group and peer styles. | No semantic tokens. | TODO |
| Decoded selections and source-row identity | Plugin `:VenueReader yank`, ranges and selection mappings; native `fix.decode` needs a result callback. | No decoded-result viewer or yank. | TODO |

## Message summaries

| Server functions | Neovim | Helix | VSCode |
| --- | --- | --- | --- |
| CodeLens / inlay-hint delivery | Both native; plain summary text. CodeLens titles are display-only. | Inlay hints only; long summaries may be clipped. No CodeLens. | TODO |
| Templates and built-in message details | Server-generated text through either channel, including conditions, nested expressions and fallbacks. | Text delivery works; full template grammar and message-specific details unverified. | TODO |
| Placement, cached text and semantic fragments | Plugin `front`/`above` render colored fragments; `hidden` retains cached text via `current_summary()`. Native hints/CodeLens lack these modes and fragment colors. | No adapter modes, cache API or fragment coloring. | TODO |
| Hint documentation / resolve | Native resolve works; no interactive hint-tooltip UI. Use field hover. | No hint resolve or tooltip UI. Use field hover. | TODO |

## Decoding, dictionaries and repairs

| Server functions | Neovim | Helix | VSCode |
| --- | --- | --- | --- |
| Log formats and per-message FIX identity | Server handles SOH/pipe/caret, prefixes, comments, blank lines, mixed FIX versions, FIXT transport/application and custom identities. | Only pipe-separated FIX 4.4 checked; other formats/identities unverified. | TODO |
| Bundled/custom XML dictionaries, discovery and selection | Server configuration loads dictionaries. Plugin `:VenueReader dictionary [NAME]` chooses/selects; native `fix.listDictionaries` needs a viewer, `fix.useDictionary` selects. | Bundled FIX 4.4 checked. No dictionary chooser; external XML, split bindings and session selection unverified. | TODO |
| Message validation | Native diagnostics for identity, dictionary, envelope, message-type and tag errors. | BodyLength/CheckSum diagnostics checked; other rules unverified. | TODO |
| Individual / whole-document repair and stale edits | Native code actions with plugin setup, or manual versioned-edit capability configuration. Quickfix and `source.fixAll` work; stale protection has a [version-zero limitation](https://github.com/sergluka/venue-reader/wiki/Troubleshooting#neovim). | Both repairs work via `Space-a`; quickfix logs an unnecessary resolve error before applying. Stale protection unverified. | TODO |
| Layered settings, modelines, workspace folders and effective settings | Server merges personal TOML, LSP settings, project TOML and modelines. Native folder changes refresh settings/diagnostics. Plugin `:VenueReader settings` displays `fix.describeOverrides`. | Initial LSP settings/folders checked; later changes and project/modeline precedence unverified. No effective-settings viewer. | TODO |

## Protocol and lifecycle

| Server functions | Neovim | Helix | VSCode |
| --- | --- | --- | --- |
| Document lifecycle, unsaved buffers and position encoding | Native LSP; Unicode and buffer lifecycle covered. | Open/edit/shutdown and UTF-8 negotiation checked; unnamed buffers and Unicode ranges unverified. | TODO |
| Annotation refresh | Native refresh; plugin summaries follow the selected channel. | Refresh after edits works; no inlay-hint refresh capability for configuration-only changes. | TODO |
| Progress and cancellation | Native cancellation; visible progress requires `vim.lsp.status()` in a statusline or a UI such as Noice. Plugin picker cancels on close/selection. | Progress advertised; display and cancellation unverified. | TODO |
| Messages, logs and trace | Native messages/logs; trace may need manual configuration. | Logs observed; message choices and trace changes unverified. | TODO |

## Setup notes

- Native Neovim needs result callbacks to display custom-command output
  (`fix.describeTag`, `fix.decode`, `fix.listDictionaries`, `fix.describeOverrides`).
  The plugin supplies these viewers. Helix sends commands but discards returned data.
- Without the plugin, Neovim's default capabilities omit versioned edits required
  for repairs. Custom semantic styles also need theme mappings.
- In Helix, enable `editor.lsp.display-inlay-hints`; for summaries set
  `codeLens = false` and `inlayHints = true` under
  `language-server.venue-reader.config.fix.messageSummary.channels`.

Completion, formatting, rename, definition/reference navigation and pull diagnostics
are not server features. Reference URLs arrive in hover/hints, not a document-link
provider. See [LSP reference](https://github.com/sergluka/venue-reader/wiki/LSP-Reference),
[summary details](https://github.com/sergluka/venue-reader/wiki/Inspecting-Logs#labels-and-summaries)
and [limitations/workarounds](https://github.com/sergluka/venue-reader/wiki/Troubleshooting#editor-limitations).

## Verification notes

**Neovim:** real-server checks on 0.12.0 and 0.12.5, Linux, with isolated native-only
and normal plugin setups. Covered inspection, summaries, decoding, dictionaries,
repairs and lifecycle. Adding/removing nested workspace roots changed settings and
diagnostics without edits/restart. Neovim misleadingly reports “not currently part
of the workspace” after successful removal. Actual TUI captures confirmed changing
progress and completion in a configured native statusline; personal configuration
also displayed it through Noice. The default native screen has no progress widget.
Picker-specific loading UI and a dedicated work-done cancel control remain unverified.

**Helix:** real-server checks confirmed hover, hints, summaries, diagnostics and both
repairs. No symbol provider or custom-command result viewer was available. Terminal
startup required `:lsp-restart`, so reliable cold startup is not established.
Other limitations were checked against upstream
[client capabilities](https://github.com/helix-editor/helix/blob/a05c151b/helix-lsp/src/client.rs),
[hint rendering](https://github.com/helix-editor/helix/blob/a05c151b/helix-term/src/commands/lsp.rs)
and [command handling](https://github.com/helix-editor/helix/blob/a05c151b/helix-view/src/handlers/lsp.rs).
Support does not imply exhaustive parser, configuration or lifecycle coverage.
