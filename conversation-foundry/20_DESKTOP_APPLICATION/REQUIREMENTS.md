# Requirements — Desktop Application

## Functional boundary

- React is presentation, not domain authority.
- Tauri owns native OS integration and Python-sidecar process supervision.
- Python owns Conversation Foundry domain/storage/search/Vault behavior.
- Native open/save/folder dialogs and drag/drop must converge on existing core intake/export/recovery operations.
- No hardcoded Thunar/Finder/Explorer executable dependency; platform shell behavior must be abstracted.

## Security/operational boundary

- Frontend must not receive unrestricted filesystem/shell execution authority.
- Sidecar protocol is versioned/allowlisted and must fail closed on malformed/unknown requests.
- No localhost listener is required for the verified current Python sidecar path.
- Source/config presence is not packaged desktop support.

## Pass 10 host-separation requirement

The canonical GUI must depend on a narrow host API rather than Tauri-specific APIs. Production-native actions belong to the Tauri adapter; constrained development simulations belong to the development adapter. Both must feed the same engine contracts and neither may bypass the allowlisted Python desktop dispatcher for engine operations.
