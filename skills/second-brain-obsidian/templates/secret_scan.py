#!/usr/bin/env python3
"""Scan vault Markdown for secret-looking lines before pushing anywhere.

Prints only file:line for blocked lines, never the value.
Labeled hashes (commit/payload hash, SHA/MD5 checksum) pass.
Exit code 1 when anything is blocked, 0 when clean.

Usage: python3 secret_scan.py <vault-or-file> [...]
"""

import re
import sys
from pathlib import Path

SECRET = re.compile(
    r"(password|passwd|api[_-]?key|access[_-]?token|auth[_-]?token|"
    r"secret|private[_-]?key|otp|one[_-]?time[_-]?code)\s*[:=]\s*\S+",
    re.IGNORECASE,
)
LABELED_HASH = re.compile(
    r"(commit|payload hash|sha-?256|sha-?1|md5|checksum|hash)\b[^0-9a-f]*[0-9a-f]{7,64}",
    re.IGNORECASE,
)
PRIVATE_KEY_BLOCK = re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY")


def blocked(line):
    if PRIVATE_KEY_BLOCK.search(line):
        return True
    if SECRET.search(line) and not LABELED_HASH.search(line):
        return True
    return False


def scan(path):
    files = [path] if path.is_file() else sorted(path.rglob("*.md"))
    hits = []
    for file in files:
        for number, line in enumerate(
            file.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if blocked(line):
                hits.append(f"{file}:{number}")
    return hits


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    hits = []
    for arg in sys.argv[1:]:
        hits.extend(scan(Path(arg).expanduser()))
    for hit in hits:
        print(f"blocked: {hit}")
    print(f"blocked_lines: {len(hits)}")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
