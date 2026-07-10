#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path

from audit_common import PDF_SUFFIXES, finding, iter_materialized_files, scan_text_for_leaks, to_json


PDF_META_RE = re.compile(rb"/(Title|Author|Subject|Keywords|Creator|Producer|CreationDate|ModDate)\s*(\((?:\\.|[^\\)]){0,500}\)|<[^>]{0,500}>)")


def decode_pdf_token(raw: bytes) -> str:
    text = raw.decode("latin-1", errors="ignore")
    text = text.strip("<>()")
    text = text.replace("\\(", "(").replace("\\)", ")").replace("\\\\", "\\")
    return text


def scan_pdf_metadata(target: Path, terms: list[str] | None = None):
    findings = []
    for path, label in iter_materialized_files(target):
        if path.suffix.lower() not in PDF_SUFFIXES:
            continue
        data = path.read_bytes()[:5_000_000]
        text_chunks = []
        for key, value in PDF_META_RE.findall(data):
            field = key.decode("ascii", errors="ignore")
            decoded = decode_pdf_token(value)
            if decoded:
                text_chunks.append(f"{field}: {decoded}")
                if field in {"Author", "Subject", "Keywords", "Creator"}:
                    findings.append(
                        finding(
                            "medium",
                            "pdf-metadata-field",
                            label,
                            f"{field}: {decoded}",
                            "Scrub PDF metadata before anonymous submission.",
                        )
                    )
        if text_chunks:
            findings.extend(scan_text_for_leaks("\n".join(text_chunks), f"{label} metadata", terms))
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan PDF metadata for anonymity leaks.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--term", action="append", default=[], help="Private name, affiliation, username, or project term to flag.")
    args = parser.parse_args()
    print(to_json(scan_pdf_metadata(args.target, args.term)))


if __name__ == "__main__":
    main()
