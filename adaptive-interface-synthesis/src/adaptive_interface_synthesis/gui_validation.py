"""PASS 12 GUI contract and live Tk validation helpers.

These helpers do not synthesize target-specific behavior. They validate that a
schema-driven generated GUI presents exactly the canonical operations and
arguments carried by the capability model, and they support retained virtual-
display evidence without claiming human usability or formal accessibility.
"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable, Iterable


class GUIValidationError(RuntimeError):
    """Raised when a generated GUI or GUI contract is incoherent."""


def operation_tree_leaves(nodes: Iterable[dict[str, Any]]) -> list[str]:
    leaves: list[str] = []
    for node in nodes:
        operation_id = node.get("operation_id")
        if isinstance(operation_id, str) and operation_id:
            leaves.append(operation_id)
        leaves.extend(operation_tree_leaves(node.get("children", [])))
    return leaves


def validate_gui_contract(model: dict[str, Any]) -> dict[str, Any]:
    """Validate operation, argument, section, and navigation coherence."""
    failures: list[str] = []
    operations = model.get("operations", [])
    gui = model.get("gui", {})
    gui_operations = gui.get("operations", [])
    operation_ids = [item.get("operation_id") for item in operations]
    gui_ids = [item.get("operation_id") for item in gui_operations]
    if not operation_ids or any(not isinstance(item, str) or not item for item in operation_ids):
        failures.append("capability model has missing or invalid operation IDs")
    if len(operation_ids) != len(set(operation_ids)):
        failures.append("capability model operation IDs are not unique")
    if gui_ids != operation_ids:
        failures.append("GUI operation order does not exactly match capability model")

    gui_by_id = {item.get("operation_id"): item for item in gui_operations}
    for operation in operations:
        operation_id = operation.get("operation_id")
        argument_names = [item.get("name") for item in operation.get("arguments", [])]
        if len(argument_names) != len(set(argument_names)):
            failures.append(f"{operation_id}: argument names are not unique")
        gui_operation = gui_by_id.get(operation_id)
        if not isinstance(gui_operation, dict):
            continue
        section_names: list[str] = []
        for section in gui_operation.get("sections", []):
            names = section.get("argument_names", [])
            if not isinstance(names, list):
                failures.append(f"{operation_id}: section argument_names is not a list")
                continue
            section_names.extend(names)
        if section_names != argument_names:
            failures.append(f"{operation_id}: GUI sections do not cover arguments exactly once in canonical order")
        controls = gui_operation.get("controls", [])
        if controls:
            control_names = [item.get("argument_name") or item.get("name") for item in controls]
            if control_names != argument_names:
                failures.append(f"{operation_id}: GUI controls do not match arguments exactly")

    navigation_mode = gui.get("navigation_mode")
    tree_leaves = operation_tree_leaves(gui.get("operation_tree", []))
    if navigation_mode == "hierarchical_operation_tree":
        if sorted(tree_leaves) != sorted(operation_ids):
            failures.append("hierarchical operation tree leaves do not match operations")
    elif tree_leaves and sorted(tree_leaves) != sorted(operation_ids):
        failures.append("operation tree contains unknown or missing operations")

    result = {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
        "operation_count": len(operation_ids),
        "argument_count": sum(len(item.get("arguments", [])) for item in operations),
        "navigation_mode": navigation_mode,
        "operation_tree_leaf_count": len(tree_leaves),
    }
    if failures:
        raise GUIValidationError("; ".join(failures))
    return result


def wait_until(
    predicate: Callable[[], bool],
    pump: Callable[[], None],
    *,
    timeout_seconds: float = 20.0,
    interval_seconds: float = 0.02,
) -> None:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        pump()
        if predicate():
            return
        time.sleep(interval_seconds)
    raise GUIValidationError(f"condition did not become true within {timeout_seconds:.1f}s")


def focus_chain(root: Any, start: Any, *, limit: int = 64) -> list[str]:
    """Return a bounded Tk focus traversal chain for retained keyboard evidence."""
    chain: list[str] = []
    current = start
    seen: set[str] = set()
    for _ in range(limit):
        if current is None:
            break
        name = str(current)
        if name in seen:
            break
        seen.add(name)
        chain.append(name)
        next_name = current.tk.call("tk_focusNext", current._w)
        if not next_name:
            break
        current = root.nametowidget(next_name)
    return chain


def capture_window(root: Any, destination: Path) -> dict[str, int]:
    """Capture one Tk toplevel under a real or virtual display."""
    from PIL import ImageGrab

    root.update_idletasks()
    x, y = root.winfo_rootx(), root.winfo_rooty()
    width, height = root.winfo_width(), root.winfo_height()
    if width <= 1 or height <= 1:
        raise GUIValidationError("Tk window has not been mapped to a usable size")
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = ImageGrab.grab(bbox=(x, y, x + width, y + height), xdisplay=None)
    image.save(destination)
    return {"width": width, "height": height, "bytes": destination.stat().st_size}
