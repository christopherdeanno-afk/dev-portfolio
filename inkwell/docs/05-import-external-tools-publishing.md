# 05 — Import, External Tool Adapters and Publishing

## 1. External tool adapters

### Interface
```ts
interface ToolAdapter {
  id: 'pandoc' | 'calibre' | 'libreoffice' | 'epubcheck' | 'xelatex' | 'pdftotext' | 'imagemagick' | 'unzip' | 'java'
  binaries: string[]                       // candidate executable names
  detect(): Promise<Detected | null>       // { path, version, capabilities[] } — parses `--version`, checks min version
  run(op: string, args: ValidatedArgs, opts: { cwd, timeoutMs, signal }): Promise<RunResult>
}
```
* Discovery at startup and on demand (Settings → *Rescan*): `PATH` lookup,
  plus configurable extra paths (`tools.extraPaths`, e.g. `/opt/calibre`).
  Results cached in memory with version and capability flags.
* Invocation: `child_process.execFile` (never `exec`, never a shell), fixed
  argument arrays built by the adapter from validated, typed options; all
  file arguments are absolute paths produced by `ProjectFS` or a temp dir;
  user-controlled strings only ever appear as *values* (`--metadata title=…`
  passed as a single argv element) and are length-limited. Working directory is
  a per-job temp dir. `timeout` kills the process group; stdout/stderr captured
  (bounded to 2 MB) and stored with the job for the status UI.
* Capabilities map (initial):

| Adapter | Capabilities |
|---|---|
| pandoc ≥ 3.1 | md→docx, md→odt, md→html, md→epub3, md→pdf (with engine), docx/odt/html/epub→md (import) |
| xelatex / lualatex | pdf engine for pandoc |
| libreoffice ≥ 7 | docx/odt→pdf, doc/rtf→docx (import), high-fidelity DOCX→PDF |
| calibre `ebook-convert` ≥ 5 | epub→mobi/azw3/kfx-less, epub polish, `ebook-meta` |
| epubcheck | EPUB validation (`java -jar` or wrapper) |
| pdftotext (poppler) | PDF text extraction for research/import |
| imagemagick / `convert` | cover resize, image thumbnails |

Missing tools disable only the capabilities that need them; the Publishing UI
shows which formats are available and why others are not, with install hints
(`sudo apt install epubcheck`).

### Status UI
Settings → *System Tools*: table of adapters, detected path, version, status
(ok / too old / missing / error), capabilities, last check time, *Rescan*.

## 2. Publishing / export

### Compile step (pure, tool-independent)
```
compile(preset) → CompiledBook {
  metadata (title, author, lang, date, rights, cover),
  frontMatter md, chapters [{ title, number, body md with scene breaks normalized }], backMatter md
}
```
Sources: current (or chosen) manuscript version's chapters in `manuscript.yaml`
order (or preset subset), front matter stripped, `***` normalized, optional
`publishing/front-matter.md` / `back-matter.md`. Output is written to a temp
dir as a single Markdown file with pandoc metadata block + `\newpage`-style
chapter divisions handled by `--top-level-division=chapter` and a small Lua
filter for scene-break glyphs.

### Format pipelines
| Format | Pipeline |
|---|---|
| Markdown / TXT / HTML | compile → pandoc (or internal for md/txt) |
| DOCX | compile → pandoc `--reference-doc` (shipped default: standard manuscript format — 12 pt serif, double spaced, 1" margins, header with author/title/page) |
| ODT | pandoc `--reference-doc` odt |
| PDF (reading copy / paperback draft) | compile → pandoc → xelatex with a shipped LaTeX template (page size, margins, headers, page numbers, chapter openers, scene glyphs, fonts) — fallback: DOCX → LibreOffice PDF |
| EPUB3 | compile → pandoc epub3 with metadata, cover, TOC, shipped CSS → optional epubcheck → report |
| MOBI/AZW3 | EPUB → `ebook-convert` |

Presets (doc 01 §6) persist all options; *Export* runs as a job with progress
and log; outputs land in `exports/<preset-slug>/<timestamp>-<title>.<ext>`
and are listed in the Publishing view with *Open folder*, *Validate*, *Re-run*.
Exports are never read back as manuscript content.

## 3. Import pipeline

```
DISCOVERY   walk source (files, dirs, .zip/.tar via safe extraction to temp; nested archives depth ≤ 2)
            → per file: path, size, mtime, sha256, mime/ext, is-text, word count (text), page count (pdf)
            → dedupe: identical hashes grouped (e.g. Neptune.zip == folder) → one canonical + duplicates flagged
PARSING     md/txt: read; docx/odt/html/epub: pandoc → md (media extracted to attachments/); pdf: pdftotext (if available) → text for classification, file kept as attachment; images: kept
STRUCTURE   per document: heading tree, "Chapter N" / "Prologue" patterns, word count, prose ratio,
            dialogue ratio, list/table density, front-matter presence, filename tokens (chapter, char, bible,
            timeline, outline, notes, research, spec), sibling context (dir name, dir contents)
CLASSIFY    heuristics first (high-confidence rules) → Luna structured classification for the rest:
              { role: chapter|scene|outline|character-sheet|characters-collection|location|technology|world|
                      faction|timeline|decision-log|open-questions|notes|research|ai-instructions|
                      conversation-export|attachment|ignore, book?: string, order?: number, confidence, reason }
            multi-entity files (e.g. characters.md with ## per person) → proposed split by heading
            collections of "Chapter_NN" → one book, one manuscript version "imported"
MAP         proposed destination path + type + front matter for every item; conflicts (same slug) resolved by suffix
REVIEW      Import wizard: tree of source → destination, confidence badges; per item change role/destination/
            rename/split/merge/exclude/keep-as-attachment; "Simple import" button when all items are ≥ 0.8 confidence
NORMALIZE   generate front matter (ids, type, title, aliases if detected, status: provisional for bible entries,
            imported: { source, hash, importId }), normalize scene breaks, convert headings to title where appropriate
WRITE       new project directory (never the source) or, for "Import Files Into Current Project", into the open project;
            one git commit; imports/<ts>-manifest.yaml written first (state: running) then finalized (state: complete)
INDEX       full reconcile + index build with progress
```

Safety and provenance:
* Source is opened read-only; nothing is ever written into it.
* Manifest records for every item: source path, hash, format, detected role,
  confidence, destination, transforms, exclusions, duplicate-of, warnings,
  errors. Re-running the same import (same source) is idempotent by hash:
  already-imported items are skipped or updated per user choice.
* Interruption: manifest `state: running` + per-item `state` allows resume;
  partial output is in a single not-yet-committed working tree, so *Abort*
  removes it cleanly (or, for import-into-existing, `git checkout` reverts).
* Bible entries from import default to `status: provisional` (notes tier) so
  imported speculation does not become canon silently; the Bible view offers
  *Mark as canon*.
* AI conversation exports (ChatGPT JSON, Markdown transcripts with role
  markers) are recognized and converted to the transcript format when the
  structure is confident; otherwise kept as research.

The user's Neptune folder is the first real fixture and defines the acceptance
test for import: world docs → `bible/*` (provisional), USEA-* → `bible/technology`,
`THE_AMBER_LEDGER/chapters/*` → book *The Amber Ledger* / manuscript
*imported*, `prologue_The_Blowout_Debt.md` and `THE_BLOWOUT_DEBT.md` → either a
second book or front chapter (reviewer's call, proposed as a second book),
`characters.md` → split into `bible/characters/*`, `timeline.md` /
`TIMELINE.md` → `timeline/events/*` where line items are parseable else
`notes`, `guardrails.md` → `ai-instructions.md`, `continuity_log.md` /
`OPEN_QUESTIONS.md` → `decisions/*`, `continuity_checker.py` and the jpeg →
`attachments/`, `Neptune.zip` → excluded as duplicate.
