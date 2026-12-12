#!/usr/bin/env python3
"""Token-saving lookup for a second-brain Obsidian vault.

Answers from note summaries first; full text only with --full.

Usage:
    python3 brain.py [--vault PATH] list
    python3 brain.py [--vault PATH] search <keyword>
    python3 brain.py [--vault PATH] get <note-name> [--full]
    python3 brain.py [--vault PATH] status

The vault path defaults to $SECOND_BRAIN_VAULT, then ~/second-brain.
No third-party dependencies.
"""

import argparse
import os
import sys
from pathlib import Path


def vault_path(cli_value):
    raw = cli_value or os.environ.get("SECOND_BRAIN_VAULT") or "~/second-brain"
    return Path(raw).expanduser()


def notes(vault):
    if not vault.is_dir():
        sys.exit(f"vault not found: {vault}")
    return sorted(p for p in vault.rglob("*.md") if ".obsidian" not in p.parts)


def title_of(path, text):
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def summary_of(text, limit=12):
    """First table or paragraph block after the title, capped for tokens."""
    lines, started = [], False
    for line in text.splitlines():
        if line.startswith("# "):
            started = True
            continue
        if not started:
            continue
        if line.strip():
            lines.append(line.rstrip())
            if len(lines) >= limit:
                break
        elif lines:
            break
    return "\n".join(lines)


def read(path):
    return path.read_text(encoding="utf-8", errors="replace")


def cmd_list(vault):
    for path in notes(vault):
        rel = path.relative_to(vault)
        print(f"{rel}\t{title_of(path, read(path))}")


def cmd_search(vault, keyword):
    needle = keyword.lower()
    hits = []
    for path in notes(vault):
        text = read(path)
        if needle in text.lower() or needle in str(path).lower():
            hits.append((path.relative_to(vault), title_of(path, text)))
    if not hits:
        print(f"no note matches: {keyword}")
        return
    for rel, title in hits:
        print(f"{rel}\t{title}")


def cmd_get(vault, name, full):
    matches = [p for p in notes(vault)
               if name.lower() in p.stem.lower()
               or name.lower() in str(p.relative_to(vault)).lower()]
    if not matches:
        sys.exit(f"no note matches: {name}")
    path = matches[0]
    text = read(path)
    print(f"# {path.relative_to(vault)}")
    print(text if full else summary_of(text) or "(no summary; use --full)")


def cmd_status(vault):
    all_notes = notes(vault)
    print(f"vault: {vault}")
    print(f"notes: {len(all_notes)}")
    recent = sorted(all_notes, key=lambda p: p.stat().st_mtime, reverse=True)[:5]
    for path in recent:
        print(f"recent: {path.relative_to(vault)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", help="vault path (default $SECOND_BRAIN_VAULT or ~/second-brain)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    search = sub.add_parser("search")
    search.add_argument("keyword")
    get = sub.add_parser("get")
    get.add_argument("name")
    get.add_argument("--full", action="store_true")
    sub.add_parser("status")
    args = parser.parse_args()
    vault = vault_path(args.vault)
    if args.command == "list":
        cmd_list(vault)
    elif args.command == "search":
        cmd_search(vault, args.keyword)
    elif args.command == "get":
        cmd_get(vault, args.name, args.full)
    elif args.command == "status":
        cmd_status(vault)


if __name__ == "__main__":
    main()
