#!/usr/bin/env python3
"""
Build the QI-OS Tools hub listing.

Scans the two content folders, writes manifest.json, and rewrites the card
lists inside index.html between the BEGIN/END marker comments. Everything
outside those markers is left exactly as it is, so index.html stays
hand-editable.

Naming convention, which is the whole authoring interface:

    handouts/01 - PREPARE Worksheet.pdf   ->  "PREPARE Worksheet", sorted first
    tools/readmission-calculator/index.html
    tools/Huddle Timer.html

  * The file name becomes the displayed title.
  * A leading "01 - " or "01_" orders the list and is not displayed.
  * Underscores become spaces; " - " becomes an em dash.

Run:  python3 scripts/build_index.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from urllib.parse import quote
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
MANIFEST = ROOT / "manifest.json"

HANDOUT_SUFFIXES = {".pdf"}
TOOL_SUFFIXES = {".html", ".htm"}

ORDER_PREFIX = re.compile(r"^\s*\d{1,3}\s*[-_.)]\s*")


def pretty_title(stem: str) -> str:
    """Turn a file or folder name into a display title.

    A name that already contains spaces is trusted as written, apart from
    turning " - " into an em dash. A name with no spaces is read as a slug:
    hyphens and underscores become spaces, and it is capitalised only when it
    was entirely lower case, so a written-out "QI-OS" survives intact.
    """
    name = ORDER_PREFIX.sub("", stem).strip()
    if not name:
        return stem

    if " " in name:
        name = name.replace("_", " ")
        name = re.sub(r"\s+-\s+", " — ", name)
    else:
        was_lower = name == name.lower()
        name = re.sub(r"[-_]+", " ", name)
        if was_lower:
            name = " ".join(w[:1].upper() + w[1:] for w in name.split())

    return re.sub(r"\s{2,}", " ", name).strip() or stem


def url_for(rel_path: str) -> str:
    """Percent-encode a repository-relative path for use in an href."""
    return quote(rel_path, safe="/")


def human_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    kb = num_bytes / 1024
    if kb < 1024:
        return f"{kb:.0f} KB"
    return f"{kb / 1024:.1f} MB"


def collect_handouts() -> list[dict]:
    folder = ROOT / "handouts"
    items: list[dict] = []
    if not folder.is_dir():
        return items
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in HANDOUT_SUFFIXES:
            continue
        if path.name.startswith("."):
            continue
        rel = path.relative_to(ROOT).as_posix()
        items.append({
            "title": pretty_title(path.stem),
            "href": url_for(rel),
            "kind": "PDF",
            "meta": human_size(path.stat().st_size),
            "sort": path.relative_to(folder).as_posix().lower(),
        })
    items.sort(key=lambda i: i["sort"])
    return items


def collect_tools() -> list[dict]:
    folder = ROOT / "tools"
    items: list[dict] = []
    if not folder.is_dir():
        return items

    # A folder containing index.html is one tool.
    for entry in sorted(folder.iterdir()):
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            landing = entry / "index.html"
            if landing.is_file():
                items.append({
                    "title": pretty_title(entry.name),
                    "href": url_for(f"tools/{entry.name}/"),
                    "kind": "Interactive tool",
                    "meta": "Opens in the browser",
                    "sort": entry.name.lower(),
                })
        elif entry.suffix.lower() in TOOL_SUFFIXES and entry.name.lower() != "index.html":
            items.append({
                "title": pretty_title(entry.stem),
                "href": url_for(f"tools/{entry.name}"),
                "kind": "Interactive tool",
                "meta": "Opens in the browser",
                "sort": entry.name.lower(),
            })
    items.sort(key=lambda i: i["sort"])
    return items


def render_cards(items: list[dict], empty_message: str) -> str:
    if not items:
        return f'      <p class="empty">{html.escape(empty_message)}</p>'
    out = ['      <ul class="cards">']
    for item in items:
        out.append('        <li>')
        out.append(f'          <a class="card" href="{html.escape(item["href"])}">')
        out.append(f'            <span class="kind">{html.escape(item["kind"])}</span>')
        out.append(f'            <span class="title">{html.escape(item["title"])}</span>')
        out.append(f'            <span class="meta">{html.escape(item["meta"])}</span>')
        out.append('          </a>')
        out.append('        </li>')
    out.append('      </ul>')
    return "\n".join(out)


def splice(source: str, marker: str, replacement: str) -> str:
    begin, end = f"<!-- BEGIN:{marker} -->", f"<!-- END:{marker} -->"
    if begin not in source or end not in source:
        sys.exit(f"index.html is missing the {begin} / {end} markers.")
    head, rest = source.split(begin, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{begin}\n{replacement}\n      {end}{tail}"


def main() -> int:
    tools = collect_tools()
    handouts = collect_handouts()

    for item in (*tools, *handouts):
        item.pop("sort", None)

    MANIFEST.write_text(
        json.dumps(
            {
                "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "tools": tools,
                "handouts": handouts,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    page = INDEX.read_text(encoding="utf-8")
    page = splice(page, "TOOLS", render_cards(
        tools, "No tools have been added yet."))
    page = splice(page, "HANDOUTS", render_cards(
        handouts, "No handouts have been added yet."))
    INDEX.write_text(page, encoding="utf-8")

    print(f"Rebuilt the hub: {len(tools)} tool(s), {len(handouts)} handout(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
