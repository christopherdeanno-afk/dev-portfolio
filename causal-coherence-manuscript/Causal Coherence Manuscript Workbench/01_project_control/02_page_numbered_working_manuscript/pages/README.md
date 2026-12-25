# Manuscript Page Chunks

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS FOLDER IS NOT PRODUCTION READY.

Folder path: `01_project_control/02_page_numbered_working_manuscript/pages`
Folder class: `C`

## Role
Container for 25-page manuscript chunk folders.

## Purpose
Container for 25-page chunk folders. Each chunk folder contains numbered page markdown files and its own Russian Doll docs.

## Local Payload
- `chunk_001_pages_001_025/`
- `chunk_002_pages_026_050/`
- `chunk_003_pages_051_075/`
- `chunk_004_pages_076_100/`
- `chunk_005_pages_101_125/`
- `chunk_006_pages_126_150/`
- `chunk_007_pages_151_163/`
- `MANUSCRIPT_PAGE_INDEX.md`

## Managed Children
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_001_pages_001_025`
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_002_pages_026_050`
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_003_pages_051_075`
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_004_pages_076_100`
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_005_pages_101_125`
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_006_pages_126_150`
- `01_project_control/02_page_numbered_working_manuscript/pages/chunk_007_pages_151_163`

## Use Notes
- Treat copied source files as preserved evidence unless a future edit pass explicitly creates an edited derivative.
- Use `START_HERE.md` for current digest, required docs, and scoped tree state.
- Run `python3 tools/russian_doll.py refresh` from the project root after changing this folder.
