#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from audit_common import to_json, to_markdown
from scan_archive_structure import scan_archive_structure
from scan_pdf_metadata import scan_pdf_metadata
from scan_text_leaks import scan_text_leaks


def dedupe(findings):
    seen = set()
    unique = []
    for item in findings:
        key = (item.severity, item.category, item.path, item.evidence)
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    severity_order = {"critical": 0, "medium": 1, "low": 2}
    return sorted(unique, key=lambda item: (severity_order.get(item.severity, 9), item.path, item.category))


def audit(target: Path, terms: list[str] | None = None):
    findings = []
    findings.extend(scan_archive_structure(target, terms))
    findings.extend(scan_text_leaks(target, terms))
    findings.extend(scan_pdf_metadata(target, terms))
    return dedupe(findings)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit supplementary materials for anonymous submission readiness.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--term", action="append", default=[], help="Private name, affiliation, username, or project term to flag.")
    parser.add_argument("--report", type=Path, help="Write a Markdown readiness report to this path.")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of Markdown.")
    args = parser.parse_args()

    if not args.target.exists():
        raise SystemExit(f"Target does not exist: {args.target}")

    findings = audit(args.target, args.term)
    if args.json:
        output = to_json(findings)
    else:
        output = to_markdown(findings, str(args.target))

    if args.report:
        args.report.write_text(output, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
