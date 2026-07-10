# Package Structure Rules

Use these rules when judging whether supplementary materials are easy to inspect and ready for anonymous submission.

## Recommended Structure

A clean package usually contains:

- `README.md` or `README.txt`
- `supplementary.pdf` or a clearly named appendix PDF
- `code/` for runnable code
- `data/`, `sample_data/`, or documented data download instructions
- `requirements.txt`, `environment.yml`, `pyproject.toml`, or another dependency file
- `scripts/` or clear entry-point commands when reproduction is expected
- `LICENSE` only when code/data redistribution needs it

## Structure Red Flags

Flag package issues when you see:

- no README
- unclear top-level entry point
- many unrelated temporary files
- hidden macOS or Windows system files
- build caches or compiled artifacts
- private notebook checkpoints
- absolute paths inside scripts or config files
- archive nesting such as `final/final_v3/real_final/`
- top-level folder names containing author names, university names, or local usernames
- large files that are not explained in README

## Report Requirements

For each package-structure issue, explain:

- why it matters
- where it appears
- whether it blocks anonymous submission
- how to fix it

## Status Guidance

- Missing README is normally `medium`.
- Junk files are normally `low`.
- Identity-revealing filenames or folder names are `critical`.
- Local absolute paths in scripts or notebooks are normally `medium`, and `critical` if they reveal a real name or institution.
