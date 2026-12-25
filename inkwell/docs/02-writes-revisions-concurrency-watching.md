# 02 — Safe Writes, Revision History, Concurrency, Watching and Reconciliation

The user's novel is irreplaceable. This document defines how bytes reach disk,
how history is kept, how stale writers are stopped, and how out-of-band changes
are absorbed.

## 1. Path jail

All filesystem access goes through `ProjectFS`, constructed with the project
root. Every path argument (from the UI, from AI tools, from import) is:

1. normalized (`path.posix.normalize`), rejected if it contains `..` segments
   after normalization or is absolute;
2. joined to the root and `realpath`-resolved (parent directory when the file
   does not exist yet);
3. rejected unless the resolved path starts with `realpath(root) + "/"`;
4. rejected if any component is a symlink pointing outside the root;
5. rejected if it targets `.git/` or `.inkwell/` unless the caller is the
   History/Trash service itself.

Filenames are additionally validated on create/rename: no control characters,
no leading `-`, length ≤ 200 bytes, not a reserved name.

## 2. Atomic writes

```
writeAtomic(relPath, bytes, { baseRevision? }):
  target = jail(relPath)
  if baseRevision !== undefined:
      current = hashFile(target) | null           # null = file does not exist
      if current !== baseRevision → throw RevisionConflict{current, currentContent}
  tmp = `${target}.${pid}.${nanoid}.tmp` (same directory ⇒ same filesystem)
  open tmp O_WRONLY|O_CREAT|O_EXCL 0644 → write → fsync → close
  rename(tmp, target)                               # atomic on POSIX
  fsync(dirname(target))                            # durable rename
  return { revision: sha256(bytes), bytes: bytes.length }
```

* A crash between steps leaves at most a `*.tmp` file; the reconciler deletes
  orphaned `*.tmp` older than 1 minute at startup and never indexes them.
* Moves/renames use `rename(2)`; cross-device moves (outside root are
  forbidden anyway) are not needed.
* Deletes never unlink directly: files move to `.inkwell/trash/<ts>-<origpath>`
  with a sidecar `.meta.yaml` (original path, deleted-at, actor). Trash is
  git-ignored but recoverable from the UI; it is purged by retention policy
  (default 30 days) or explicit *Empty Trash*. The file's last content is also in
  git history regardless.
* Directory operations (create, rename, move, delete) follow the same jail and
  trash rules.

## 3. Revision identifier

`revision = sha256(file bytes)` encoded as hex, computed on every read and
after every write; cached in the derived DB alongside `size + mtimeNs` so the
reconciler can skip hashing unchanged files.

Why not git blob SHA: external edits are uncommitted until the reconciler
notices them; the concurrency check must reflect disk truth at the instant of
the write, so it hashes the target immediately before renaming. Hashing a
100 KB chapter costs well under a millisecond.

## 4. Optimistic concurrency

Every writer carries the revision it started from:

* **Editor**: the revision received when the document was loaded or last
  saved. `PUT /documents/:id { content, baseRevision }`.
* **AI proposal**: `baseRevision` captured at `propose_edit` time.
* **Direct AI write / tool**: the revision returned by the preceding
  `read_document`; tools without a prior read are refused for existing files.
* **Import / rename / reorder**: revision of every file they touch.

On mismatch the server returns `409 RevisionConflict` with the current
revision and content. Resolution:

```
client-side 3-way merge (diff3 on lines, then on words within conflicting hunks):
  base = content at baseRevision (from git or the client's own snapshot)
  ours = new content
  theirs = current disk content
  clean → auto-merge, re-submit with baseRevision = current
  conflict → Conflict view: side-by-side (@codemirror/merge), per-hunk pick, or
             "keep mine / keep disk / regenerate (AI)".
```

Because the editor autosaves every ~1.5 s, human-vs-human conflicts (editor vs
vim) are rare but handled identically; AI-vs-human is the common case and is
designed around: proposals are always presented as a diff against the *current*
revision, and acceptance re-checks.

## 5. Git-backed revision history

* On project creation: `git init -q`, `.gitignore`, initial commit. On opening
  an existing directory with a foreign `.git`, Inkwell asks:
  *use this repo* (commits land in the user's repo, author "Inkwell") or
  *keep separate* (`history.location: xdg` → `git --git-dir ~/.local/share/inkwell/projects/<id>/history.git --work-tree <root>`).
* Commit policy:
  * per-document debounce: commit ≤ 1 per 10 s per file for human saves
    (autosave bursts collapse); explicit Ctrl+S commits immediately;
  * **always** commit before and after an accepted/direct AI write, so every
    AI change is one isolated commit;
  * external changes are committed when detected, as `external`;
  * bulk operations (import, version duplicate, reorder) are one commit.
* Commit message format:
  ```
  save: books/the-amber-ledger/manuscripts/v2/07-carriers.md

  Inkwell-Actor: human | ai | external | system
  Inkwell-Conversation: conv_01J…      (ai only)
  Inkwell-Message: msg_01J…            (ai only)
  Inkwell-Proposal: prop_01J…          (ai only)
  Inkwell-Op: save | create | rename | move | delete | restore | reorder | import | duplicate-version | assign-ids
  ```
* Renames use `git mv` semantics via `add -A` so history follows the file.
* The History service exposes: list revisions for a path (follow renames),
  read a blob at a revision, diff two revisions, restore a revision (as a new
  save with `Inkwell-Op: restore`), and project-wide log with filters.
* Repo hygiene: `git gc --auto` is allowed; a nightly job runs `git gc` when
  idle. Binary attachments are committed too (novel-scale repos stay small);
  files > 50 MB are excluded via a generated `.gitignore` entry and a warning.
* Git is never allowed to block writing: if a commit fails (lock held, corrupt
  index), the save has already succeeded on disk; the failure is logged,
  surfaced in the status bar, and retried by the reconciler.

## 6. Named manuscript versions vs revisions vs backups

| Concept | What | Where | Created by |
|---|---|---|---|
| Named manuscript version | A full, human-readable copy of a book's chapters | `books/<b>/manuscripts/<v>/` | Author, deliberately (Duplicate) |
| Revision | Every saved state of every file | `.git` | Automatic |
| Trash | Soft-deleted files | `.inkwell/trash/` | Delete action |
| Backup | Periodic `git bundle --all` + tar of untracked essentials | `~/.local/share/inkwell/backups/<id>/` | Scheduler (default every 6 h while open, keep 14 daily + 8 weekly) |

*Duplicate version*: copies all chapter files and `manuscript.yaml`, assigns
**new** chapter IDs (so the two versions are independent documents) while
recording `derivedFrom: ch_…` in each chapter's front matter and `basedOn` in
the manifest; one commit. *Set current* edits `book.yaml`. *Compare* diffs
chapters paired by `derivedFrom` lineage, then by number, then by title.

## 7. File watching

* `chokidar` v5 watches the project root with `ignored` for `.git`, `exports`,
  `.inkwell/trash`, `*.tmp`, `awaitWriteFinish: { stabilityThreshold: 200 }`.
* Events are coalesced per path over a 300 ms window and handed to the
  reconciler as *hints* — the reconciler always re-stats/hashes; it never
  trusts the event type.
* Writes performed by Inkwell itself are registered in an *expected changes*
  set (path + revision) so the resulting watcher event is recognized and not
  treated as external.
* If chokidar reports `EMFILE`/`ENOSPC` (inotify limit), the watcher degrades
  to polling-free reconciliation-only mode and the UI shows a one-line notice
  with the `fs.inotify.max_user_watches` fix.

## 8. Reconciliation

```
reconcile(scope = whole project | [paths]):
  for each file under scope (excluding ignored):
     stat → if (size, mtimeNs) == fs_state row → unchanged
            else hash → compare to fs_state.revision
  detect:
     new path, hash matches a deleted path        → MOVE  (same content)
     new path, front-matter id matches deleted    → MOVE  (edited during move)
     new path, otherwise                          → CREATE
     missing path                                 → DELETE
     changed hash                                 → MODIFY
  apply:
     update fs_state; commit as external (if not an expected change)
     Model layer: repair manuscript.yaml ordering; assign missing ids
     Index: mark documents dirty → rechunk/FTS synchronously (fast),
            enqueue embeddings/entities/summaries (background)
     SSE: fs.changed events → UI (editor reload/conflict, tree refresh)
```

Schedule:

* full reconcile on project open (covers changes while closed);
* incremental reconcile on watcher hints;
* periodic full reconcile every 30 s while open (configurable
  `reconcile.intervalSeconds`), skipped if a reconcile is already running and
  yielding to interactive saves (runs at low priority, in slices of 200 files);
* full reconcile after the process regains focus from suspend (detected by a
  wall-clock jump > 2× interval).

Deterministic: the same on-disk state always produces the same
`fs_state`/documents tables. This is tested by deleting the DB and rebuilding.

## 9. Editor interaction with external changes

* Editor holds `{ id, revision, content, dirty }`.
* `fs.changed` for the open document:
  * not dirty → reload silently (cursor/scroll preserved by diffing).
  * dirty → banner "Changed on disk" with *Merge* (3-way, as in §4),
    *Keep mine* (save with `baseRevision = current`, overwriting — user is
    explicit), *Reload* (discard local).
* `fs.deleted` for the open document → banner with *Restore from trash/history*
  or *Save as new file*.

## 10. Crash / interruption recovery

* Editor keeps an IndexedDB draft of unsaved content per document (`id,
  baseRevision, content, ts`) updated on every keystroke burst. On load, if a
  draft newer than the disk revision exists, offer *Restore draft* (diff shown).
* Server: on startup, remove orphaned `*.tmp`, run full reconcile, replay
  pending git commits, resume persistent jobs (doc 03 §8).
* Backups and git history provide the last lines of defense.
