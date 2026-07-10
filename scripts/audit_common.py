from __future__ import annotations

import json
import os
import re
import tarfile
import tempfile
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


TEXT_SUFFIXES = {
    ".txt",
    ".md",
    ".rst",
    ".tex",
    ".bib",
    ".py",
    ".ipynb",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".csv",
    ".tsv",
    ".sh",
    ".bat",
    ".ps1",
    ".r",
    ".m",
    ".java",
    ".js",
    ".ts",
    ".html",
    ".xml",
}

DOCX_SUFFIXES = {".docx", ".pptx", ".xlsx"}
PDF_SUFFIXES = {".pdf"}
ARCHIVE_SUFFIXES = {".zip", ".tar", ".tgz", ".gz", ".bz2", ".xz"}

JUNK_NAMES = {
    ".ds_store",
    "thumbs.db",
}

JUNK_PARTS = {
    "__macosx",
    "__pycache__",
    ".ipynb_checkpoints",
    ".pytest_cache",
    ".mypy_cache",
    "node_modules",
}

BUILD_SUFFIXES = {".aux", ".log", ".out", ".toc", ".synctex.gz", ".fls", ".fdb_latexmk"}


@dataclass
class Finding:
    severity: str
    category: str
    path: str
    evidence: str
    recommendation: str


def finding(severity: str, category: str, path: str, evidence: str, recommendation: str) -> Finding:
    return Finding(severity, category, path, evidence[:500], recommendation)


def status_from_findings(findings: Iterable[Finding]) -> str:
    severities = {item.severity for item in findings}
    if "critical" in severities:
        return "High Risk"
    if "medium" in severities:
        return "Needs Fixes"
    return "Pass"


def to_json(findings: list[Finding]) -> str:
    return json.dumps(
        {"status": status_from_findings(findings), "findings": [asdict(item) for item in findings]},
        ensure_ascii=False,
        indent=2,
    )


def to_markdown(findings: list[Finding], target: str) -> str:
    status = status_from_findings(findings)
    lines = [
        "# Supplementary Submission Readiness Report",
        "",
        f"- Target: `{target}`",
        f"- Overall status: **{status}**",
        f"- Findings: {len(findings)}",
        "",
    ]
    for severity in ["critical", "medium", "low"]:
        subset = [item for item in findings if item.severity == severity]
        title = {"critical": "Critical Leaks", "medium": "Medium-Risk Issues", "low": "Low-Risk Cleanup"}[severity]
        lines.append(f"## {title}")
        lines.append("")
        if not subset:
            lines.append("- None found.")
            lines.append("")
            continue
        for item in subset:
            lines.extend(
                [
                    f"- `{item.path}`",
                    f"  - Category: {item.category}",
                    f"  - Evidence: {item.evidence}",
                    f"  - Fix: {item.recommendation}",
                ]
            )
        lines.append("")
    return "\n".join(lines)


def iter_materialized_files(target: Path):
    if target.is_dir():
        for root, _, files in os.walk(target):
            for name in files:
                path = Path(root) / name
                yield path, str(path.relative_to(target))
        return

    if target.suffix.lower() == ".zip":
        with tempfile.TemporaryDirectory() as temp_dir:
            with zipfile.ZipFile(target) as archive:
                archive.extractall(temp_dir)
            base = Path(temp_dir)
            for root, _, files in os.walk(base):
                for name in files:
                    path = Path(root) / name
                    yield path, str(path.relative_to(base))
        return

    if tarfile.is_tarfile(target):
        with tempfile.TemporaryDirectory() as temp_dir:
            with tarfile.open(target) as archive:
                safe_extract_tar(archive, Path(temp_dir))
            base = Path(temp_dir)
            for root, _, files in os.walk(base):
                for name in files:
                    path = Path(root) / name
                    yield path, str(path.relative_to(base))
        return

    yield target, target.name


def safe_extract_tar(archive: tarfile.TarFile, target_dir: Path) -> None:
    base = target_dir.resolve()
    for member in archive.getmembers():
        member_path = (target_dir / member.name).resolve()
        if not str(member_path).startswith(str(base)):
            raise RuntimeError(f"Unsafe tar member path: {member.name}")
    archive.extractall(target_dir)


def archive_member_names(target: Path) -> list[str]:
    if target.is_dir():
        names = []
        for root, dirs, files in os.walk(target):
            for name in dirs + files:
                names.append(str((Path(root) / name).relative_to(target)))
        return names
    if target.suffix.lower() == ".zip":
        with zipfile.ZipFile(target) as archive:
            return archive.namelist()
    if tarfile.is_tarfile(target):
        with tarfile.open(target) as archive:
            return archive.getnames()
    return [target.name]


def read_text(path: Path, max_bytes: int = 2_000_000) -> str:
    data = path.read_bytes()[:max_bytes]
    return data.decode("utf-8", errors="ignore")


def read_docx_xml(path: Path, max_chars: int = 2_000_000) -> str:
    parts = []
    try:
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                if name.endswith(".xml") and ("docProps/" in name or "word/" in name or "ppt/" in name or "xl/" in name):
                    parts.append(archive.read(name).decode("utf-8", errors="ignore"))
                    if sum(len(part) for part in parts) > max_chars:
                        break
    except zipfile.BadZipFile:
        return ""
    return "\n".join(parts)[:max_chars]


def leak_patterns(extra_terms: list[str] | None = None) -> list[tuple[str, str, str, str]]:
    patterns = [
        ("critical", "email", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "Remove personal email addresses or replace with anonymous contact policy."),
        ("critical", "orcid", r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b", "Remove ORCID identifiers during anonymous review."),
        ("critical", "profile-url", r"https?://(?:www\.)?(?:linkedin\.com|scholar\.google\.com|orcid\.org|researchgate\.net)/[^\s)>\"]+", "Remove personal profile URLs."),
        ("medium", "unix-local-path", r"/(?:Users|home)/[A-Za-z0-9._-]+/[^\s)>\"]*", "Replace absolute local paths with relative paths."),
        ("medium", "windows-local-path", r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\[^\s)>\"]*", "Replace absolute local paths with relative paths."),
        ("medium", "git-remote", r"(?:git@github\.com:|https://github\.com/)[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", "Remove private Git remotes or replace with an anonymous public release URL."),
        ("medium", "contact-field", r"(?i)\b(?:author|created by|maintainer|contact|correspondence|affiliation)\s*[:=]\s*[^\n\r]{3,120}", "Remove author/contact metadata fields for anonymous submission."),
    ]
    for term in extra_terms or []:
        escaped = re.escape(term.strip())
        if escaped:
            patterns.append(("critical", "user-term", escaped, f"Remove or anonymize the private term: {term}"))
    return patterns


def scan_text_for_leaks(text: str, path_label: str, extra_terms: list[str] | None = None) -> list[Finding]:
    findings = []
    for severity, category, pattern, recommendation in leak_patterns(extra_terms):
        for match in re.finditer(pattern, text):
            evidence = match.group(0).replace("\n", " ")
            findings.append(finding(severity, category, path_label, evidence, recommendation))
    return findings
