#!/usr/bin/env python3
"""Check the portable dependencies used by image2-editable-ppt."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from run_build import find_node, find_presentations_skill


def main() -> None:
    node = find_node()
    presentations = find_presentations_skill()
    checks = {
        "python_pillow": importlib.util.find_spec("PIL") is not None,
        "python_numpy": importlib.util.find_spec("numpy") is not None,
        "node": str(node) if node else None,
        "presentations_skill": str(presentations) if presentations else None,
        "artifact_setup": None,
        "render_slides": None,
        "slides_test": None,
        "image_generation_tool": "Must be available to the Codex agent; cannot be probed from this script.",
    }
    if presentations:
        helper_paths = {
            "artifact_setup": presentations
            / "container_tools/setup_artifact_tool_workspace.mjs",
            "render_slides": presentations / "container_tools/render_slides.py",
            "slides_test": presentations / "container_tools/slides_test.py",
        }
        for key, value in helper_paths.items():
            checks[key] = str(value) if value.is_file() else None

    print(json.dumps(checks, indent=2, ensure_ascii=True))
    required = [
        checks["python_pillow"],
        checks["python_numpy"],
        checks["node"],
        checks["presentations_skill"],
        checks["artifact_setup"],
        checks["render_slides"],
        checks["slides_test"],
    ]
    if not all(required):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
