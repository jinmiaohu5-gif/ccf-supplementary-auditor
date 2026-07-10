#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from audit_common import DOCX_SUFFIXES, TEXT_SUFFIXES, iter_materialized_files, scan_text_for_leaks, read_docx_xml, read_text, to_json


def scan_text_leaks(target: Path, terms: list[str] | None = None):
    findings = []
    for path, label in iter_materialized_files(target):
        suffix = path.suffix.lower()
        if suffix in TEXT_SUFFIXES:
            findings.extend(scan_text_for_leaks(read_text(path), label, terms))
        elif suffix in DOCX_SUFFIXES:
            findings.extend(scan_text_for_leaks(read_docx_xml(path), label, terms))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan text-like files for anonymity leaks.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--term", action="append", default=[], help="Private name, affiliation, username, or project term to flag.")
    args = parser.parse_args()
    print(to_json(scan_text_leaks(args.target, args.term)))


if __name__ == "__main__":
    main()
