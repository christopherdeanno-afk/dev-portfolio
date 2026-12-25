# Native File Workflows

Native open/save/folder selection, drag/drop, reveal-in-file-manager and open-with-default-app belong to the Tauri/platform layer. They must converge on the same existing Conversation Foundry intake/export/recovery engines rather than creating GUI-specific file handling.

No Linux file manager is hardcoded: the intended shell uses system-native/Tauri integration, so Thunar, Nautilus, Dolphin or another configured manager can remain an OS concern.
