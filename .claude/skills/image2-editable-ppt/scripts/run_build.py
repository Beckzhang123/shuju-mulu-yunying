#!/usr/bin/env python3
"""Initialize the bundled Artifact Tool workspace and build a deck spec."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path


def find_node() -> Path | None:
    override = os.environ.get("NODE_BINARY")
    if override and Path(override).is_file():
        return Path(override).resolve()
    system_node = shutil.which("node")
    if system_node:
        return Path(system_node).resolve()
    candidates = sorted(
        Path.home().glob(".cache/codex-runtimes/*/dependencies/node/bin/node"),
        reverse=True,
    )
    return candidates[0].resolve() if candidates else None


def find_presentations_skill() -> Path | None:
    override = os.environ.get("PRESENTATIONS_SKILL_DIR")
    if override:
        candidate = Path(override).expanduser().resolve()
        if (candidate / "container_tools/setup_artifact_tool_workspace.mjs").is_file():
            return candidate

    direct_candidates = [
        Path.home() / ".codex/skills/presentations",
        Path.home() / ".agents/skills/presentations",
    ]
    for candidate in direct_candidates:
        if (candidate / "container_tools/setup_artifact_tool_workspace.mjs").is_file():
            return candidate.resolve()

    plugin_candidates = sorted(
        Path.home().glob(
            ".codex/plugins/cache/openai-primary-runtime/presentations/*/skills/presentations"
        ),
        reverse=True,
    )
    for candidate in plugin_candidates:
        if (candidate / "container_tools/setup_artifact_tool_workspace.mjs").is_file():
            return candidate.resolve()
    return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="Deck JSON spec")
    parser.add_argument("--out", required=True, help="Output PPTX path")
    parser.add_argument("--qa-dir", help="Artifact Tool preview/layout output directory")
    parser.add_argument("--workspace", help="Scratch workspace initialized for Artifact Tool")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    spec = Path(args.spec).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    qa_dir = (
        Path(args.qa_dir).expanduser().resolve()
        if args.qa_dir
        else out.parent / f"{out.stem}-artifact-qa"
    )
    workspace = (
        Path(args.workspace).expanduser().resolve()
        if args.workspace
        else out.parent / f".{out.stem}-artifact-workspace"
    )
    if not spec.is_file():
        raise SystemExit(f"Deck spec not found: {spec}")

    node = find_node()
    if not node:
        raise SystemExit("Node.js not found. Set NODE_BINARY to the Node.js executable.")
    presentations = find_presentations_skill()
    if not presentations:
        raise SystemExit(
            "Presentations skill not found. Install/enable it or set PRESENTATIONS_SKILL_DIR."
        )

    setup = presentations / "container_tools/setup_artifact_tool_workspace.mjs"
    source_builder = Path(__file__).with_name("build_layered_pptx.mjs")
    workspace.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)

    subprocess.run(
        [str(node), str(setup), "--workspace", str(workspace)],
        check=True,
    )
    workspace_builder = workspace / "build_layered_pptx.mjs"
    shutil.copy2(source_builder, workspace_builder)
    subprocess.run(
        [
            str(node),
            str(workspace_builder),
            "--spec",
            str(spec),
            "--out",
            str(out),
            "--qa-dir",
            str(qa_dir),
        ],
        cwd=workspace,
        check=True,
    )
    print(f"pptx: {out}")
    print(f"artifact_qa: {qa_dir}")
    print(f"workspace: {workspace}")


if __name__ == "__main__":
    main()
