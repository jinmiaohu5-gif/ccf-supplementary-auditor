# CCF Supplementary Auditor

A Codex Skill for auditing anonymous academic supplementary submission packages.

This project packages a repeatable workflow for checking whether supplementary materials are safe to submit under anonymous review. It combines Codex Skill instructions, rule references, and executable Python scanners for common identity leaks and package-structure issues.

## Features

- Scan folders, zip archives, tar archives, PDFs, source files, README files, and mixed supplementary packages.
- Detect emails, ORCID IDs, personal profile URLs, local paths, Git remotes, contact fields, and user-provided private terms.
- Check PDF metadata for suspicious author/contact fields.
- Flag package hygiene issues such as missing README files, cache files, build artifacts, and messy archive structure.
- Generate Markdown or JSON readiness reports.

## Project Structure

```text
ccf-supplementary-auditor/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── anonymity-rules.md
│   └── package-structure.md
└── scripts/
    ├── audit_common.py
    ├── audit_package.py
    ├── scan_archive_structure.py
    ├── scan_pdf_metadata.py
    └── scan_text_leaks.py
```

## Usage

Run the all-in-one scanner:

```bash
cd ccf-supplementary-auditor
python3 scripts/audit_package.py /path/to/supplementary.zip --report readiness_report.md
```

Scan a folder and print JSON:

```bash
python3 scripts/audit_package.py /path/to/supplementary_folder --json
```

Add private terms that should never appear in an anonymous package:

```bash
python3 scripts/audit_package.py /path/to/supplementary.zip \
  --term "Your Name" \
  --term "Your University" \
  --term "your_username" \
  --report readiness_report.md
```

## Output Status

- `High Risk`: at least one critical identity leak was found.
- `Needs Fixes`: no critical leak was found, but medium-risk issues exist.
- `Pass`: no critical or medium findings were detected.

## Validation

Validate the skill metadata:

```bash
python3 /Users/jinmiaohu/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```

Check Python syntax:

```bash
python3 -m py_compile scripts/*.py
```

Create a small risky test package:

```bash
mkdir -p /tmp/ccf-test/code
printf 'Contact: alice@example.edu\nRun data from /Users/alice/private_project/data.\n' > /tmp/ccf-test/README.md
printf 'REMOTE = "https://github.com/alice/private-paper-code"\n' > /tmp/ccf-test/code/run.py
python3 scripts/audit_package.py /tmp/ccf-test --term Alice --json
```

Expected result: `High Risk`.

Create a clean test package:

```bash
mkdir -p /tmp/ccf-clean/code
printf 'This package contains supplementary materials for anonymous review.\n\nRun:\npython code/run.py\n' > /tmp/ccf-clean/README.md
printf 'print("anonymous demo")\n' > /tmp/ccf-clean/code/run.py
python3 scripts/audit_package.py /tmp/ccf-clean --json
```

Expected result: `Pass`.

## Use as a Codex Skill

To make Codex discover this skill automatically, copy the folder into your local skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R ccf-supplementary-auditor ~/.codex/skills/
```

Then invoke it in Codex with a request such as:

```text
Use $ccf-supplementary-auditor to audit this supplementary package for anonymity leaks and submission readiness.
```

## Notes

This tool is intended as a first-pass automated audit. A `Pass` result means the scanner did not detect obvious issues; it does not guarantee compliance with every conference rule. Always review the final PDF, README, filenames, and archive structure manually before submission.
