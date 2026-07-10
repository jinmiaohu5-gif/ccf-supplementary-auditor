# Anonymity Rules

Use these rules when auditing supplementary materials for anonymous academic submission.

## Critical Leaks

Flag as `critical` when evidence directly identifies authors or institutions:

- author names, advisor names, acknowledgments, or named lab members
- university, institute, department, or lab names
- email addresses
- ORCID IDs
- personal homepages, Google Scholar profiles, LinkedIn profiles, GitHub user pages, or lab pages
- PDF metadata fields containing names or affiliations
- README contact lines with personal identity

## Medium-Risk Leaks

Flag as `medium` when evidence may identify the team but is not direct proof:

- local paths such as `/Users/name/...`, `/home/name/...`, or `C:\Users\name\...`
- Git remotes containing a username or private organization
- comments mentioning "our lab", "my advisor", or named internal machines
- archive names, folder names, or screenshots containing usernames
- build logs containing local usernames or hostnames
- project names that are likely tied to a private preprint or repository

## Low-Risk Cleanup

Flag as `low` when the signal is not identity revealing but should be cleaned:

- `.DS_Store`, `__MACOSX`, `Thumbs.db`, `.ipynb_checkpoints`
- `__pycache__`, `.pytest_cache`, `.mypy_cache`, `node_modules`
- build intermediates such as `.aux`, `.log`, `.out`, `.toc`, `.synctex.gz`
- temporary editor files
- very large unmentioned binaries

## Text Patterns

Always scan for:

- email pattern: `name@example.edu`
- ORCID pattern: `0000-0000-0000-0000`
- absolute Unix paths: `/Users/...`, `/home/...`
- absolute Windows paths: `C:\Users\...`
- Git remotes: `git@github.com:...`, `https://github.com/user/repo`
- author-like fields: `Author`, `Created by`, `Maintainer`, `Contact`, `Correspondence`

## Judgment Discipline

- Report direct matches as evidence, not as speculation.
- If a string may be a common word or public dataset name, mark it as suspicious instead of confirmed.
- Do not declare a package anonymous only from visible PDF text; metadata and source files matter.
- Prefer precise file-specific fixes over broad advice.
