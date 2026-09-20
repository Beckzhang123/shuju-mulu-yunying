#!/usr/bin/env python3
"""Extract transparent, supersampled icon assets from approved slide images."""

from __future__ import annotations

import argparse
import json
import math
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="Icon crop JSON spec")
    parser.add_argument("--reference-dir", required=True, help="Approved full-slide images")
    parser.add_argument("--background-dir", help="Matching clean background plates")
    parser.add_argument("--output-dir", required=True, help="Transparent icon output directory")
    parser.add_argument("--target-px", type=int, default=512, help="Target longest edge")
    parser.add_argument("--min-px", type=int, default=384, help="Hard minimum longest edge")
    return parser.parse_args()


def mapped_box(
    image: Image.Image,
    box: list[float],
    slide_width: float,
    slide_height: float,
) -> tuple[int, int, int, int]:
    x, y, w, h = box
    sx = image.width / slide_width
    sy = image.height / slide_height
    return (
        round(x * sx),
        round(y * sy),
        round((x + w) * sx),
        round((y + h) * sy),
    )


def crop_image(
    image_path: Path,
    box: list[float],
    slide_width: float,
    slide_height: float,
) -> Image.Image:
    image = Image.open(image_path).convert("RGBA")
    return image.crop(mapped_box(image, box, slide_width, slide_height))


def dilate(mask: np.ndarray, iterations: int = 1) -> np.ndarray:
    out = mask.copy()
    for _ in range(iterations):
        padded = np.pad(out, 1, constant_values=False)
        grown = np.zeros_like(out)
        for dy in range(3):
            for dx in range(3):
                grown |= padded[dy : dy + out.shape[0], dx : dx + out.shape[1]]
        out = grown
    return out


def fill_holes(mask: np.ndarray) -> np.ndarray:
    height, width = mask.shape
    inverse = ~mask
    visited = np.zeros_like(inverse)
    queue: deque[tuple[int, int]] = deque()
    for x in range(width):
        queue.append((0, x))
        queue.append((height - 1, x))
    for y in range(height):
        queue.append((y, 0))
        queue.append((y, width - 1))
    while queue:
        y, x = queue.popleft()
        if (
            y < 0
            or x < 0
            or y >= height
            or x >= width
            or visited[y, x]
            or not inverse[y, x]
        ):
            continue
        visited[y, x] = True
        queue.extend(((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))
    return mask | (inverse & ~visited)


def edge_alpha(image: Image.Image, tolerance: float = 34) -> Image.Image:
    array = np.asarray(image.convert("RGBA")).copy()
    rgb = array[:, :, :3].astype(np.int16)
    height, width = rgb.shape[:2]
    edge = np.concatenate((rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]), axis=0)
    background = np.median(edge, axis=0)
    distance = np.sqrt(((rgb - background) ** 2).sum(axis=2))
    maximum = rgb.max(axis=2)
    minimum = rgb.min(axis=2)
    low_saturation_light = (maximum > 210) & ((maximum - minimum) < 35)
    background_like = (distance < tolerance) | low_saturation_light

    visited = np.zeros((height, width), dtype=bool)
    queue: deque[tuple[int, int]] = deque()
    for x in range(width):
        queue.append((0, x))
        queue.append((height - 1, x))
    for y in range(height):
        queue.append((y, 0))
        queue.append((y, width - 1))
    while queue:
        y, x = queue.popleft()
        if (
            y < 0
            or x < 0
            or y >= height
            or x >= width
            or visited[y, x]
            or not background_like[y, x]
        ):
            continue
        visited[y, x] = True
        queue.extend(((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)))

    array[:, :, 3] = np.where(visited, 0, array[:, :, 3]).astype(np.uint8)
    return Image.fromarray(array, "RGBA")


def keyed_background_alpha(
    image: Image.Image,
    tolerance: float = 18,
    gain: float = 8,
) -> Image.Image:
    array = np.asarray(image.convert("RGBA")).copy()
    rgb = array[:, :, :3].astype(np.float32)
    edge = np.concatenate((rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]), axis=0)
    background = np.median(edge, axis=0)
    distance = np.sqrt(((rgb - background) ** 2).sum(axis=2))
    alpha = np.clip((distance - tolerance) * gain, 0, 255).astype(np.uint8)
    array[:, :, 3] = np.minimum(array[:, :, 3], alpha)
    return Image.fromarray(array, "RGBA")


def color_stroke_mask(image: Image.Image) -> Image.Image:
    array = np.asarray(image.convert("RGBA")).copy()
    rgb = array[:, :, :3].astype(np.int16)
    maximum = rgb.max(axis=2)
    minimum = rgb.min(axis=2)
    saturation = maximum - minimum
    mask = dilate(((saturation > 38) & (maximum < 245)) | (maximum < 120), 1)
    array[:, :, 3] = np.where(mask, array[:, :, 3], 0).astype(np.uint8)
    return Image.fromarray(array, "RGBA")


def clean_difference(reference: Image.Image, background: Image.Image) -> Image.Image:
    background = background.resize(reference.size, Image.Resampling.LANCZOS)
    foreground_array = np.asarray(reference.convert("RGBA")).copy()
    background_array = np.asarray(background.convert("RGBA"))
    difference = np.abs(
        foreground_array[:, :, :3].astype(np.int16)
        - background_array[:, :, :3].astype(np.int16)
    ).mean(axis=2)
    mask = fill_holes(dilate(difference > 18, 2))
    foreground_array[:, :, 3] = np.where(
        mask, foreground_array[:, :, 3], 0
    ).astype(np.uint8)
    return Image.fromarray(foreground_array, "RGBA")


def trim_alpha(image: Image.Image, padding: int = 8) -> Image.Image:
    array = np.asarray(image.convert("RGBA"))
    ys, xs = np.where(array[:, :, 3] > 8)
    if len(xs) == 0:
        raise ValueError("Extraction produced no opaque pixels")
    left = max(0, int(xs.min()) - padding)
    right = min(image.width, int(xs.max()) + padding + 1)
    top = max(0, int(ys.min()) - padding)
    bottom = min(image.height, int(ys.max()) + padding + 1)
    return image.crop((left, top, right, bottom))


def main_object(image: Image.Image, padding: int = 6) -> Image.Image:
    array = np.asarray(image.convert("RGBA")).copy()
    mask = array[:, :, 3] > 8
    height, width = mask.shape
    visited = np.zeros_like(mask)
    best: list[tuple[int, int]] = []
    for start_y in range(height):
        for start_x in range(width):
            if visited[start_y, start_x] or not mask[start_y, start_x]:
                continue
            queue = deque(((start_y, start_x),))
            component: list[tuple[int, int]] = []
            visited[start_y, start_x] = True
            while queue:
                y, x = queue.popleft()
                component.append((y, x))
                for next_y, next_x in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if (
                        0 <= next_y < height
                        and 0 <= next_x < width
                        and not visited[next_y, next_x]
                        and mask[next_y, next_x]
                    ):
                        visited[next_y, next_x] = True
                        queue.append((next_y, next_x))
            if len(component) > len(best):
                best = component
    if not best:
        raise ValueError("Extraction produced no connected icon object")
    main_mask = np.zeros_like(mask)
    ys = np.array([point[0] for point in best])
    xs = np.array([point[1] for point in best])
    main_mask[ys, xs] = True
    main_mask = fill_holes(dilate(main_mask, 1))
    array[:, :, 3] = np.where(main_mask, array[:, :, 3], 0).astype(np.uint8)
    return trim_alpha(Image.fromarray(array, "RGBA"), padding)


def upscale_rgba(image: Image.Image, target_px: int) -> Image.Image:
    image = image.convert("RGBA")
    scale = max(1.0, target_px / max(image.width, image.height))
    new_size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    if new_size == image.size:
        return image

    array = np.asarray(image).astype(np.float32)
    alpha = array[:, :, 3:4] / 255.0
    premultiplied = array[:, :, :3] * alpha
    channels = []
    for index in range(3):
        channel = Image.fromarray(
            np.clip(premultiplied[:, :, index], 0, 255).astype(np.uint8), "L"
        )
        channels.append(
            np.asarray(channel.resize(new_size, Image.Resampling.LANCZOS)).astype(
                np.float32
            )
        )
    alpha_image = Image.fromarray(array[:, :, 3].astype(np.uint8), "L").resize(
        new_size, Image.Resampling.LANCZOS
    )
    alpha_up = np.asarray(alpha_image).astype(np.float32) / 255.0
    premultiplied_up = np.stack(channels, axis=2)
    rgb = np.where(
        alpha_up[:, :, None] > 0.01,
        premultiplied_up / np.maximum(alpha_up[:, :, None], 0.01),
        255.0,
    )
    rgb_image = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    rgb_image = rgb_image.filter(
        ImageFilter.UnsharpMask(radius=1.2, percent=135, threshold=2)
    )
    output = rgb_image.convert("RGBA")
    output.putalpha(alpha_image)
    return output


def component_count(image: Image.Image, minimum_area: int = 12) -> int:
    mask = np.asarray(image.convert("RGBA"))[:, :, 3] > 16
    height, width = mask.shape
    visited = np.zeros_like(mask)
    count = 0
    for start_y in range(height):
        for start_x in range(width):
            if visited[start_y, start_x] or not mask[start_y, start_x]:
                continue
            queue = deque(((start_y, start_x),))
            visited[start_y, start_x] = True
            area = 0
            while queue:
                y, x = queue.popleft()
                area += 1
                for next_y, next_x in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if (
                        0 <= next_y < height
                        and 0 <= next_x < width
                        and not visited[next_y, next_x]
                        and mask[next_y, next_x]
                    ):
                        visited[next_y, next_x] = True
                        queue.append((next_y, next_x))
            if area >= minimum_area:
                count += 1
    return count


def checkerboard(size: tuple[int, int], cell: int = 10) -> Image.Image:
    width, height = size
    array = np.zeros((height, width, 3), dtype=np.uint8)
    colors = (np.array((238, 241, 245)), np.array((210, 216, 224)))
    for y in range(height):
        for x in range(width):
            array[y, x] = colors[((x // cell) + (y // cell)) % 2]
    return Image.fromarray(array, "RGB")


def preview_icon(image: Image.Image, size: tuple[int, int] = (150, 124)) -> Image.Image:
    canvas = checkerboard(size).convert("RGBA")
    icon = image.copy()
    icon.thumbnail((size[0] - 16, size[1] - 16), Image.Resampling.LANCZOS)
    x = (size[0] - icon.width) // 2
    y = (size[1] - icon.height) // 2
    canvas.alpha_composite(icon, (x, y))
    return canvas.convert("RGB")


def resolve_slide_path(directory: Path, pattern: str, slide: int) -> Path:
    candidate = directory / pattern.format(slide=slide)
    if candidate.is_file():
        return candidate
    raise FileNotFoundError(candidate)


def build_contact_sheet(items: list[dict[str, object]], output_path: Path) -> None:
    columns = 4
    cell_width = 240
    cell_height = 200
    rows = math.ceil(len(items) / columns)
    sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("Arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    for index, item in enumerate(items):
        column = index % columns
        row = index // columns
        x = column * cell_width
        y = row * cell_height
        draw.text((x + 10, y + 8), str(item["id"]), fill=(25, 34, 48), font=font)
        draw.text(
            (x + 10, y + 25),
            f"{item['mode']} | {item['width']}x{item['height']}",
            fill=(75, 85, 99),
            font=font,
        )
        warnings = item.get("warnings") or []
        if warnings:
            warning_labels = {
                "edge_alpha_touches_border": "edge touch",
                "many_disconnected_components_review_for_text_contamination": "many components",
            }
            draw.text(
                (x + 10, y + 42),
                "REVIEW: "
                + ", ".join(warning_labels.get(str(value), str(value)[:18]) for value in warnings),
                fill=(190, 35, 45),
                font=font,
            )
        image = Image.open(str(item["path"])).convert("RGBA")
        sheet.paste(preview_icon(image), (x + 45, y + 66))
    sheet.save(output_path)


def extract_asset(
    asset: dict[str, object],
    reference_dir: Path,
    background_dir: Path | None,
    reference_pattern: str,
    background_pattern: str,
    slide_width: float,
    slide_height: float,
    default_target_px: int,
    default_min_px: int,
    output_dir: Path,
) -> dict[str, object]:
    asset_id = str(asset["id"])
    slide = int(asset["slide"])
    box = asset.get("box")
    if not isinstance(box, list) or len(box) != 4:
        raise ValueError(f"{asset_id}: box must be [x, y, w, h]")
    mode = str(asset.get("mode", "main"))
    source = str(asset.get("source", "reference"))
    padding = int(asset.get("pad", 8))
    target_px = int(asset.get("target_px", default_target_px))
    min_px = int(asset.get("min_px", default_min_px))

    reference_path = resolve_slide_path(reference_dir, reference_pattern, slide)
    if source == "background":
        if not background_dir:
            raise ValueError(f"{asset_id}: background source requested without --background-dir")
        source_path = resolve_slide_path(background_dir, background_pattern, slide)
    else:
        source_path = reference_path
    raw = crop_image(source_path, box, slide_width, slide_height)

    if mode == "raw":
        extracted = raw
    elif mode == "edge_all":
        extracted = edge_alpha(raw, float(asset.get("edge_tolerance", 34)))
    elif mode == "stroke":
        extracted = color_stroke_mask(raw)
    elif mode == "key_bg":
        extracted = keyed_background_alpha(
            raw,
            float(asset.get("key_tolerance", 18)),
            float(asset.get("key_gain", 8)),
        )
    elif mode == "soft_gray":
        extracted = keyed_background_alpha(
            raw,
            float(asset.get("key_tolerance", 2)),
            float(asset.get("key_gain", 12)),
        )
    elif mode == "clean_diff":
        if not background_dir:
            raise ValueError(f"{asset_id}: clean_diff requires --background-dir")
        background_path = resolve_slide_path(background_dir, background_pattern, slide)
        background_crop = crop_image(background_path, box, slide_width, slide_height)
        extracted = clean_difference(raw, background_crop)
    elif mode == "main":
        extracted = main_object(
            edge_alpha(raw, float(asset.get("edge_tolerance", 34))), padding
        )
    else:
        raise ValueError(f"{asset_id}: unsupported mode {mode}")

    alpha_before_trim = np.asarray(extracted.convert("RGBA"))[:, :, 3] > 8
    touches_border = bool(
        alpha_before_trim[0].any()
        or alpha_before_trim[-1].any()
        or alpha_before_trim[:, 0].any()
        or alpha_before_trim[:, -1].any()
    )
    if mode != "main":
        extracted = trim_alpha(extracted, padding)
    extracted = upscale_rgba(extracted, target_px)
    longest_edge = max(extracted.size)
    if longest_edge < min_px:
        raise ValueError(
            f"{asset_id}: longest edge {longest_edge}px is below minimum {min_px}px"
        )

    output_path = output_dir / f"{asset_id}.png"
    extracted.save(output_path)
    components = component_count(extracted)
    warnings = []
    if touches_border:
        warnings.append("edge_alpha_touches_border")
    if components > 12:
        warnings.append("many_disconnected_components_review_for_text_contamination")
    return {
        "id": asset_id,
        "base_id": asset.get("base_id"),
        "slide": slide,
        "box": box,
        "mode": mode,
        "source": source,
        "path": str(output_path),
        "width": extracted.width,
        "height": extracted.height,
        "longest_edge": longest_edge,
        "component_count": components,
        "warnings": warnings,
    }


def main() -> None:
    args = parse_args()
    spec_path = Path(args.spec).expanduser().resolve()
    reference_dir = Path(args.reference_dir).expanduser().resolve()
    background_dir = (
        Path(args.background_dir).expanduser().resolve()
        if args.background_dir
        else None
    )
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    slide_width = float(spec.get("slide_size", {}).get("width", 1280))
    slide_height = float(spec.get("slide_size", {}).get("height", 720))
    reference_pattern = str(
        spec.get("reference_pattern", "slide_{slide:02d}_full_imagegen.png")
    )
    background_pattern = str(
        spec.get("background_pattern", "slide_{slide:02d}_clean_bg.png")
    )

    raw_assets = spec.get("assets", [])
    if not raw_assets:
        raise SystemExit("Icon crop spec has no assets")
    assets = []
    for asset in raw_assets:
        modes = asset.get("modes")
        if modes:
            base_id = str(asset.get("id", ""))
            for mode in modes:
                variant = dict(asset)
                variant.pop("modes", None)
                variant["base_id"] = base_id
                variant["id"] = f"{base_id}__{mode}"
                variant["mode"] = mode
                assets.append(variant)
        else:
            assets.append(asset)
    ids = [str(asset.get("id", "")) for asset in assets]
    if any(not asset_id for asset_id in ids) or len(set(ids)) != len(ids):
        raise SystemExit("Every icon asset needs a unique non-empty id")

    manifest = []
    for asset in assets:
        result = extract_asset(
            asset,
            reference_dir,
            background_dir,
            reference_pattern,
            background_pattern,
            slide_width,
            slide_height,
            args.target_px,
            args.min_px,
            output_dir,
        )
        manifest.append(result)
        print(result["path"])

    manifest_path = output_dir / "icon_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "spec": str(spec_path),
                "reference_dir": str(reference_dir),
                "background_dir": str(background_dir) if background_dir else None,
                "target_px": args.target_px,
                "min_px": args.min_px,
                "assets": manifest,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    contact_sheet = output_dir / "icon_contact_sheet.png"
    build_contact_sheet(manifest, contact_sheet)
    print(manifest_path)
    print(contact_sheet)


if __name__ == "__main__":
    main()
