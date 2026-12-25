from __future__ import annotations

import json
import re
import subprocess
import sys
import warnings
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_project_truth_audit_passes() -> None:
    completed = subprocess.run(
        [sys.executable, "scripts/audit_project_truth.py"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert "RESULT: PASS" in completed.stdout


def test_release_packaging_has_one_exact_manifest(tmp_path: Path) -> None:
    archive = tmp_path / "release.zip"
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/package_release.py",
            "--skip-tests",
            "--output",
            str(archive),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr

    with zipfile.ZipFile(archive) as handle:
        names = [item.filename for item in handle.infolist()]
        assert len(names) == len(set(names))
        manifest_names = [name for name in names if name.endswith("/RELEASE_MANIFEST.json")]
        assert len(manifest_names) == 1
        manifest = json.loads(handle.read(manifest_names[0]))
        archive_root = manifest_names[0].rsplit("/", 1)[0]
        relative_names = sorted(
            name.removeprefix(f"{archive_root}/")
            for name in names
            if not name.endswith("/")
        )
        assert manifest["files"] == relative_names
        assert manifest["file_count"] == len(relative_names)


def test_release_verifier_rejects_duplicate_members(tmp_path: Path) -> None:
    archive = tmp_path / "duplicate.zip"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(archive, "w") as handle:
            handle.writestr("root/file.txt", "first")
            handle.writestr("root/file.txt", "second")
            handle.writestr(
                "root/RELEASE_MANIFEST.json",
                json.dumps(
                    {
                        "version": "test",
                        "file_count": 2,
                        "files": ["file.txt", "RELEASE_MANIFEST.json"],
                    }
                ),
            )

    completed = subprocess.run(
        [sys.executable, "scripts/verify_release_archive.py", str(archive)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode != 0
    assert "duplicate ZIP member names" in completed.stderr


def test_release_workflow_discovers_archive_dynamically() -> None:
    workflow = (PROJECT_ROOT / ".github" / "workflows" / "test.yml").read_text(
        encoding="utf-8"
    )
    assert "find dist" in workflow
    assert "python-application-starter-kit-*.zip" in workflow
    assert 'checksum="${archive}.sha256"' in workflow
    assert not re.search(
        r"python-application-starter-kit-\d+\.\d+\.\d+\.zip",
        workflow,
    )

