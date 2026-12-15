#!/usr/bin/env python3
"""Audit and analyze the 168-image MinneApple bounding-box subset.

This script implements the data preprocessing, exploratory analysis, size
stratification, uncertainty summary, and table/JSON export steps specified by
``skills/orchard-scouting-analysis/SKILL.md`` and its data-analysis reference.

Usage (from the repository root):
    python analysis/analyze_minneapple.py
    python analysis/analyze_minneapple.py --bootstrap 10000 --seed 20261215

The script uses only the Python standard library so the analysis is portable and
reproducible without installing dependencies.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable


IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720
DEFAULT_BOOTSTRAP = 10_000
DEFAULT_SEED = 20261215
SHANGHAI_TZ = timezone(timedelta(hours=8))


def linear_quantile(values: list[float], probability: float) -> float:
    """Return a linearly interpolated quantile (R-7 / NumPy default)."""
    if not values:
        raise ValueError("Cannot compute a quantile of an empty sequence")
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    position = (len(ordered) - 1) * probability
    lower_index = math.floor(position)
    upper_index = math.ceil(position)
    if lower_index == upper_index:
        return float(ordered[lower_index])
    fraction = position - lower_index
    return float(
        ordered[lower_index]
        + (ordered[upper_index] - ordered[lower_index]) * fraction
    )


def describe(values: list[float]) -> dict[str, float | int]:
    """Summarize a numeric sample with location, spread, and quantiles."""
    if not values:
        raise ValueError("Cannot describe an empty sequence")
    numeric = [float(value) for value in values]
    return {
        "n": len(numeric),
        "min": min(numeric),
        "p05": linear_quantile(numeric, 0.05),
        "p25": linear_quantile(numeric, 0.25),
        "median": linear_quantile(numeric, 0.50),
        "mean": statistics.fmean(numeric),
        "p75": linear_quantile(numeric, 0.75),
        "p95": linear_quantile(numeric, 0.95),
        "p99": linear_quantile(numeric, 0.99),
        "max": max(numeric),
        "std_sample": statistics.stdev(numeric) if len(numeric) > 1 else 0.0,
    }


def percentile_interval(values: list[float], low: float = 0.025, high: float = 0.975) -> tuple[float, float]:
    return linear_quantile(values, low), linear_quantile(values, high)


def bootstrap_mean_ci(
    values: list[float], iterations: int, seed: int, low: float = 0.025, high: float = 0.975
) -> tuple[float, float]:
    """Deterministic non-parametric bootstrap CI for the sample mean."""
    if not values or iterations <= 0:
        return (math.nan, math.nan)
    rng = random.Random(seed)
    n = len(values)
    means = [statistics.fmean(rng.choices(values, k=n)) for _ in range(iterations)]
    return percentile_interval(means, low, high)


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    mean_x = statistics.fmean(xs)
    mean_y = statistics.fmean(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = math.sqrt(
        sum((x - mean_x) ** 2 for x in xs) * sum((y - mean_y) ** 2 for y in ys)
    )
    return None if denominator == 0 else numerator / denominator


def average_ranks(values: list[float]) -> list[float]:
    """Return 1-based average ranks, handling ties correctly."""
    order = sorted(range(len(values)), key=lambda index: values[index])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        average_rank = (start + end) / 2.0 + 1.0
        for position in range(start, end + 1):
            ranks[order[position]] = average_rank
        start = end + 1
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float | None:
    return pearson(average_ranks(xs), average_ranks(ys))


def make_histogram(values: Iterable[float], boundaries: list[float]) -> list[dict[str, Any]]:
    """Build half-open histogram bins [low, high) over the given values."""
    bins = []
    values_list = [float(v) for v in values]
    total = len(values_list)
    for index in range(len(boundaries) - 1):
        low = boundaries[index]
        high = boundaries[index + 1]
        count = sum(low <= value < high for value in values_list)
        bins.append(
            {
                "label": f"{int(low)}–{int(high - 1)}",
                "low_inclusive": low,
                "high_exclusive": high,
                "count": count,
                "share": (count / total) if total else 0.0,
            }
        )
    return bins


def image_count_histogram(counts: list[int]) -> list[dict[str, Any]]:
    """Build fixed 10-image-count bins starting from 1."""
    bins = []
    total = len(counts)
    for low in range(1, 131, 10):
        high = low + 10
        count = sum(low <= value < high for value in counts)
        bins.append(
            {
                "label": f"{low}–{high - 1}",
                "low_inclusive": low,
                "high_exclusive": high,
                "count": count,
                "share": (count / total) if total else 0.0,
            }
        )
    return bins


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def parse_boxes(
    input_path: Path, image_width: int, image_height: int
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Parse and audit the CSV-like `image,ymin,xmin,ymax,xmax` file."""
    raw_bytes = input_path.read_bytes()
    text = raw_bytes.decode("utf-8-sig")
    lines = text.splitlines()
    boxes: list[dict[str, Any]] = []
    invalid_rows: list[dict[str, Any]] = []
    blank_lines = 0
    seen: set[tuple[str, int, int, int, int]] = set()
    duplicate_rows = 0
    out_of_bounds = 0
    invalid_size = 0

    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line:
            blank_lines += 1
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 5 or not parts[0]:
            invalid_rows.append({"line": line_number, "reason": "expected_5_fields", "raw": raw_line})
            continue
        image_name = parts[0]
        try:
            ymin, xmin, ymax, xmax = (int(value) for value in parts[1:])
        except ValueError:
            invalid_rows.append({"line": line_number, "reason": "non_integer_coordinate", "raw": raw_line})
            continue

        key = (image_name, ymin, xmin, ymax, xmax)
        if key in seen:
            duplicate_rows += 1
            invalid_rows.append({"line": line_number, "reason": "duplicate_box", "raw": raw_line})
            continue
        seen.add(key)

        width = xmax - xmin
        height = ymax - ymin
        if width <= 0 or height <= 0:
            invalid_size += 1
            invalid_rows.append({"line": line_number, "reason": "non_positive_width_or_height", "raw": raw_line})
            continue

        if not (0 <= xmin < xmax <= image_width and 0 <= ymin < ymax <= image_height):
            out_of_bounds += 1
            invalid_rows.append({"line": line_number, "reason": "out_of_bounds", "raw": raw_line})
            continue

        boxes.append(
            {
                "image": image_name,
                "ymin": ymin,
                "xmin": xmin,
                "ymax": ymax,
                "xmax": xmax,
                "width": width,
                "height": height,
                "area": width * height,
            }
        )

    quality = {
        "input_file": input_path.name,
        "input_bytes": len(raw_bytes),
        "input_sha256": hashlib.sha256(raw_bytes).hexdigest().upper(),
        "non_empty_lines": len(lines) - blank_lines,
        "blank_lines": blank_lines,
        "valid_boxes": len(boxes),
        "unique_images": len({box["image"] for box in boxes}),
        "duplicate_boxes_excluded": duplicate_rows,
        "out_of_bounds_excluded": out_of_bounds,
        "invalid_size_excluded": invalid_size,
        "other_invalid_rows": len([
            row for row in invalid_rows
            if row["reason"] not in {"duplicate_box", "out_of_bounds", "non_positive_width_or_height"}
        ]),
        "total_excluded_rows": len(invalid_rows),
    }
    return boxes, {"quality": quality, "invalid_rows": invalid_rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "minneapple_gt.txt",
        help="Path to the MinneApple boundary-box text file.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory for results.json, results-data.js, and tables/.",
    )
    parser.add_argument("--image-width", type=int, default=IMAGE_WIDTH)
    parser.add_argument("--image-height", type=int, default=IMAGE_HEIGHT)
    parser.add_argument("--bootstrap", type=int, default=DEFAULT_BOOTSTRAP)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    tables_dir = out_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    boxes, audit = parse_boxes(input_path, args.image_width, args.image_height)
    invalid_rows = audit["invalid_rows"]
    quality = audit["quality"]
    if not boxes:
        raise ValueError("No valid bounding boxes were found in the input file")

    write_csv(
        tables_dir / "filtered_rows.csv",
        ["line", "reason", "raw"],
        invalid_rows,
    )

    widths = [box["width"] for box in boxes]
    heights = [box["height"] for box in boxes]
    areas = [box["area"] for box in boxes]
    image_pixel_count = args.image_width * args.image_height

    boxes_by_image: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for box in boxes:
        boxes_by_image[box["image"]].append(box)

    per_image: list[dict[str, Any]] = []
    for image_name in sorted(boxes_by_image):
        image_boxes = boxes_by_image[image_name]
        image_areas = [box["area"] for box in image_boxes]
        per_image.append(
            {
                "image": image_name,
                "count": len(image_boxes),
                "mean_area": statistics.fmean(image_areas),
                "median_area": statistics.median(image_areas),
                "min_area": min(image_areas),
                "max_area": max(image_areas),
            }
        )

    counts = [item["count"] for item in per_image]
    ci_low, ci_high = bootstrap_mean_ci(counts, args.bootstrap, args.seed)

    instances_summary = describe(counts)
    instances_summary["ci95_low"] = ci_low
    instances_summary["ci95_high"] = ci_high
    instances_summary["bootstrap_iterations"] = args.bootstrap
    instances_summary["bootstrap_seed"] = args.seed

    width_summary = describe(widths)
    height_summary = describe(heights)
    area_summary = describe(areas)
    mean_area_ratio = statistics.fmean(areas) / image_pixel_count

    small_threshold = 32 * 32
    medium_threshold = 96 * 96
    size_classes = [
        {
            "key": "small",
            "label": "小目标",
            "criterion": "area < 1024 px²（32×32）",
            "low_inclusive": 0,
            "high_exclusive": small_threshold,
            "count": sum(area < small_threshold for area in areas),
        },
        {
            "key": "medium",
            "label": "中等目标",
            "criterion": "1024 ≤ area < 9216 px²（32×32 至 96×96）",
            "low_inclusive": small_threshold,
            "high_exclusive": medium_threshold,
            "count": sum(small_threshold <= area < medium_threshold for area in areas),
        },
        {
            "key": "large",
            "label": "大目标",
            "criterion": "area ≥ 9216 px²（96×96）",
            "low_inclusive": medium_threshold,
            "high_exclusive": None,
            "count": sum(area >= medium_threshold for area in areas),
        },
    ]
    for item in size_classes:
        item["share"] = item["count"] / len(areas)

    area_thresholds = []
    for threshold, label in ((1600, "40×40 px"), (2500, "50×50 px")):
        below_count = sum(area < threshold for area in areas)
        area_thresholds.append(
            {
                "threshold_area": threshold,
                "label": label,
                "below_count": below_count,
                "below_share": below_count / len(areas),
                "at_or_above_count": len(areas) - below_count,
                "at_or_above_share": (len(areas) - below_count) / len(areas),
            }
        )

    area_filter_curve = []
    for threshold in range(0, 5001, 50):
        kept_count = sum(area >= threshold for area in areas)
        area_filter_curve.append(
            {
                "threshold_area": threshold,
                "kept_count": kept_count,
                "kept_share": kept_count / len(areas),
                "removed_count": len(areas) - kept_count,
                "removed_share": (len(areas) - kept_count) / len(areas),
            }
        )
    instance_histogram = image_count_histogram(counts)
    width_histogram = make_histogram(widths, [0, 10, 20, 30, 40, 50, 60, 70, 80])
    height_histogram = make_histogram(heights, [0, 10, 20, 30, 40, 50, 60, 70])
    area_histogram = make_histogram(
        areas, [0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
    )

    # Image-level density vs. average fruit box size: descriptive exploration.
    density_sorted = sorted(per_image, key=lambda item: (item["count"], item["image"]))
    density_groups = []
    group_labels = ("低密度组（前 1/3）", "中密度组（中 1/3）", "高密度组（后 1/3）")
    total_images = len(density_sorted)
    for group_index, label in enumerate(group_labels):
        start = group_index * total_images // 3
        end = (group_index + 1) * total_images // 3
        group = density_sorted[start:end]
        group_counts = [item["count"] for item in group]
        group_mean_areas = [item["mean_area"] for item in group]
        pooled_areas = [
            box["area"]
            for item in group
            for box in boxes_by_image[item["image"]]
        ]
        density_groups.append(
            {
                "label": label,
                "n_images": len(group),
                "count_min": min(group_counts) if group_counts else 0,
                "count_max": max(group_counts) if group_counts else 0,
                "count_mean": statistics.fmean(group_counts) if group_counts else 0.0,
                "mean_of_image_mean_area": statistics.fmean(group_mean_areas) if group_mean_areas else 0.0,
                "median_of_image_mean_area": statistics.median(group_mean_areas) if group_mean_areas else 0.0,
                "pooled_box_mean_area": statistics.fmean(pooled_areas) if pooled_areas else 0.0,
            }
        )

    image_mean_areas = [item["mean_area"] for item in per_image]
    image_median_areas = [item["median_area"] for item in per_image]
    density_analysis = {
        "unit_of_observation": "一张图像",
        "n_images": len(per_image),
        "pearson_count_vs_mean_area": pearson(counts, image_mean_areas),
        "spearman_count_vs_mean_area": spearman(counts, image_mean_areas),
        "pearson_count_vs_median_area": pearson(counts, image_median_areas),
        "spearman_count_vs_median_area": spearman(counts, image_median_areas),
        "groups": density_groups,
        "note": "相关性仅描述该 168 图子集内的图像级关联，不表示因果，也不能外推到 MinneApple 全量数据。",
    }

    top_images = sorted(per_image, key=lambda item: (-item["count"], item["image"]))[:10]

    generated_at = datetime.now(SHANGHAI_TZ).replace(microsecond=0).isoformat()
    report = {
        "meta": {
            "title": "MinneApple 168 图边界框子集数据审计与可视化",
            "project": "AI4S 工作流与数据分析项目",
            "generated_at": generated_at,
            "script": "analysis/analyze_minneapple.py",
            "skill": "skills/orchard-scouting-analysis/SKILL.md",
            "image_width": args.image_width,
            "image_height": args.image_height,
            "datasets": {
                "name": "MinneApple",
                "subset": "由第三方仓库从实例掩膜导出的 168 张图像边界框子集",
                "source_repository": "https://github.com/Sabro98/MinneApple_Detection",
                "source_commit": "459455e4d4e96c225d6def2e26dc672110c4b86d",
                "source_file": "Locations/gt.txt",
                "source_file_in_repo": "analysis/data/minneapple_gt.txt",
                "coordinate_order": "image,ymin,xmin,ymax,xmax",
                "span_definition": "width = xmax - xmin; height = ymax - ymin; area = width * height",
            },
            "paper": {
                "citation": "Häni, N., Roy, P., & Isler, V. (2020). MinneApple: A Benchmark Dataset for Apple Detection and Segmentation. IEEE Robotics and Automation Letters, 5(2), 852–858.",
                "doi": "10.1109/LRA.2020.2965061",
                "arxiv": "1909.06441",
                "official_code": "https://github.com/nicolaihaeni/MinneApple",
                "reported_full_dataset": {
                    "images": 1000,
                    "split": "670 train / 331 test",
                    "annotated_instances": "超过 41,000（论文表格为 41,325）",
                    "instances_per_image": "1–120",
                    "mean_instances_per_image": 41.2,
                    "resolution": "1280×720",
                    "reported_typical_object_size": "约 40×40 像素，约占原图 0.17%",
                },
            },
            "limitations": [
                "这是 168 张图像的社区导出子集，不是论文全量 1000 张图像或完整 331 张测试集。",
                "边界框由掩膜像素值导出，框跨度采用 xmax-xmin、ymax-ymin；与论文预测框评价口径不完全相同。",
                "未包含原始 RGB 图像，不能开展外观、遮挡、光照或检测模型性能评价。",
                "论文报告的均值、范围和目标占比只作为背景参照，不能与子集统计做同口径精确比较。",
                "统计关系为描述性结果，不构成因果结论或跨果园、跨品种、跨季节泛化结论。",
            ],
        },
        "quality": quality,
        "summary": {
            "instances_per_image": instances_summary,
            "width_px": width_summary,
            "height_px": height_summary,
            "area_px2": area_summary,
            "mean_area_ratio_of_image": mean_area_ratio,
            "mean_area_percent_of_image": mean_area_ratio * 100.0,
        },
        "size_classes": size_classes,
        "area_filter_curve": area_filter_curve,
        "area_values_sorted": sorted(areas),
        "area_thresholds": area_thresholds,
        "histograms": {
            "instances": {
                "title": "每图实例数",
                "x_unit": "个 / 图像",
                "y_unit": "图像数",
                "bins": instance_histogram,
            },
            "width_px": {
                "title": "边界框宽度",
                "x_unit": "像素",
                "y_unit": "框数",
                "bins": width_histogram,
            },
            "height_px": {
                "title": "边界框高度",
                "x_unit": "像素",
                "y_unit": "框数",
                "bins": height_histogram,
            },
            "area_px2": {
                "title": "边界框面积",
                "x_unit": "像素²",
                "y_unit": "框数",
                "bins": area_histogram,
            },
        },
        "top_images": top_images,
        "per_image": per_image,
        "density_analysis": density_analysis,
    }

    (out_dir / "results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (out_dir / "results-data.js").write_text(
        "window.ORCHARD_RESULTS = "
        + json.dumps(report, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
        newline="\n",
    )

    write_csv(
        tables_dir / "box_metrics.csv",
        ["image", "ymin", "xmin", "ymax", "xmax", "width", "height", "area"],
        boxes,
    )
    write_csv(
        tables_dir / "image_summary.csv",
        ["image", "count", "mean_area", "median_area", "min_area", "max_area"],
        per_image,
    )
    metric_rows: list[dict[str, Any]] = []
    for metric_name, summary in (
        ("instances_per_image", instances_summary),
        ("width_px", width_summary),
        ("height_px", height_summary),
        ("area_px2", area_summary),
    ):
        metric_rows.append({"metric": metric_name, **summary})
    metric_fields = ["metric", "n", "min", "p05", "p25", "median", "mean", "p75", "p95", "p99", "max", "std_sample", "ci95_low", "ci95_high", "bootstrap_iterations", "bootstrap_seed"]
    write_csv(tables_dir / "metric_summary.csv", metric_fields, metric_rows)

    histogram_rows: list[dict[str, Any]] = []
    for metric_name, histogram in report["histograms"].items():
        for bin_item in histogram["bins"]:
            histogram_rows.append(
                {
                    "metric": metric_name,
                    "label": bin_item["label"],
                    "low_inclusive": bin_item["low_inclusive"],
                    "high_exclusive": bin_item["high_exclusive"],
                    "count": bin_item["count"],
                    "share": bin_item["share"],
                }
            )
    write_csv(
        tables_dir / "histogram_data.csv",
        ["metric", "label", "low_inclusive", "high_exclusive", "count", "share"],
        histogram_rows,
    )
    write_csv(
        tables_dir / "size_classes.csv",
        ["key", "label", "criterion", "low_inclusive", "high_exclusive", "count", "share"],
        size_classes,
    )
    write_csv(
        tables_dir / "density_groups.csv",
        ["label", "n_images", "count_min", "count_max", "count_mean", "mean_of_image_mean_area", "median_of_image_mean_area", "pooled_box_mean_area"],
        density_groups,
    )

    print(f"Analyzed {len(boxes)} boxes across {len(per_image)} images.")
    print(f"Instances/image: mean={instances_summary['mean']:.3f}, median={instances_summary['median']:.1f}, range={instances_summary['min']:.0f}-{instances_summary['max']:.0f}")
    print(f"Box area: median={area_summary['median']:.1f} px^2, mean={area_summary['mean']:.1f} px^2, mean image share={mean_area_ratio*100:.4f}%")
    print(f"Outputs written to: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
