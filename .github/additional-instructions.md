# Additional agent instructions for myVideo

## Project-specific information

This repository contains a Python 3.10+ command-line application that organises
movies, TV episodes, music, and torrent downloads. The shared rules in
`.github/agent-instructions.md` take precedence. Repository layout and
requirements work follow `documentation/repositoryLayout.md` and
`documentation/requirementsManagement.md`.

The application is called myVideo and its command is `myvideo` (lowercase). The
`myVideo/` package is the source-package directory and also runs through
`python -m myVideo`; do not add a placeholder `main.py`. It was called
organiseMyVideo until REQ-058: records under `project/` keep that name as
history, and old card labels and quarantine folders must stay recognised.

## Safety and file operations

- Dry-run is the default. User files may only be changed when `--confirm` is
  supplied.
- Preserve source media when an operation is ambiguous or cannot be completed
  safely.
- Keep path discovery and filesystem mutations testable with temporary paths;
  tests must not depend on the real `/mnt/movie<n>` or `/mnt/video<n>` stores.
- Matching media companion files such as XML metadata and artwork must remain
  aligned when a media file is renamed or moved.

## Development and verification

Create or update the Conda development environment with:

```bash
conda env create -f environment.yml
conda activate application
```

For an existing environment, run `pip install -e ".[dev]"`. The requirements
files are compatibility exports; `pyproject.toml` is authoritative.

Run the test suite with:

```bash
pytest
```

Keep public CLI help and `README.md` aligned whenever options or behaviour
change.
