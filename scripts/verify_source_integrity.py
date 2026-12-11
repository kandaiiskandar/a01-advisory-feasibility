"""Verify the supplied A01 V1.0 package against MANIFEST.sha256 (P3.0; DR13, DR17).

Every manifest entry must exist and be byte-identical. The V1.0 package files, including the
implementation registers, are never edited; later-phase updates go to companion files
(see docs/implementation/DECISION_REGISTER_AMENDMENTS.md, DR17).

Equivalent to ``shasum -a 256 -c MANIFEST.sha256`` but additionally rejects malformed or
duplicate manifest lines. Standard library only. Exit status 0 if every entry passes, else 1.
"""

from __future__ import annotations

import hashlib
import sys
from dataclasses import dataclass
from pathlib import Path

MANIFEST = Path("MANIFEST.sha256")


@dataclass(frozen=True)
class EntryResult:
    path: str
    ok: bool
    detail: str


def parse_manifest(text: str) -> dict[str, str]:
    """Parse ``<sha256>  <relative path>`` lines; reject malformed or duplicate entries."""
    entries: dict[str, str] = {}
    for lineno, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip():
            continue
        digest, sep, rel = raw.partition("  ")
        if not sep or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"malformed manifest line {lineno}: {raw!r}")
        if rel in entries:
            raise ValueError(f"duplicate manifest path on line {lineno}: {rel}")
        entries[rel] = digest
    return entries


def verify(root: Path) -> list[EntryResult]:
    """Return one result per manifest entry under ``root``."""
    manifest = parse_manifest((root / MANIFEST).read_text(encoding="utf-8"))
    results: list[EntryResult] = []
    for rel, expected in sorted(manifest.items()):
        path = root / rel
        if not path.is_file():
            results.append(EntryResult(rel, False, "missing"))
            continue
        ok = hashlib.sha256(path.read_bytes()).hexdigest() == expected
        results.append(EntryResult(rel, ok, "OK" if ok else "hash mismatch"))
    return results


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    root = Path(args[0]) if args else Path.cwd()
    results = verify(root)
    for r in results:
        print(f"{'OK  ' if r.ok else 'FAIL'}  {r.path}  [{r.detail}]")
    failed = sum(not r.ok for r in results)
    print(f"{len(results)} entries, {len(results) - failed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
