#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from audit_common import BUILD_SUFFIXES, JUNK_NAMES, JUNK_PARTS, archive_member_names, finding, scan_text_for_leaks, to_json


def scan_archive_structure(target: Path, terms: list[str] | None = None):
    findings = []
    names = archive_member_names(target)
    lowered = [name.lower() for name in names]

    if not any(Path(name).name.lower() in {"readme.md", "readme.txt", "readme"} for name in names):
        findings.append(
            finding(
                "medium",
                "missing-readme",
                str(target),
                "No README.md or README.txt found.",
                "Add an anonymous README with package contents, dependencies, and reproduction commands.",
            )
        )

    for name, low in zip(names, lowered):
        base = Path(low).name
        parts = set(Path(low).parts)
        if base in JUNK_NAMES or parts.intersection(JUNK_PARTS):
            findings.append(finding("low", "junk-file", name, name, "Remove generated system/cache files before submission."))
        if any(low.endswith(suffix) for suffix in BUILD_SUFFIXES):
            findings.append(finding("low", "build-artifact", name, name, "Remove LaTeX build intermediates unless explicitly required."))
        if "final/final" in low or "real_final" in low:
            findings.append(finding("low", "messy-nesting", name, name, "Flatten confusing final-version nesting."))
        findings.extend(scan_text_for_leaks(name, f"member-name:{name}", terms))

    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan package structure and archive member names.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--term", action="append", default=[], help="Private name, affiliation, username, or project term to flag.")
    args = parser.parse_args()
    print(to_json(scan_archive_structure(args.target, args.term)))


if __name__ == "__main__":
    main()
