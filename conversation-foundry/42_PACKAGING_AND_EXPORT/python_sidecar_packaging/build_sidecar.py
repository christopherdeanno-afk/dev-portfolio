"""Build the Conversation Foundry Python engine as a Tauri sidecar.

This script is intentionally host-targeted. PyInstaller is not a cross compiler and
Tauri expects one sidecar binary per target triple. Run this on each release OS/arch.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = ROOT / "51_PRODUCT_SOURCE" / "src"
ENTRY = Path(__file__).resolve().with_name("sidecar_entry.py")
TAURI_BINARIES = ROOT / "20_DESKTOP_APPLICATION" / "runtime_shell" / "tauri_native_shell" / "src-tauri" / "binaries"
BASE_NAME = "conversation-foundry-sidecar"


def host_target_triple() -> str:
    rustc = shutil.which("rustc")
    if rustc is None:
        raise RuntimeError("rustc is required to determine the Tauri target triple")
    completed = subprocess.run([rustc, "--print", "host-tuple"], check=True, capture_output=True, text=True)
    value = completed.stdout.strip()
    if not value or any(ch.isspace() for ch in value):
        raise RuntimeError("rustc returned an invalid host target triple")
    return value


def build() -> Path:
    try:
        import PyInstaller.__main__  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError("install the 'desktop-sidecar-build' optional dependency first") from exc

    triple = host_target_triple()
    extension = ".exe" if sys.platform.startswith("win") else ""
    final = TAURI_BINARIES / f"{BASE_NAME}-{triple}{extension}"
    TAURI_BINARIES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="conversation-foundry-sidecar-") as temporary:
        temporary_path = Path(temporary)
        dist = temporary_path / "dist"
        work = temporary_path / "work"
        spec = temporary_path / "spec"
        PyInstaller.__main__.run(
            [
                "--noconfirm",
                "--clean",
                "--onefile",
                "--name",
                BASE_NAME,
                "--paths",
                str(SOURCE_ROOT),
                "--distpath",
                str(dist),
                "--workpath",
                str(work),
                "--specpath",
                str(spec),
                str(ENTRY),
            ]
        )
        built = dist / f"{BASE_NAME}{extension}"
        if not built.is_file():
            raise RuntimeError(f"PyInstaller did not create expected output: {built}")
        shutil.copy2(built, final)
    return final


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--print-target", action="store_true")
    args = parser.parse_args()
    if args.print_target:
        print(host_target_triple())
        return 0
    print(build())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
