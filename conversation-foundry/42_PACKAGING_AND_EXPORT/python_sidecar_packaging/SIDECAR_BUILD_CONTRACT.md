# Python Sidecar Build Contract

Pass 08 defines the production packaging direction without claiming a packaged binary exists yet.

- Python engine entrypoint: `conversation_foundry.sidecar_server --stdio`.
- Frozen-binary builder: PyInstaller 6.x, currently constrained by the product optional dependency to `>=6.22,<7`.
- Build is host-targeted; Windows, Linux, macOS and architectures require their own build jobs.
- Tauri external-binary basename: `conversation-foundry-sidecar`.
- Built files must use Tauri's target-triple suffix convention.
- The Tauri package must supervise sidecar startup/shutdown. The user must not separately install Python.
- No localhost HTTP service is part of this contract.
- A customer package cannot be called verified until the sidecar is frozen, bundled, launched, exercised, terminated, and audited on that target platform.
