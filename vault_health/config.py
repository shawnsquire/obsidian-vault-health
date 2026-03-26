"""Load and validate JSON configuration."""

import json
from pathlib import Path

DEFAULTS = {
    "vault_path": ".",
    "output_path": "90 - Maintenance/Vault Health Report.md",
    "exclude_folders": [],
    "checks": {},
}


def load_config(config_path: Path, overrides: dict | None = None) -> dict:
    """Load config from JSON file, apply overrides."""
    with open(config_path) as f:
        config = json.load(f)

    for key, default in DEFAULTS.items():
        config.setdefault(key, default)

    if overrides:
        if "vault_path" in overrides:
            config["vault_path"] = overrides["vault_path"]

    config["vault_path"] = str(Path(config["vault_path"]).expanduser().resolve())
    return config
