#!/usr/bin/env python3
"""Audit PPTX integrity, editability, manifest coverage, geometry, and visibility."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import posixpath
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def xml_root(archive: zipfile.ZipFile, name: str) -> ET.Element:
    return ET.fromstring(archive.read(name))


def slide_number(name: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", name)
    return int(match.group(1)) if match else 0


def relationship_map(archive: zipfile.ZipFile, slide_name: str) -> dict[str, str]:
    directory, filename = posixpath.split(slide_name)
    rel_name = posixpath.join(directory, "_rels", filename + ".rels")
    if rel_name not in archive.namelist():
        return {}
    root = xml_root(archive, rel_name)
    mapping = {}
    for rel in root.findall("rel:Relationship", NS):
        target = rel.get("Target")
        if target:
            normalized = posixpath.normpath(posixpath.join(directory, target)).lstrip("/")
            mapping[rel.get("Id", "")] = normalized
    return mapping


def normalized_text(value: str) -> str:
    return re.sub(r"\s+", "", value or "")


def shape_bounds(shape: ET.Element) -> tuple[int, int, int, int] | None:
    transform = shape.find("p:spPr/a:xfrm", NS)
    if transform is None:
        return None
    offset = transform.find("a:off", NS)
    extent = transform.find("a:ext", NS)
    if offset is None or extent is None:
        return None
    return (
        int(offset.get("x", "0")),
        int(offset.get("y", "0")),
        int(extent.get("cx", "0")),
        int(extent.get("cy", "0")),
    )


def overlap_ratio(inner: tuple[int, int, int, int], cover: tuple[int, int, int, int]) -> float:
    ix, iy, iw, ih = inner
    cx, cy, cw, ch = cover
    left = max(ix, cx)
    top = max(iy, cy)
    right = min(ix + iw, cx + cw)
    bottom = min(iy + ih, cy + ch)
    intersection = max(0, right - left) * max(0, bottom - top)
    return intersection / max(1, iw * ih)


def has_opaque_fill(shape: ET.Element) -> bool:
    solid_fill = shape.find("p:spPr/a:solidFill", NS)
    if solid_fill is None:
        return False
    alpha = solid_fill.find(".//a:alpha", NS)
    return alpha is None or int(alpha.get("val", "100000")) >= 95000


def load_manifest(path: Path) -> dict:
    try:
        import yaml
    except ImportError as exc:
        raise SystemExit(
            "PyYAML is required for --manifest. Install the skill requirements in a task-scoped environment."
        ) from exc
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"Manifest root must be a mapping: {path}")
    return data


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_source_image(path: Path) -> dict:
    try:
        from PIL import Image
    except ImportError as exc:
        raise SystemExit(
            "Pillow is required for manifest source validation. Install the skill requirements in a task-scoped environment."
        ) from exc
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        extrema = rgb.getextrema()
        channel_ranges = [high - low for low, high in extrema]
        entropy = rgb.convert("L").entropy()
        return {
            "size": list(rgb.size),
            "entropy": round(entropy, 6),
            "channel_ranges": channel_ranges,
            "non_uniform": entropy >= 0.10 or max(channel_ranges) >= 4,
            "sha256": sha256_file(path),
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    parser.add_argument("--expected-slides", type=int)
    parser.add_argument("--expected-text-file", help="One required text fragment per line")
    parser.add_argument("--manifest", help="Reconstruction YAML used to verify text, geometry, and crops")
    parser.add_argument("--regions-dir", help="Directory containing crops declared by the manifest")
    parser.add_argument("--regions-report", help="JSON provenance report created by extract_regions.py")
    parser.add_argument(
        "--geometry-tolerance",
        type=float,
        default=8.0,
        help="Allowed coordinate delta in manifest slide units (default: 8)",
    )
    parser.add_argument("--full-slide-threshold", type=float, default=0.90)
    parser.add_argument("--allow-full-slide-images", action="store_true")
    parser.add_argument("--allow-occluded-text", action="store_true")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    pptx_path = Path(args.pptx)
    errors: list[str] = []
    warnings: list[str] = []
    slides_report = []
    all_text = ""
    manifest_path = Path(args.manifest).resolve() if args.manifest else None
    manifest = load_manifest(manifest_path) if manifest_path else None
    manifest_objects = manifest.get("objects", []) if manifest else []
    manifest_regions = manifest.get("regions", []) if manifest else []
    manifest_slide_size = manifest.get("slide_size") if manifest else None
    manifest_checks = {
        "objects": len(manifest_objects),
        "regions": len(manifest_regions),
        "matched_text_objects": 0,
        "geometry_checked": 0,
        "region_files_found": 0,
        "region_provenance_verified": 0,
        "source": None,
    }

    if manifest_path and manifest:
        source_value = manifest.get("source")
        if not source_value:
            errors.append("Manifest does not declare a source image.")
        else:
            source_path = (manifest_path.parent / str(source_value)).resolve()
            if not source_path.is_file():
                errors.append(f"Manifest source image does not exist: {source_path}")
            else:
                source_info = inspect_source_image(source_path)
                manifest_checks["source"] = source_info
                if not source_info["non_uniform"]:
                    errors.append(f"Manifest source image is blank or nearly uniform: {source_path}")
        if not (
            isinstance(manifest_slide_size, list)
            and len(manifest_slide_size) == 2
            and all(isinstance(value, (int, float)) and value > 0 for value in manifest_slide_size)
        ):
            errors.append("Manifest slide_size must be [width, height] with positive numbers.")

        regions_dir = (
            Path(args.regions_dir).resolve()
            if args.regions_dir
            else (manifest_path.parent / "assets" / "regions").resolve()
        )
        for region in manifest_regions:
            if not isinstance(region, dict) or not region.get("output"):
                errors.append("Every manifest region must declare an output filename.")
                continue
            crop_path = regions_dir / str(region["output"])
            if crop_path.is_file() and crop_path.stat().st_size > 0:
                manifest_checks["region_files_found"] += 1
            else:
                errors.append(f"Declared raster fallback was not generated: {crop_path}")

        if manifest_regions:
            report_path = (
                Path(args.regions_report).resolve()
                if args.regions_report
                else regions_dir / "regions-report.json"
            )
            if not report_path.is_file():
                errors.append(
                    f"Raster provenance report is missing; generate crops with extract_regions.py: {report_path}"
                )
            else:
                try:
                    provenance = json.loads(report_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    errors.append(f"Cannot read raster provenance report {report_path}: {exc}")
                    provenance = {}
                source_info = manifest_checks.get("source") or {}
                if provenance.get("source_sha256") != source_info.get("sha256"):
                    errors.append("Raster provenance source hash does not match the manifest source image.")
                reported_regions = {
                    item.get("id"): item
                    for item in provenance.get("regions", [])
                    if isinstance(item, dict) and item.get("id")
                }
                for region in manifest_regions:
                    if not isinstance(region, dict) or not region.get("id") or not region.get("output"):
                        continue
                    item = reported_regions.get(region["id"])
                    crop_path = regions_dir / str(region["output"])
                    if not item:
                        errors.append(f"Raster provenance is missing region: {region['id']}")
                        continue
                    if Path(str(item.get("output", ""))).name != crop_path.name:
                        errors.append(f"Raster provenance output mismatch for region: {region['id']}")
                        continue
                    if crop_path.is_file() and item.get("output_sha256") == sha256_file(crop_path):
                        manifest_checks["region_provenance_verified"] += 1
                    else:
                        errors.append(f"Raster provenance hash mismatch for region: {region['id']}")

    try:
        archive = zipfile.ZipFile(pptx_path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise SystemExit(f"Cannot open PPTX package: {exc}")

    with archive:
        bad_member = archive.testzip()
        if bad_member:
            errors.append(f"Corrupt ZIP member: {bad_member}")
        names = archive.namelist()
        slide_names = sorted(
            [name for name in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)],
            key=slide_number,
        )
        if args.expected_slides is not None and len(slide_names) != args.expected_slides:
            errors.append(f"Expected {args.expected_slides} slides, found {len(slide_names)}.")

        presentation = xml_root(archive, "ppt/presentation.xml")
        slide_size = presentation.find("p:sldSz", NS)
        slide_width = int(slide_size.get("cx", "1")) if slide_size is not None else 1
        slide_height = int(slide_size.get("cy", "1")) if slide_size is not None else 1
        package_media = {
            name for name in names if name.startswith("ppt/media/") and not name.endswith("/")
        }
        for media in package_media:
            if archive.getinfo(media).file_size == 0:
                errors.append(f"Empty media file: {media}")

        slide_entries: dict[int, list[dict]] = {}

        for index, slide_name in enumerate(slide_names, start=1):
            root = xml_root(archive, slide_name)
            rels = relationship_map(archive, slide_name)
            text_fragments = [node.text or "" for node in root.findall(".//a:t", NS)]
            slide_text = "".join(text_fragments)
            all_text += "\n" + slide_text
            entries = []
            for order, shape in enumerate(root.findall(".//p:sp", NS)):
                entries.append(
                    {
                        "order": order,
                        "text": "".join(node.text or "" for node in shape.findall(".//a:t", NS)),
                        "bounds": shape_bounds(shape),
                        "opaque": has_opaque_fill(shape),
                    }
                )
            slide_entries[index] = entries

            occluded_text = []
            for position, entry in enumerate(entries):
                if not normalized_text(entry["text"]) or not entry["bounds"]:
                    continue
                for cover in entries[position + 1 :]:
                    if cover["opaque"] and cover["bounds"] and overlap_ratio(entry["bounds"], cover["bounds"]) >= 0.85:
                        occluded_text.append(entry["text"])
                        break
            if occluded_text:
                message = (
                    f"Slide {index} has {len(occluded_text)} text shape(s) probably hidden by later opaque shapes: "
                    + ", ".join(repr(text) for text in occluded_text[:5])
                )
                if args.allow_occluded_text:
                    warnings.append(message)
                else:
                    errors.append(message)
            full_slide_images = []
            missing_media = []
            for picture in root.findall(".//p:pic", NS):
                transform = picture.find("p:spPr/a:xfrm", NS)
                area_ratio = None
                if transform is not None:
                    extent = transform.find("a:ext", NS)
                    if extent is not None:
                        width = int(extent.get("cx", "0"))
                        height = int(extent.get("cy", "0"))
                        area_ratio = (width * height) / max(1, slide_width * slide_height)
                        if area_ratio >= args.full_slide_threshold:
                            full_slide_images.append(area_ratio)
                blip = picture.find("p:blipFill/a:blip", NS)
                if blip is not None:
                    rel_id = blip.get(f"{{{NS['r']}}}embed")
                    target = rels.get(rel_id or "")
                    if target and target not in names:
                        missing_media.append(target)
            if missing_media:
                errors.extend(f"Slide {index} references missing media: {name}" for name in missing_media)
            if full_slide_images:
                message = (
                    f"Slide {index} contains {len(full_slide_images)} image(s) covering at least "
                    f"{args.full_slide_threshold:.0%} of the slide."
                )
                if args.allow_full_slide_images:
                    warnings.append(message)
                else:
                    errors.append(message)
            slides_report.append(
                {
                    "slide": index,
                    "text_shapes": len([shape for shape in root.findall(".//p:sp", NS) if shape.findall(".//a:t", NS)]),
                    "shapes": len(root.findall(".//p:sp", NS)),
                    "pictures": len(root.findall(".//p:pic", NS)),
                    "connectors": len(root.findall(".//p:cxnSp", NS)),
                    "graphic_frames": len(root.findall(".//p:graphicFrame", NS)),
                    "text_characters": len(slide_text),
                    "full_slide_images": len(full_slide_images),
                    "probably_occluded_text": len(occluded_text),
                }
            )

        if manifest_regions:
            picture_count = sum(slide["pictures"] for slide in slides_report)
            if picture_count < len(manifest_regions):
                errors.append(
                    f"Manifest declares {len(manifest_regions)} raster fallback region(s), "
                    f"but the PPTX contains only {picture_count} picture(s)."
                )

        matched_manifest_entries = []
        for obj in manifest_objects:
            if not isinstance(obj, dict) or obj.get("type") != "text" or not obj.get("text"):
                continue
            expected = str(obj["text"])
            expected_norm = normalized_text(expected)
            slide_index = int(obj.get("slide", 1))
            candidates = [
                entry
                for entry in slide_entries.get(slide_index, [])
                if normalized_text(entry["text"]) == expected_norm
            ]
            if not candidates:
                errors.append(f"Manifest editable text not found on slide {slide_index}: {expected}")
                continue

            expected_bounds = obj.get("slide_bounds")
            selected = candidates[0]
            if (
                isinstance(expected_bounds, list)
                and len(expected_bounds) == 4
                and isinstance(manifest_slide_size, list)
                and len(manifest_slide_size) == 2
            ):
                manifest_width, manifest_height = map(float, manifest_slide_size)

                def geometry_error(entry: dict) -> float:
                    if not entry["bounds"]:
                        return math.inf
                    x, y, width, height = entry["bounds"]
                    actual = [
                        x / slide_width * manifest_width,
                        y / slide_height * manifest_height,
                        width / slide_width * manifest_width,
                        height / slide_height * manifest_height,
                    ]
                    return max(abs(actual[i] - float(expected_bounds[i])) for i in range(4))

                selected = min(candidates, key=geometry_error)
                delta = geometry_error(selected)
                manifest_checks["geometry_checked"] += 1
                if delta > args.geometry_tolerance:
                    errors.append(
                        f"Manifest geometry mismatch for {obj.get('id', expected)!r} on slide {slide_index}: "
                        f"maximum delta {delta:.1f} exceeds {args.geometry_tolerance:.1f}."
                    )
            manifest_checks["matched_text_objects"] += 1
            matched_manifest_entries.append((obj, selected, slide_index))

        for left_index, (left_obj, left_entry, left_slide) in enumerate(matched_manifest_entries):
            if "z" not in left_obj:
                continue
            for right_obj, right_entry, right_slide in matched_manifest_entries[left_index + 1 :]:
                if right_slide != left_slide or "z" not in right_obj:
                    continue
                left_z = float(left_obj["z"])
                right_z = float(right_obj["z"])
                wrong_order = (left_z < right_z and left_entry["order"] > right_entry["order"]) or (
                    left_z > right_z and left_entry["order"] < right_entry["order"]
                )
                if wrong_order:
                    errors.append(
                        f"Manifest z-order mismatch on slide {left_slide}: "
                        f"{left_obj.get('id', left_obj.get('text'))!r} vs "
                        f"{right_obj.get('id', right_obj.get('text'))!r}."
                    )
                    break

        expected_fragments = []
        if args.expected_text_file:
            expected_fragments = [
                line.strip()
                for line in Path(args.expected_text_file).read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            ]
            for fragment in expected_fragments:
                if fragment not in all_text:
                    errors.append(f"Expected editable text not found: {fragment}")

    report = {
        "ok": not errors,
        "pptx": str(pptx_path.resolve()),
        "slide_count": len(slides_report),
        "slides": slides_report,
        "expected_text_fragments": len(expected_fragments),
        "manifest": manifest_checks if manifest else None,
        "errors": errors,
        "warnings": warnings,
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
