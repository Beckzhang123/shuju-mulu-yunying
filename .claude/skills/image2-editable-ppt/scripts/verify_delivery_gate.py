#!/usr/bin/env python3
"""Verify the mandatory image2-editable-ppt delivery gate."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def read_json(path: Path, errors: list[str]) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(errors, f"invalid JSON: {path}: {exc}")
        return {}


def validate_image(path: Path, errors: list[str]) -> None:
    try:
        with Image.open(path) as image:
            image.verify()
    except Exception as exc:
        fail(errors, f"unreadable image: {path}: {exc}")


def report_passed(report: dict) -> bool:
    candidates = [
        report.get("status"),
        report.get("final_qa", {}).get("status"),
        report.get("manual_visual_inspection", {}).get("status"),
    ]
    return any(str(value).lower() == "pass" for value in candidates if value is not None)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-dir", required=True, type=Path)
    parser.add_argument("--slides", required=True, type=int)
    args = parser.parse_args()

    root = args.project_dir.expanduser().resolve()
    count = args.slides
    errors: list[str] = []

    if count < 1:
        fail(errors, "--slides must be positive")

    singleton_files = [
        root / "source-boundary.txt",
        root / "icon-assets" / "manifest.json",
        root / "visual-qa" / "reference-render-diff.png",
        root / "visual-qa" / "report.json",
        root / "final-deck.pptx",
    ]
    for path in singleton_files:
        if not path.is_file() or path.stat().st_size == 0:
            fail(errors, f"missing or empty required file: {path}")

    approved_paths: list[Path] = []
    for slide in range(1, count + 1):
        suffix = f"{slide:02d}"
        required = [
            root / "approved-slides" / f"slide-{suffix}.png",
            root / "decomposition" / f"slide-{suffix}.json",
            root / "clean-backgrounds" / f"slide-{suffix}.png",
            root / "rendered-ppt" / f"slide-{suffix}.png",
        ]
        for path in required:
            if not path.is_file() or path.stat().st_size == 0:
                fail(errors, f"missing or empty slide file: {path}")
        approved_paths.append(required[0])
        for image_path in (required[0], required[2], required[3]):
            if image_path.is_file() and image_path.stat().st_size:
                validate_image(image_path, errors)
        if required[1].is_file() and required[1].stat().st_size:
            read_json(required[1], errors)

    diff_path = root / "visual-qa" / "reference-render-diff.png"
    if diff_path.is_file() and diff_path.stat().st_size:
        validate_image(diff_path, errors)

    manifest_path = root / "icon-assets" / "manifest.json"
    manifest = read_json(manifest_path, errors) if manifest_path.is_file() else {}
    assets = manifest.get("assets", [])
    if not isinstance(assets, list):
        fail(errors, "icon manifest assets must be a list")
        assets = []
    unresolved = []
    undersized = []
    for asset in assets:
        warnings = asset.get("warnings", []) or []
        if warnings:
            unresolved.append((asset.get("id"), warnings))
        longest = asset.get("longest_edge")
        if longest is None:
            longest = max(asset.get("width", 0) or 0, asset.get("height", 0) or 0)
        if longest and longest < 384:
            undersized.append((asset.get("id"), longest))
    if unresolved:
        fail(errors, f"icon warnings remain: {unresolved}")
    if undersized:
        fail(errors, f"undersized icon assets: {undersized}")

    report_path = root / "visual-qa" / "report.json"
    report = read_json(report_path, errors) if report_path.is_file() else {}
    if report and not report_passed(report):
        fail(errors, "visual-qa/report.json does not contain a pass status")

    deck_path = root / "final-deck.pptx"
    if deck_path.is_file() and deck_path.stat().st_size:
        try:
            approved_hashes = {
                hashlib.sha256(path.read_bytes()).hexdigest()
                for path in approved_paths
                if path.is_file()
            }
            with zipfile.ZipFile(deck_path) as archive:
                slide_xml = [
                    name
                    for name in archive.namelist()
                    if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
                ]
                if len(slide_xml) != count:
                    fail(errors, f"PPTX slide count is {len(slide_xml)}, expected {count}")
                embedded = []
                for name in archive.namelist():
                    if not name.startswith("ppt/media/"):
                        continue
                    digest = hashlib.sha256(archive.read(name)).hexdigest()
                    if digest in approved_hashes:
                        embedded.append(name)
                if embedded:
                    fail(errors, f"approved full-slide images embedded in PPTX: {embedded}")
        except Exception as exc:
            fail(errors, f"invalid PPTX: {deck_path}: {exc}")

    if errors:
        print("DELIVERY GATE: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("DELIVERY GATE: PASS")
    print(f"project={root}")
    print(f"slides={count}")
    print(f"icons={len(assets)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
