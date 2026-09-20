#!/usr/bin/env python3
"""Create full-size reference/render/diff diagnostics for a rendered deck."""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-dir", required=True)
    parser.add_argument("--render-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--reference-pattern", help="Example: slide_{slide:02d}_full.png")
    parser.add_argument("--render-pattern", help="Example: slide-{slide}.png")
    parser.add_argument("--slide-count", type=int)
    parser.add_argument("--diff-gain", type=int, default=4)
    return parser.parse_args()


def natural_key(path: Path) -> list[object]:
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", path.name)]


def image_files(directory: Path) -> list[Path]:
    ignored = ("contact", "montage", "diff", "triptych", "sheet")
    return sorted(
        [
            path
            for path in directory.iterdir()
            if path.is_file()
            and path.suffix.lower() in IMAGE_EXTENSIONS
            and not any(word in path.stem.lower() for word in ignored)
        ],
        key=natural_key,
    )


def pair_images(args: argparse.Namespace) -> list[tuple[Path, Path]]:
    reference_dir = Path(args.reference_dir).expanduser().resolve()
    render_dir = Path(args.render_dir).expanduser().resolve()
    if args.slide_count:
        if not args.reference_pattern or not args.render_pattern:
            raise SystemExit("--slide-count requires --reference-pattern and --render-pattern")
        pairs = []
        for slide in range(1, args.slide_count + 1):
            reference = reference_dir / args.reference_pattern.format(slide=slide)
            render = render_dir / args.render_pattern.format(slide=slide)
            if not reference.is_file() or not render.is_file():
                raise FileNotFoundError(f"Missing pair for slide {slide}: {reference} | {render}")
            pairs.append((reference, render))
        return pairs

    references = image_files(reference_dir)
    renders = image_files(render_dir)
    if len(references) != len(renders):
        raise SystemExit(
            f"Image count mismatch: {len(references)} references vs {len(renders)} renders. "
            "Use explicit patterns and --slide-count when filenames are ambiguous."
        )
    if not references:
        raise SystemExit("No slide images found")
    return list(zip(references, renders))


def fit_to_size(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    target_width, target_height = size
    scale = max(target_width / image.width, target_height / image.height)
    resized = image.resize(
        (round(image.width * scale), round(image.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = max(0, (resized.width - target_width) // 2)
    top = max(0, (resized.height - target_height) // 2)
    return resized.crop((left, top, left + target_width, top + target_height))


def grayscale(array: np.ndarray) -> np.ndarray:
    return array[..., 0] * 0.299 + array[..., 1] * 0.587 + array[..., 2] * 0.114


def global_ssim(first: np.ndarray, second: np.ndarray) -> float:
    first_gray = grayscale(first).astype(np.float64)
    second_gray = grayscale(second).astype(np.float64)
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    first_mean = first_gray.mean()
    second_mean = second_gray.mean()
    first_variance = first_gray.var()
    second_variance = second_gray.var()
    covariance = (
        (first_gray - first_mean) * (second_gray - second_mean)
    ).mean()
    return float(
        ((2 * first_mean * second_mean + c1) * (2 * covariance + c2))
        / (
            (first_mean**2 + second_mean**2 + c1)
            * (first_variance + second_variance + c2)
        )
    )


def edge_map(array: np.ndarray) -> np.ndarray:
    gray = grayscale(array).astype(np.float32) / 255.0
    dx = np.zeros_like(gray)
    dy = np.zeros_like(gray)
    dx[:, 1:] = np.abs(gray[:, 1:] - gray[:, :-1])
    dy[1:, :] = np.abs(gray[1:, :] - gray[:-1, :])
    return np.clip(np.sqrt(dx * dx + dy * dy) * 4.0, 0.0, 1.0)


def grid_hotspots(
    difference: np.ndarray, columns: int = 6, rows: int = 4
) -> list[dict[str, object]]:
    height, width, _ = difference.shape
    cells = []
    for row in range(rows):
        for column in range(columns):
            x0 = round(column * width / columns)
            x1 = round((column + 1) * width / columns)
            y0 = round(row * height / rows)
            y1 = round((row + 1) * height / rows)
            score = float(difference[y0:y1, x0:x1].mean())
            cells.append(
                {
                    "cell": f"r{row + 1}c{column + 1}",
                    "bbox": [x0, y0, x1, y1],
                    "mean_abs": round(score, 2),
                }
            )
    return sorted(cells, key=lambda item: item["mean_abs"], reverse=True)[:5]


def add_label(image: Image.Image, label: str, label_height: int = 36) -> Image.Image:
    output = Image.new("RGB", (image.width, image.height + label_height), "white")
    output.paste(image, (0, label_height))
    draw = ImageDraw.Draw(output)
    try:
        font = ImageFont.truetype("Arial.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    draw.text((12, 10), label, fill=(20, 30, 45), font=font)
    return output


def make_full_triptych(
    reference: Image.Image,
    render: Image.Image,
    difference: Image.Image,
    slide_number: int,
) -> Image.Image:
    parts = [
        add_label(reference, f"slide {slide_number:02d} approved reference"),
        add_label(render, f"slide {slide_number:02d} PPTX render"),
        add_label(difference, f"slide {slide_number:02d} amplified difference"),
    ]
    gutter = 16
    output = Image.new(
        "RGB",
        (sum(part.width for part in parts) + gutter * 2, max(part.height for part in parts)),
        (235, 238, 242),
    )
    x = 0
    for part in parts:
        output.paste(part, (x, 0))
        x += part.width + gutter
    return output


def review_priority(mean_abs: float, rmse: float, ssim: float, edge_mae: float) -> str:
    high = mean_abs > 24 or rmse > 48 or ssim < 0.72 or edge_mae > 0.18
    medium = mean_abs > 14 or rmse > 30 or ssim < 0.86 or edge_mae > 0.10
    return "high" if high else "medium" if medium else "low"


def build_montage(triptychs: list[Image.Image], output_path: Path) -> None:
    thumbnails = []
    for triptych in triptychs:
        target_width = 1440
        target_height = round(triptych.height * target_width / triptych.width)
        thumbnails.append(
            triptych.resize((target_width, target_height), Image.Resampling.LANCZOS)
        )
    gutter = 14
    output = Image.new(
        "RGB",
        (
            max(image.width for image in thumbnails),
            sum(image.height for image in thumbnails) + gutter * (len(thumbnails) - 1),
        ),
        (230, 233, 238),
    )
    y = 0
    for image in thumbnails:
        output.paste(image, (0, y))
        y += image.height + gutter
    output.save(output_path)


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    pairs = pair_images(args)
    results = []
    triptychs = []

    for index, (reference_path, render_path) in enumerate(pairs, start=1):
        reference = Image.open(reference_path).convert("RGB")
        render = Image.open(render_path).convert("RGB")
        reference_fit = fit_to_size(reference, render.size)
        first = np.asarray(reference_fit).astype(np.float32)
        second = np.asarray(render).astype(np.float32)
        absolute_difference = np.abs(first - second)
        mean_abs = float(absolute_difference.mean())
        rmse = float(np.sqrt(((first - second) ** 2).mean()))
        ssim = global_ssim(first, second)
        edge_mae = float(np.abs(edge_map(first) - edge_map(second)).mean())

        difference = ImageChops.difference(reference_fit, render)
        gain = max(1, args.diff_gain)
        difference = Image.eval(difference, lambda pixel: min(255, pixel * gain))
        difference_path = output_dir / f"slide_{index:02d}_amplified_diff.png"
        difference.save(difference_path)
        triptych = make_full_triptych(reference_fit, render, difference, index)
        triptych_path = output_dir / f"slide_{index:02d}_reference_render_diff.png"
        triptych.save(triptych_path)
        triptychs.append(triptych)

        results.append(
            {
                "slide": index,
                "reference": str(reference_path),
                "render": str(render_path),
                "review_priority": review_priority(mean_abs, rmse, ssim, edge_mae),
                "mean_abs": round(mean_abs, 2),
                "rmse": round(rmse, 2),
                "global_ssim": round(ssim, 4),
                "edge_mae": round(edge_mae, 4),
                "hotspots": grid_hotspots(absolute_difference),
                "triptych": str(triptych_path),
                "difference": str(difference_path),
            }
        )

    montage_path = output_dir / "visual_qa_montage.png"
    build_montage(triptychs, montage_path)
    report = {
        "note": "Pixel metrics and priority labels are diagnostic only. Full-size visual inspection decides acceptance.",
        "reference_dir": str(Path(args.reference_dir).expanduser().resolve()),
        "render_dir": str(Path(args.render_dir).expanduser().resolve()),
        "montage": str(montage_path),
        "slides": results,
    }
    json_path = output_dir / "visual_qa_report.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = [
        "Visual QA Diagnostic Report",
        "Pixel metrics and priority labels are diagnostic only; inspect every full-size triptych.",
        f"montage: {montage_path}",
        "",
        "slide | priority | mean_abs | rmse | global_ssim | edge_mae | top hotspots",
        "---:|---|---:|---:|---:|---:|---",
    ]
    for row in results:
        hotspots = ", ".join(
            f"{item['cell']}={item['mean_abs']}" for item in row["hotspots"][:3]
        )
        lines.append(
            f"{row['slide']:02d} | {row['review_priority']} | {row['mean_abs']} | "
            f"{row['rmse']} | {row['global_ssim']} | {row['edge_mae']} | {hotspots}"
        )
    text_path = output_dir / "visual_qa_report.txt"
    text_path.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(json_path)


if __name__ == "__main__":
    main()
