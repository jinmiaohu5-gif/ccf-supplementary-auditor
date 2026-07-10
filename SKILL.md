---
name: ccf-supplementary-auditor
description: Use when the user wants to audit CCF or academic-conference supplementary materials for anonymous submission, including folders, zip archives, PDFs, LaTeX sources, README files, code packages, PDF metadata, local path leaks, author or affiliation traces, package-structure issues, and submission-readiness reporting.
---

# CCF Supplementary Auditor

Audit supplementary material packages for anonymous academic conference submission.

## Workflow

1. Identify the target artifact: folder, zip archive, PDF, LaTeX source tree, README, code package, or mixed supplementary package.
2. Inspect file structure before making judgments. If the target is an archive, inspect archive member names before reading file contents.
3. Read `references/anonymity-rules.md` before judging identity leaks.
4. Read `references/package-structure.md` before judging whether the package is submission-ready.
5. Run `scripts/audit_package.py` on the target whenever local files are available.
6. Review the generated findings and separate confirmed leaks from suspicious signals.
7. Return a concise readiness report with severity, evidence, and concrete fixes.
8. Do not modify the user's files unless they explicitly ask for cleanup or a cleaned copy.

## Quick Start

Run the all-in-one scanner:

```bash
python3 scripts/audit_package.py /absolute/path/to/supplementary.zip --report /absolute/path/to/readiness_report.md
python3 scripts/audit_package.py /absolute/path/to/supplementary_folder --json
```

Run individual scanners when debugging:

```bash
python3 scripts/scan_text_leaks.py /absolute/path/to/package
python3 scripts/scan_pdf_metadata.py /absolute/path/to/paper_or_supplement.pdf
python3 scripts/scan_archive_structure.py /absolute/path/to/supplementary.zip
```

## Audit Rules

- Treat anonymity as the highest-priority requirement.
- Do not rely only on visible PDF text; check metadata and source files when available.
- Flag personal names, university or lab names, email addresses, ORCID IDs, personal URLs, Git remotes, local usernames, absolute local paths, and author comments.
- Flag generated junk and packaging mistakes that make review or reproduction difficult.
- Classify findings as `critical`, `medium`, or `low`.
- Distinguish confirmed leaks from suspicious but uncertain signals.
- Keep recommendations concrete and file-specific.

## Inputs

Useful inputs include:

- supplementary folder path
- zip archive path
- PDF path
- target conference or template
- whether the submission is anonymous
- allowed file types
- expected package structure
- known names, affiliations, usernames, project names, or lab names to scan for

When the user provides known private terms, pass them to the scanner:

```bash
python3 scripts/audit_package.py ./supplementary.zip --term "Alice Zhang" --term "Example University" --term "alice-laptop"
```

## Output

Return a report with:

- Overall status: `Pass`, `Needs Fixes`, or `High Risk`
- Critical leaks
- Medium-risk issues
- Low-risk cleanup suggestions
- Evidence: file path, metadata field, archive member, or matched text
- Recommended fixes
- Final submission-readiness judgment

## Status Logic

- `High Risk`: any critical identity leak is found.
- `Needs Fixes`: no critical leak, but medium-risk anonymity or package-structure issues exist.
- `Pass`: no critical or medium findings; low-risk cleanup can remain optional.

## Resources

- `references/anonymity-rules.md`: leak taxonomy, severity rules, and examples.
- `references/package-structure.md`: expected supplementary package organization and structure red flags.
- `scripts/audit_package.py`: all-in-one scanner that produces Markdown or JSON reports.
- `scripts/scan_text_leaks.py`: text, source, DOCX XML, and path-leak scanner.
- `scripts/scan_pdf_metadata.py`: PDF metadata scanner using standard-library byte inspection.
- `scripts/scan_archive_structure.py`: zip/tar/folder structure scanner.
