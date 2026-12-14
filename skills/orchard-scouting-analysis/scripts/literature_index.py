#!/usr/bin/env python3
"""Validate and append entries in the local orchard literature CSV."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path


FIELDS = (
    "stage",
    "priority",
    "type",
    "year",
    "title",
    "venue",
    "doi",
    "url",
    "note",
)
PRIORITIES = ("A", "B", "C")


def normalize_doi(value: str) -> str:
    value = value.strip().lower()
    for prefix in (
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
        "doi:",
    ):
        if value.startswith(prefix):
            return value[len(prefix) :].strip()
    return value


def literature_path(repo: str) -> Path:
    return Path(repo).expanduser().resolve() / "data" / "literature.csv"


def read_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(f"未找到文献索引：{path}")
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(
                f"CSV 表头不符合预期：{reader.fieldnames}；应为 {list(FIELDS)}"
            )
        return list(reader)


def validate_rows(rows: list[dict[str, str]], path: Path) -> dict:
    errors = []
    dois = Counter()
    for line_number, row in enumerate(rows, start=2):
        if not row["title"].strip():
            errors.append(f"{path}:{line_number} 缺少 title")
        if not row["year"].strip().isdigit():
            errors.append(f"{path}:{line_number} year 必须是四位数字")
        if row["priority"] not in PRIORITIES:
            errors.append(f"{path}:{line_number} priority 必须是 A/B/C")
        doi = normalize_doi(row["doi"])
        if doi:
            dois[doi] += 1
        if not doi and not row["url"].strip():
            errors.append(f"{path}:{line_number} 缺少 DOI 和 URL")
    duplicates = sorted(doi for doi, count in dois.items() if count > 1)
    if duplicates:
        errors.append(f"重复 DOI：{', '.join(duplicates)}")
    return {
        "rows": len(rows),
        "errors": errors,
        "duplicate_dois": duplicates,
    }


def write_atomic(path: Path, rows: list[dict[str, str]]) -> None:
    temporary = path.with_name(f".{path.name}.tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def command_check(args: argparse.Namespace) -> int:
    path = literature_path(args.repo)
    rows = read_rows(path)
    report = validate_rows(rows, path)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if not report["errors"] else 1


def command_add(args: argparse.Namespace) -> int:
    path = literature_path(args.repo)
    rows = read_rows(path)
    initial = validate_rows(rows, path)
    if initial["errors"]:
        raise ValueError("现有文献索引未通过校验：" + "; ".join(initial["errors"]))

    doi = normalize_doi(args.doi)
    if doi and any(normalize_doi(row["doi"]) == doi for row in rows):
        raise ValueError(f"DOI 已存在，未重复添加：{doi}")

    url = args.url.strip()
    if not url and doi:
        url = f"https://doi.org/{doi}"
    if not doi and not url:
        raise ValueError("必须提供 DOI 或 URL。")

    row = {
        "stage": args.stage,
        "priority": args.priority,
        "type": args.type,
        "year": str(args.year),
        "title": args.title.strip(),
        "venue": args.venue.strip(),
        "doi": doi,
        "url": url,
        "note": args.note.strip(),
    }
    rows.append(row)
    write_atomic(path, rows)
    report = validate_rows(read_rows(path), path)
    if report["errors"]:
        raise ValueError("写入后校验失败：" + "; ".join(report["errors"]))
    print(json.dumps({"saved": str(path), **report}, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="维护本地果园机器人文献索引。")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="校验本地文献 CSV")
    check_parser.add_argument("--repo", required=True)
    check_parser.set_defaults(handler=command_check)

    add_parser = subparsers.add_parser("add", help="追加一条已核对的文献")
    add_parser.add_argument("--repo", required=True)
    add_parser.add_argument("--stage", required=True)
    add_parser.add_argument("--priority", choices=PRIORITIES, default="B")
    add_parser.add_argument("--type", required=True)
    add_parser.add_argument("--year", type=int, required=True)
    add_parser.add_argument("--title", required=True)
    add_parser.add_argument("--venue", default="")
    add_parser.add_argument("--doi", default="")
    add_parser.add_argument("--url", default="")
    add_parser.add_argument("--note", default="")
    add_parser.set_defaults(handler=command_add)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.handler(args)
    except (OSError, ValueError, FileNotFoundError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
