# ChatGPT Open-Chat Export Tool (Best-of-10)

Last updated: 2026-05-04

## Purpose

Export the full currently open ChatGPT conversation from the browser by repeatedly loading older messages and keeping the largest capture.

## Script locations

- `/home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/tools/chatgpt_open_chat_export_bestof10.js`
- `/home/deanno/bin/chatgpt_open_chat_export_bestof10.js`
- `/home/deanno/chatgpt_open_chat_export_bestof10.js`

## How to run

1. Open the target conversation in browser.
2. Open Firefox Web Console (`Ctrl+Shift+K`).
3. Paste script content from one of the files above.
4. Press `Ctrl+Enter` to execute.

## Output

- Copies transcript to clipboard.
- Attempts to download text file:
  - `open_chat_export_best_of_10_<timestamp>.txt`

## Notes

- It captures what the page can load in DOM.
- The 10-pass loop aggressively scrolls upward to load more messages.
