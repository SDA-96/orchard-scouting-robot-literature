#!/usr/bin/env python3
"""Initialize and maintain a small, dependency-free research record."""

from __future__ import annotations

import argparse
import json
import secrets
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


SCHEMA_VERSION = 1
EVENT_TYPES = (
    "hypothesis",
    "experiment",
    "result",
    "decision",
    "literature",
    "data",
    "meeting",
    "next-step",
    "note",
)
STATUSES = (
    "open",
    "running",
    "completed",
    "failed",
    "inconclusive",
    "superseded",
    "archived",
)
TYPE_FOLDERS = {
    "experiment": "experiments",
    "decision": "decisions",
    "literature": "literature",
    "data": "data",
}


def now_local() -> datetime:
    return datetime.now().astimezone()


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    temporary.replace(path)


def resolve_root(project_dir: Path, root_name: str) -> Path:
    project_dir = project_dir.expanduser().resolve()
    root = (project_dir / root_name).resolve()
    if root == project_dir or project_dir not in root.parents:
        raise ValueError("研究记录目录必须位于项目目录内部。")
    return root


def manifest_path(root: Path) -> Path:
    return root / "research.json"


def events_path(root: Path) -> Path:
    return root / "research-log.jsonl"


def require_manifest(root: Path) -> dict[str, Any]:
    path = manifest_path(root)
    if not path.is_file():
        raise FileNotFoundError(
            f"未找到 {path}。请先运行 init 初始化研究记录。"
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_events(root: Path) -> list[dict[str, Any]]:
    path = events_path(root)
    if not path.is_file():
        return []
    events = []
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number} 不是有效 JSON: {exc}") from exc
        if event.get("schema_version") != SCHEMA_VERSION:
            raise ValueError(f"{path}:{line_number} 的 schema_version 不受支持。")
        events.append(event)
    return events


def render_index(root: Path) -> Path:
    manifest = require_manifest(root)
    events = load_events(root)
    counts = Counter(event["type"] for event in events)
    statuses = Counter(event["status"] for event in events)
    updated = now_local().isoformat(timespec="seconds")

    lines = [
        f"# {manifest['title']}：研究记录",
        "",
        f"- 项目目录：`{manifest['project_dir']}`",
        f"- 记录目录：`{manifest['root_name']}`",
        f"- 最近更新：`{updated}`",
        f"- 记录总数：**{len(events)}**",
        "",
        "## 记录类型统计",
        "",
        "| 类型 | 数量 |",
        "|---|---:|",
    ]
    for event_type in EVENT_TYPES:
        lines.append(f"| `{event_type}` | {counts.get(event_type, 0)} |")

    lines.extend(
        [
            "",
            "## 状态统计",
            "",
            "| 状态 | 数量 |",
            "|---|---:|",
        ]
    )
    for status in STATUSES:
        lines.append(f"| `{status}` | {statuses.get(status, 0)} |")

    lines.extend(
        [
            "",
            "## 时间线",
            "",
            "| 时间 | 类型 | 标题 | 状态 | 记录 |",
            "|---|---|---|---|---|",
        ]
    )
    if not events:
        lines.append("| - | - | 暂无记录 | - | - |")
    for event in reversed(events):
        markdown = event.get("markdown", "")
        title = str(event["title"]).replace("|", "\\|")
        lines.append(
            f"| `{event['created_at']}` | `{event['type']}` | {title} | "
            f"`{event['status']}` | [{markdown}]({markdown}) |"
        )

    lines.extend(
        [
            "",
            "## 使用原则",
            "",
            "- `research-log.jsonl` 是结构化事件源，不要手工重排或删除旧记录。",
            "- 结论、决定或实验状态变化时追加新记录；需要撤销时使用 `superseded`。",
            "- 结果必须指向实际文件、图表底表、代码版本或外部来源。",
            "- 无证据内容标记为 `open`、`inconclusive` 或 `next-step`。",
        ]
    )
    index_path = root / "INDEX.md"
    atomic_write(index_path, "\n".join(lines) + "\n")
    return index_path


def command_init(args: argparse.Namespace) -> int:
    project_dir = Path(args.project_dir).expanduser().resolve()
    project_dir.mkdir(parents=True, exist_ok=True)
    root = resolve_root(project_dir, args.root_name)
    if manifest_path(root).exists():
        raise FileExistsError(f"研究记录已存在：{root}")

    root.mkdir(parents=True, exist_ok=True)
    for folder in ("experiments", "decisions", "literature", "data", "notes"):
        (root / folder).mkdir(exist_ok=True)
    events_path(root).touch(exist_ok=True)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "title": args.title,
        "project_dir": str(project_dir),
        "root_name": args.root_name,
        "created_at": now_local().isoformat(timespec="seconds"),
    }
    atomic_write(
        manifest_path(root),
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
    )
    index_path = render_index(root)
    print(
        json.dumps(
            {
                "root": str(root),
                "manifest": str(manifest_path(root)),
                "index": str(index_path),
            },
            ensure_ascii=False,
        )
    )
    return 0


def command_add(args: argparse.Namespace) -> int:
    project_dir = Path(args.project_dir).expanduser().resolve()
    root = resolve_root(project_dir, args.root_name)
    manifest = require_manifest(root)

    created = now_local()
    event_id = f"R-{created.strftime('%Y%m%dT%H%M%S')}-{secrets.token_hex(2)}"
    event_type = args.type
    folder = TYPE_FOLDERS.get(event_type, "notes")
    record_path = (
        root
        / folder
        / f"{created.strftime('%Y%m%dT%H%M%S')}-{event_id[-4:]}.md"
    )
    relative_record = record_path.relative_to(root).as_posix()

    event = {
        "schema_version": SCHEMA_VERSION,
        "id": event_id,
        "created_at": created.isoformat(timespec="seconds"),
        "type": event_type,
        "title": args.title,
        "status": args.status,
        "summary": args.summary,
        "tags": args.tag,
        "artifacts": args.artifact,
        "links": args.link,
        "markdown": relative_record,
    }

    record_lines = [
        f"# {args.title}",
        "",
        f"- 记录 ID：`{event_id}`",
        f"- 时间：`{event['created_at']}`",
        f"- 类型：`{event_type}`",
        f"- 状态：`{args.status}`",
        f"- 标签：{', '.join(args.tag) if args.tag else '无'}",
        "",
        "## 摘要",
        "",
        args.summary,
        "",
        "## 产物",
        "",
    ]
    record_lines.extend(
        [f"- `{artifact}`" for artifact in args.artifact] or ["- 无"]
    )
    record_lines.extend(["", "## 关联链接", ""])
    record_lines.extend([f"- {link}" for link in args.link] or ["- 无"])
    record_lines.extend(
        [
            "",
            "## 证据与限制",
            "",
            "- 支撑证据：",
            "- 尚未验证：",
            "- 下一步：",
            "",
            "> 本模板中的证据与限制应在后续记录中补充；不得以空白模板代替研究结论。",
        ]
    )

    atomic_write(record_path, "\n".join(record_lines) + "\n")
    with events_path(root).open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        handle.flush()

    index_path = render_index(root)
    print(
        json.dumps(
            {
                "id": event_id,
                "record": str(record_path),
                "index": str(index_path),
                "project": manifest["title"],
            },
            ensure_ascii=False,
        )
    )
    return 0


def command_render(args: argparse.Namespace) -> int:
    project_dir = Path(args.project_dir).expanduser().resolve()
    root = resolve_root(project_dir, args.root_name)
    index_path = render_index(root)
    print(json.dumps({"index": str(index_path)}, ensure_ascii=False))
    return 0


def command_status(args: argparse.Namespace) -> int:
    project_dir = Path(args.project_dir).expanduser().resolve()
    root = resolve_root(project_dir, args.root_name)
    manifest = require_manifest(root)
    events = load_events(root)
    print(
        json.dumps(
            {
                "title": manifest["title"],
                "root": str(root),
                "events": len(events),
                "types": dict(Counter(event["type"] for event in events)),
                "statuses": dict(Counter(event["status"] for event in events)),
            },
            ensure_ascii=False,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="初始化、追加和汇总果园巡天机器人研究记录。"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="初始化研究记录目录")
    init_parser.add_argument("--project-dir", default=".")
    init_parser.add_argument("--root-name", default="research")
    init_parser.add_argument("--title", required=True)
    init_parser.set_defaults(handler=command_init)

    add_parser = subparsers.add_parser("add", help="追加一条研究记录")
    add_parser.add_argument("--project-dir", default=".")
    add_parser.add_argument("--root-name", default="research")
    add_parser.add_argument("--type", choices=EVENT_TYPES, required=True)
    add_parser.add_argument("--title", required=True)
    add_parser.add_argument("--summary", required=True)
    add_parser.add_argument("--status", choices=STATUSES, default="open")
    add_parser.add_argument("--tag", action="append", default=[])
    add_parser.add_argument("--artifact", action="append", default=[])
    add_parser.add_argument("--link", action="append", default=[])
    add_parser.set_defaults(handler=command_add)

    render_parser = subparsers.add_parser("render", help="从 JSONL 重建索引")
    render_parser.add_argument("--project-dir", default=".")
    render_parser.add_argument("--root-name", default="research")
    render_parser.set_defaults(handler=command_render)

    status_parser = subparsers.add_parser("status", help="汇总研究记录状态")
    status_parser.add_argument("--project-dir", default=".")
    status_parser.add_argument("--root-name", default="research")
    status_parser.set_defaults(handler=command_status)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.handler(args)
    except (OSError, ValueError, FileExistsError, FileNotFoundError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
