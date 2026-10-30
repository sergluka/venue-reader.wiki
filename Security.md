# Security

[Home](https://github.com/sergluka/venue-reader/wiki/Home)

## Report a vulnerability

Follow the repository's [security policy](https://github.com/sergluka/venue-reader/blob/master/SECURITY.md) for
supported versions and private reporting. GitHub's private reporting form is
unavailable during private release preparation; the policy describes how to
request a private channel without publishing vulnerability details.
Use synthetic data in reports, including private reports. Do not send real FIX
logs, private dictionaries, credentials or unrestricted debug/trace output.

## Offline analysis and reference links

The server works entirely offline. Parsing, dictionary lookup, group
reconstruction, annotations, and diagnostics run in the local process.
Venue Reader does not upload FIX logs to external services for decoding and makes
no outbound network requests.

Hover content and resolved hints can contain a link to the OnixS FIX
reference. The server constructs the link locally; it does not query OnixS.
Opening the link through the editor or browser contacts that website.
The default URL contains only the FIX version and tag number, not message
values or the log contents.

To remove external reference links while keeping hover information, configure:

```toml
# ~/.config/venue-reader/config.toml
[documentLink]
url = ""
```

Alternatively, set `documentLink.url` to your own HTTP(S) reference template.
Supported substitutions are `{tag}`, `{version}` (OnixS-style version
segment: `4.4`, `5.0`, `5.0.SP1`, `5.0.SP2`, `fixt1.1`), and `{fixVersion}`
(the full owning source's FIX version). Other URL schemes are rejected. Project files and modelines cannot
change this global setting.

A template that uses `{version}` points into one version's pages, so a tag is
linked only when the bundled dictionary for that version defines it and FIX
Latest does not dispute it. Any other template links every tag, including a
custom dictionary's own when its version is resolved. Transport fields use
the transport source's version; application fields use the application
source's version. Templates containing either version placeholder are
suppressed when that version is unresolved. A version-independent `{tag}`
template can still link a raw field. A custom reference that supports exact
source names can use `{fixVersion}` for its custom fields.

For fully offline operation, keep configuration and dictionary files on local
storage and disable external reference links. Editor extensions and
network-mounted filesystems have their own network behavior.

## Dictionary file access

To ignore configuration supplied by a project or log, set
`overrides.projectConfig = false` and/or `overrides.modeline = false` in
personal TOML or global LSP settings. These independently disable project TOML
discovery and modeline overrides. They do not disable personal/global settings
or replace the separate permission for external XML dictionaries below.

`allowDictionaryPath` defaults to **false**. It gates every external XML
dictionary load: personal/global definitions, project declarations, and direct
project/modeline path selectors. Bundled dictionaries need no permission.

Set it to `true` only in personal TOML or global LSP settings when you trust
the project configuration and document modelines. Project files and modelines
cannot enable it themselves. The permission is global: it is not a directory
allowlist or an administrator-enforced sandbox.

Disabling it removes external dictionary bindings and selections without
reading their XML files. Registered definitions can become effective again
after a configuration refresh that re-enables access. The setting does not
prevent reading TOML configuration files.

Paths are canonicalized, dictionary input must be a regular file, and DTDs
are rejected. XML reads are bounded by `limits.dictionaryBytes` per file.
Configuration TOML has a fixed 1 MiB limit. FIFOs and devices are refused.

## Local logging

Logs go to stderr unless `--log-file` is supplied. New log files are created
with mode `0600` on Unix. **Debug and trace logs may contain JSON-RPC payloads.**
Treat these logs as potentially sensitive, including any document text in them.
The client can enable trace logging through `$/setTrace`.
