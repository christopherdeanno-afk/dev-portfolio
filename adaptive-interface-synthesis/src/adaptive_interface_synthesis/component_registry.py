"""PASS 07 reusable GUI component and output-renderer registry."""

from __future__ import annotations

from typing import Any


def component_registry() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "pass_id": "PASS_07_OPERATIONAL_HARDENING",
        "input_components": {
            "text_entry": {"widget": "ttk.Entry", "supports": ["string"]},
            "numeric_entry": {"widget": "ttk.Entry", "supports": ["integer", "number"]},
            "checkbox": {"widget": "ttk.Checkbutton", "supports": ["boolean"]},
            "choice_select": {"widget": "ttk.Combobox", "supports": ["choices"]},
            "integer_spinner": {"widget": "ttk.Spinbox", "supports": ["count"]},
            "file_path": {"widget": "ttk.Entry+filedialog", "supports": ["existing_file", "new_file", "existing_directory", "new_directory"]},
            "repeatable_text": {"widget": "tk.Text", "supports": ["append", "nargs_star", "nargs_plus", "fixed_nargs"]},
            "repeatable_path": {"widget": "ttk.Entry+askopenfilenames", "supports": ["repeated_paths"]},
        },
        "output_renderers": {
            "empty_state": {"kind": "inline"},
            "text_viewer": {"kind": "inline"},
            "traceback_viewer": {"kind": "inline"},
            "json_tree": {"kind": "structured"},
            "json_lines_table": {"kind": "structured"},
            "table_viewer": {"kind": "structured"},
            "image_viewer": {"kind": "file"},
            "external_audio_player": {"kind": "file"},
            "external_video_player": {"kind": "file"},
            "file_metadata": {"kind": "fallback"},
            "generated_files": {"kind": "file_collection"},
        },
        "layout_capabilities": ["scrollable_form", "argument_sections", "operation_selector", "live_stream_tabs", "structured_result_tab", "generated_files_tab", "saved_presets", "execution_history"],
        "truth": "Registry describes components shipped by PASS 07. Retained visual desktop usability remains unverified.",
    }
