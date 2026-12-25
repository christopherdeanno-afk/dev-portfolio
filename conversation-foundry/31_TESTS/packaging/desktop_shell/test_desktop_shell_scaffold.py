from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SHELL = ROOT / "20_DESKTOP_APPLICATION" / "runtime_shell" / "tauri_native_shell"
FRONTEND = ROOT / "20_DESKTOP_APPLICATION" / "runtime_shell" / "react_frontend"


class DesktopShellScaffoldTests(unittest.TestCase):
    def test_tauri_config_declares_python_sidecar_and_drag_drop(self) -> None:
        config = json.loads((SHELL / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
        self.assertEqual(config["bundle"]["externalBin"], ["binaries/conversation-foundry-sidecar"])
        self.assertTrue(config["app"]["windows"][0]["dragDropEnabled"])
        self.assertEqual(config["app"]["security"]["capabilities"], ["main-capability"])

    def test_frontend_capability_does_not_grant_direct_sidecar_or_unrestricted_fs(self) -> None:
        capability = json.loads((SHELL / "src-tauri" / "capabilities" / "main.json").read_text(encoding="utf-8"))
        serialized = json.dumps(capability, sort_keys=True)
        self.assertNotIn("shell:allow-spawn", serialized)
        self.assertNotIn("shell:allow-execute", serialized)
        self.assertNotIn("fs:allow", serialized)

    def test_shell_source_implements_but_does_not_overclaim_engine_bridge(self) -> None:
        source = (SHELL / "src-tauri" / "src" / "lib.rs").read_text(encoding="utf-8")
        self.assertIn("async fn call_engine", source)
        self.assertIn("sidecar(SIDECAR_NAME)", source)
        self.assertIn("CommandEvent::Stdout", source)
        self.assertIn(".write(&request)", source)
        self.assertIn(".manage(SidecarState::default())", source)
        self.assertIn("desktop_shell_status, call_engine", source)
        self.assertIn('"native_build_verified_in_pass_10": false', source)
        self.assertNotIn("localhost", source.lower())

    def test_canonical_frontend_declares_host_agnostic_contract(self) -> None:
        contract = (FRONTEND / "src" / "desktopApi.ts").read_text(encoding="utf-8")
        app = (FRONTEND / "src" / "foundryApp.ts").read_text(encoding="utf-8")
        self.assertIn("interface FoundryDesktopAPI", contract)
        self.assertIn('"tauri" | "development"', contract)
        self.assertIn("createFoundryApp", app)
        self.assertNotIn("@tauri-apps", app)

    def test_frontend_has_native_dialog_drag_drop_and_opener_hooks(self) -> None:
        bridge = (SHELL / "src" / "desktopBridge.ts").read_text(encoding="utf-8")
        self.assertIn("@tauri-apps/plugin-dialog", bridge)
        self.assertIn("onDragDropEvent", bridge)
        self.assertIn("revealItemInDir", bridge)
        self.assertIn("openPath", bridge)


if __name__ == "__main__":
    unittest.main(verbosity=2)
