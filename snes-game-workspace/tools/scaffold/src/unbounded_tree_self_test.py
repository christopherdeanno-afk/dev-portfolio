#!/usr/bin/env python3
from __future__ import annotations

import tempfile
from pathlib import Path

from russian_doll_core import render_tree


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="rd_unbounded_tree_") as td:
        root = Path(td) / "root"
        root.mkdir()
        cur = root
        depth = 128
        for i in range(depth):
            cur = cur / f"d{i:03d}"
            cur.mkdir()
        sentinel = cur / "sentinel_at_depth_128.txt"
        sentinel.write_text("present\n", encoding="utf-8")
        for i in range(250):
            (cur / f"wide_{i:03d}.dat").write_text(str(i), encoding="utf-8")

        tree = render_tree(root, ignore_names=[], root_label="ROOT")
        if "sentinel_at_depth_128.txt" not in tree:
            raise SystemExit("FAIL: deep descendant was truncated")
        for i in range(250):
            name = f"wide_{i:03d}.dat"
            if name not in tree:
                raise SystemExit(f"FAIL: wide descendant missing: {name}")
        if tree.count("d127/") != 1:
            raise SystemExit("FAIL: deepest directory missing or duplicated")

    print("UNBOUNDED TREE SELF-TEST: PASS")
    print(f"Verified depth: {depth}")
    print("Verified wide leaf files: 250")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
