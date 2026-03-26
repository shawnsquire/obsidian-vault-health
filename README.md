# obsidian-vault-health

Modular health checks for Obsidian vaults. Finds orphans, broken links, stubs, stale inbox notes, duplicate content, large files, and filename issues.

## Install

```bash
pip install -e .
```

Only external dependency is `pyyaml` for frontmatter parsing.

## Usage

```bash
# Copy and edit config
cp config.example.json config.json

# Run all checks
python -m vault_health --config config.json

# Dry run (print to stdout)
python -m vault_health --config config.json --dry-run

# Run a single check
python -m vault_health --config config.json --check orphans

# Override vault path
python -m vault_health --config config.json --vault /path/to/vault
```

## Checks

| Check | What it finds | Severity |
|---|---|---|
| `orphans` | Notes with zero inbound links | warning |
| `broken_links` | Wikilinks to nonexistent files | error |
| `empty_notes` | Files with < N chars of body content | warning |
| `stale_inbox` | Inbox notes older than N days | warning |
| `frontmatter` | Missing required tags/fields per folder | warning |
| `duplicates` | Files with identical body content | warning |
| `large_files` | Non-markdown files exceeding size threshold | info |
| `filenames` | Illegal characters in filenames | error |

## Exit codes

- `0` -- clean
- `1` -- warnings found
- `2` -- errors found

## Adding a check

Create a module in `vault_health/checks/` with:

```python
CHECK_NAME = "my_check"
CHECK_DESCRIPTION = "What it finds"

def run(vault_data: dict, config: dict) -> dict:
    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "warning",
        "items": [...],
        "summary": "...",
    }
```

It will be auto-discovered on next run.
