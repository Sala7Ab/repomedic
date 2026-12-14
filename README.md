# RepoMedic Local

**A local-first checkup for software repositories.** RepoMedic Local inspects repository structure and reports practical hygiene issues without uploading source code, executing project code, or modifying the scanned directory.

> **Alpha software:** the current release provides a small set of filesystem checks. It is not a malware scanner, secret-content scanner, dependency vulnerability scanner, or substitute for code review.

## Why RepoMedic Local?

Repository problems are often visible before a build or review: missing project documentation, absent licensing, accidentally tracked environment files, and oversized assets. RepoMedic Local provides a quick, repeatable local report to help maintainers spot these issues.

## Requirements

- Python 3.12 or newer
- Windows, macOS, or Linux

## Install

The PyPI distribution is named `repomedic-local`; the installed command remains `repomedic`.

When published, install it with:

```bash
python -m pip install repomedic-local
```

For the current development version, install directly from GitHub:

```bash
python -m pip install "git+https://github.com/Sala7Ab/repomedic.git"
```

Then run:

```bash
repomedic scan .
```

### Install from a source checkout

```bash
git clone https://github.com/Sala7Ab/repomedic.git
cd repomedic
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install .
```

For editable development installs, use `python -m pip install -e ".[dev]"`.

## Usage

```bash
# Human-readable report
repomedic scan .

# Machine-readable JSON
repomedic scan . --format json

# Save a report (destination must be outside the scanned repository)
repomedic scan . --format json --output ../repomedic-report.json

# Change the large-file threshold (default: 50 MiB)
repomedic scan . --max-file-size-mb 100
```

Exit codes: `0` means no high/critical findings; `1` means at least one high/critical finding; `2` means the scan or report operation could not be completed.

## Current checks

| ID | Check | Default severity | What it does |
|---|---|---:|---|
| RM001 | README missing | Low | Looks for a README at repository root. |
| RM002 | LICENSE missing | Medium | Looks for common LICENSE filenames at root. |
| RM003 | .gitignore missing | Low | Checks for a root `.gitignore`. |
| RM004 | Large file candidate | Medium | Flags files over the configured size threshold. |
| RM005 | Secret-like filename | High | Flags selected credential-like filenames; does not read file contents. |
| RM006 | No eligible files | Info | Reports an empty scan after exclusions. |

The scanner skips common generated/dependency directories and does not follow symbolic links. It reports filesystem access warnings when it cannot inspect an entry.

## Privacy and safety

- The core scanner makes no network requests and requires no account or API key.
- It does not open file contents. RM005 is based on filenames only.
- It does not run Git hooks, build scripts, tests, or repository code.
- It does not write to the scanned repository. If a report is requested, its destination must be outside the scan root.
- Symlinks are skipped; a symlink cannot be used as the scan root.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

See [the technical specification](docs/TECHNICAL_SPEC.md), [agent work plan](docs/AGENT_WORKPLAN.md), and [contribution guide](CONTRIBUTING.md).

## Roadmap

- [x] Local read-only filesystem scan and JSON/text reports
- [ ] Git-aware checks (tracked secrets by path, repository metadata, ignore coverage)
- [ ] More configurable rules and severity thresholds
- [ ] Optional GitHub integration, disabled by default and isolated from the local core
- [ ] Baseline and CI-friendly policy configuration

Roadmap items are proposals, not implemented features.

## License

MIT. See [LICENSE](LICENSE).
