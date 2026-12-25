# Support Matrix

Status values below are deliberately capability-specific. **Preserved** does not imply extracted, searchable by content, previewable, or customer-supported.

| Type / capability | Preserve managed copy | Detect/classify | Extract text | Asset text search | Notes |
|---|---:|---:|---:|---:|---|
| TXT / LOG / RST | Verified | Verified | Verified | Verified | bounded source size |
| Markdown | Verified | Verified | Verified | Verified | raw markup text indexed |
| JSON / JSONL / CSV / TSV / YAML | Verified preservation | Verified | JSON/JSONL/CSV/TSV verified; YAML treated as text data | Verified for tested extracted types | no semantic schema interpretation claim |
| HTML | Verified | Verified | Verified | Verified | builtin HTML text projection |
| XML | Verified | Verified | Verified | Verified | malformed XML preserved with failed extraction |
| Source code / common config text | Verified | Verified by extension/name | Verified | Verified | syntax understanding not claimed |
| EPUB | Verified | Signature/extension verified | Verified | Verified | bounded entry/member/expanded-size extraction |
| PDF | Verified | Signature/extension verified | Verified in development with `pypdf>=5.9,<6` | Verified in development | packaged dependency/runtime unverified |
| DOCX / ODT / RTF | Verified | Detected | Not implemented | Filename only | future extractor |
| XLS / XLSX / ODS | Verified | Detected | Not implemented | Filename only | future extractor |
| PNG / JPEG / GIF / other images | Verified for tested PNG; architecture supports category | Signature/extension detection | Not implemented | Filename only | no OCR/image understanding claim |
| WAV / MP3 / FLAC / other audio | Verified for tested WAV | Signature/extension detection | Not implemented | Filename only | no transcription/playback claim |
| MP4 / MOV / other video | Verified for tested MP4 | Signature/extension detection | Not implemented | Filename only | no transcription/frame extraction claim |
| ZIP/TAR/7z/etc. standalone archive | Preserve/classify path exists | Detected | Not generally extracted | Filename only | EPUB is the bounded archive exception |
| Unknown binary | Verified | Fallback classification | Not extractable | Filename only | bytes are retained; no fake interpretation |

Storage providers:

| Provider/policy | Status |
|---|---|
| Local managed copy | Implemented/verified |
| Local external reference | Implemented/verified |
| Google Drive | Hook only — not implemented |
| OneDrive | Hook only — not implemented |
| Dropbox | Hook only — not implemented |
| iCloud Drive | Hook only — not implemented |
| Box | Hook only — not implemented |
| WebDAV | Hook only — not implemented |
| S3-compatible | Hook only — not implemented |
| Backblaze B2 | Hook only — not implemented |
| Network share/NAS specialized provider | Planned hook |
| Removable-drive tracking | Planned hook |

Canonical ownership archive v1 does **not** currently include universal asset bytes/Vault files. Current recovery backup does include the Vault tree.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.
