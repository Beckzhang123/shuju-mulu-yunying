#!/usr/bin/env python3
"""Create deterministic source/render comparison artifacts without assigning a fidelity score."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageStat
except ImportError as exc:  # pragma: no cover - exercised by preflight
    raise SystemExit(
        "Missing dependency. Install requirements.txt in an isolated environment: " + str(exc)
    )


def normalized_rmse(difference: Image.Image) -> float:
    rms = ImageStat.Stat(difference).rms
    return math.sqrt(sum(value * value for value in rms) / max(1, len(rms))) / 255.0


def normalized_mae(difference: Image.Image) -> float:
    means = ImageStat.Stat(difference).mean
    return sum(means) / max(1, len(means)) / 255.0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--render", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--prefix", default="comparison")
    parser.add_argument("--aspect-tolerance", type=float, default=0.005)
    parser.add_argument("--allow-aspect-mismatch", action="store_true")
    parser.add_argument("--max-rmse", type=float, help="Optional mechanical threshold; visual review still required")
    args = parser.parse_args()

    source = Image.open(args.source).convert("RGB")
    render = Image.open(args.render).convert("RGB")
    source_ranges = [high - low for low, high in source.getextrema()]
    source_entropy = source.convert("L").entropy()
    if source_entropy < 0.10 and max(source_ranges) < 4:
        raise SystemExit(
            f"Source image is blank or nearly uniform; comparison would be invalid: {Path(args.source).resolve()}"
        )
    source_ratio = source.width / source.height
    render_ratio = render.width / render.height
    aspect_error = abs(source_ratio - render_ratio) / source_ratio
    if aspect_error > args.aspect_tolerance and not args.allow_aspect_mismatch:
        raise SystemExit(
            f"Aspect ratios differ by {aspect_error:.4%}; fix the canvas or pass --allow-aspect-mismatch."
        )

    scaled = source.resize(render.size, Image.Resampling.LANCZOS)
    difference = ImageChops.difference(scaled, render)
    overlay = Image.blend(scaled, render, 0.5)
    amplified = ImageEnhance.Contrast(difference).enhance(4.0)
    source_edges = scaled.convert("L").filter(ImageFilter.FIND_EDGES)
    render_edges = render.convert("L").filter(ImageFilter.FIND_EDGES)
    edge_difference = ImageChops.difference(source_edges, render_edges)

    gap = 16
    side_by_side = Image.new("RGB", (scaled.width * 2 + gap, scaled.height), "white")
    side_by_side.paste(scaled, (0, 0))
    side_by_side.paste(render, (scaled.width + gap, 0))

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "source_scaled": output_dir / f"{args.prefix}-source.png",
        "overlay": output_dir / f"{args.prefix}-overlay.png",
        "difference": output_dir / f"{args.prefix}-difference.png",
        "edge_difference": output_dir / f"{args.prefix}-edge-difference.png",
        "side_by_side": output_dir / f"{args.prefix}-side-by-side.png",
        "metrics": output_dir / f"{args.prefix}-metrics.json",
    }
    scaled.save(paths["source_scaled"])
    overlay.save(paths["overlay"])
    amplified.save(paths["difference"])
    edge_difference.save(paths["edge_difference"])
    side_by_side.save(paths["side_by_side"])

    metrics = {
        "source": str(Path(args.source).resolve()),
        "render": str(Path(args.render).resolve()),
        "comparison_size": list(render.size),
        "source_entropy": source_entropy,
        "source_channel_ranges": source_ranges,
        "aspect_error": aspect_error,
        "normalized_rmse": normalized_rmse(difference),
        "normalized_mae": normalized_mae(difference),
        "edge_rmse": normalized_rmse(edge_difference.convert("RGB")),
        "interpretation": "Metrics are diagnostics, not a fidelity percentage. Inspect overlay and side-by-side images.",
        "outputs": {key: str(value.resolve()) for key, value in paths.items() if key != "metrics"},
    }
    paths["metrics"].write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    if args.max_rmse is not None and metrics["normalized_rmse"] > args.max_rmse:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
