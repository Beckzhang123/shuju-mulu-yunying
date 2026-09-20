#!/usr/bin/env python3
"""Check image-to-PPT runtime capabilities without mutating the environment."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def module_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def command_path(*names: str) -> str | None:
    for name in names:
        resolved = shutil.which(name)
        if resolved:
            return resolved
    return None


def node_resolves(package_name: str) -> bool:
    node = command_path("node")
    if not node:
        return False
    result = subprocess.run(
        [node, "-e", "require.resolve(process.argv[1])", package_name],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.returncode == 0


def artifact_candidates(explicit: str | None) -> list[Path]:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    env_path = os.environ.get("IMAGE_TO_PPT_ARTIFACT_TOOL")
    if env_path:
        candidates.append(Path(env_path).expanduser())
    cwd_package = Path.cwd() / "node_modules" / "@oai" / "artifact-tool"
    candidates.append(cwd_package)
    runtime_root = Path.home() / ".cache" / "codex-runtimes"
    if runtime_root.exists():
        candidates.extend(runtime_root.glob("*/dependencies/node/node_modules/@oai/artifact-tool"))
    seen: set[str] = set()
    return [p for p in candidates if not (str(p.resolve()) in seen or seen.add(str(p.resolve())))]


def check_artifact_tool(explicit: str | None) -> dict[str, object]:
    node = command_path("node")
    if not node:
        return {"available": False, "reason": "node executable not found"}
    for package_dir in artifact_candidates(explicit):
        if package_dir.is_file() and package_dir.name == "package.json":
            package_dir = package_dir.parent
        package_json = package_dir / "package.json"
        if not package_json.exists():
            continue
        entrypoints = [
            package_dir / "dist" / "node" / "artifact_tool.mjs",
            package_dir / "dist" / "artifact_tool.mjs",
        ]
        entrypoint = next((candidate for candidate in entrypoints if candidate.exists()), None)
        if not entrypoint:
            return {
                "available": False,
                "path": str(package_dir),
                "reason": "artifact-tool entrypoint is missing",
            }
        probe = subprocess.run(
            [
                node,
                "--input-type=module",
                "-e",
                "import(process.argv[1]).then(()=>process.exit(0)).catch(e=>{console.error(e.message);process.exit(1)})",
                str(entrypoint),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if probe.returncode == 0:
            return {"available": True, "path": str(package_dir)}
        return {
            "available": False,
            "path": str(package_dir),
            "reason": (probe.stderr or probe.stdout).strip() or "artifact-tool import failed",
        }
    return {"available": False, "reason": "@oai/artifact-tool package not found"}


def detect_client(requested: str) -> str:
    if requested != "auto":
        return requested
    if os.environ.get("WPS_COMATE") or ".wpscomate" in str(Path.cwd()):
        return "wps"
    if (Path.home() / ".codex").exists():
        return "codex"
    return "generic"


def font_status(font: str) -> dict[str, object]:
    fc_match = command_path("fc-match")
    if not fc_match:
        return {"font": font, "available": None, "reason": "fc-match not found"}
    result = subprocess.run(
        [fc_match, "-f", "%{family}", font], capture_output=True, text=True, check=False
    )
    matched = result.stdout.strip()
    expected = font.casefold().replace(" ", "")
    actual = matched.casefold().replace(" ", "")
    return {"font": font, "available": expected in actual, "matched": matched}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=["auto", "codex", "wps", "generic"], default="auto")
    parser.add_argument("--artifact-tool", help="Explicit @oai/artifact-tool package directory")
    parser.add_argument("--engine-path", help="Explicit native PPTX engine or executable path")
    parser.add_argument("--font", action="append", default=[], help="Font family to probe; repeatable")
    parser.add_argument("--require-renderer", action="store_true")
    parser.add_argument("--json", dest="json_path", help="Write the report to this JSON path")
    args = parser.parse_args()

    client = detect_client(args.client)
    commands = {
        "python": sys.executable,
        "node": command_path("node"),
        "imagemagick": command_path("magick", "convert"),
        "libreoffice": command_path("soffice", "libreoffice"),
    }
    python_modules = {
        "yaml": module_available("yaml"),
        "PIL": module_available("PIL"),
        "pptx": module_available("pptx"),
    }
    artifact = check_artifact_tool(args.artifact_tool)
    pptxgenjs = node_resolves("pptxgenjs")
    explicit_engine = bool(args.engine_path and Path(args.engine_path).expanduser().exists())

    if client == "codex":
        authoring = bool(artifact.get("available")) or explicit_engine
        authoring_detail = "artifact-tool" if artifact.get("available") else "explicit engine"
    elif client == "wps":
        authoring = pptxgenjs or explicit_engine
        authoring_detail = "pptxgenjs" if pptxgenjs else "explicit WPS/native engine"
    else:
        authoring = pptxgenjs or python_modules["pptx"] or explicit_engine
        authoring_detail = "pptxgenjs/python-pptx/explicit engine"

    inspection = bool(commands["imagemagick"] or python_modules["PIL"])
    known_apps = [
        Path("/Applications/Microsoft PowerPoint.app"),
        Path("/Applications/wpsoffice.app"),
        Path("/Applications/WPS Office.app"),
    ]
    renderer = bool(commands["libreoffice"] or any(path.exists() for path in known_apps))
    toolkit_ready = python_modules["yaml"] and python_modules["PIL"]

    errors: list[str] = []
    warnings: list[str] = []
    if not authoring:
        errors.append(f"No editable PPTX authoring engine detected for the {client} adapter.")
    if not inspection:
        errors.append("No original-resolution image inspection capability detected.")
    if args.require_renderer and not renderer:
        errors.append("No slide renderer detected, but --require-renderer was set.")
    elif not renderer:
        warnings.append("No known renderer detected; final visual verification will require another client.")
    if not toolkit_ready:
        warnings.append("Toolkit dependencies are incomplete; install requirements.txt in an isolated environment.")
    if artifact.get("path") and not artifact.get("available"):
        warnings.append(f"artifact-tool was found but is not importable: {artifact.get('reason')}")

    report = {
        "ok": not errors,
        "client": client,
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "capabilities": {
            "authoring": authoring,
            "authoring_detail": authoring_detail,
            "image_inspection": inspection,
            "renderer": renderer,
            "toolkit_dependencies": toolkit_ready,
        },
        "commands": commands,
        "python_modules": python_modules,
        "node_modules": {"pptxgenjs": pptxgenjs},
        "artifact_tool": artifact,
        "fonts": [font_status(font) for font in args.font],
        "errors": errors,
        "warnings": warnings,
        "remediation": [
            "Install requirements.txt into a task-scoped virtual environment when yaml or PIL is missing.",
            "Use the active presentation adapter's supported setup path; do not patch shared runtime packages in place.",
        ],
    }

    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.json_path:
        target = Path(args.json_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
