"""Check registry: discovers and loads check modules."""

import importlib
import pkgutil
import sys
from pathlib import Path


def discover_checks() -> dict:
    """Discover all check modules in this package.

    Each module must have CHECK_NAME and a run() function.
    Returns {check_name: module}.
    """
    checks = {}
    package_path = str(Path(__file__).parent)

    for importer, modname, ispkg in pkgutil.iter_modules([package_path]):
        if modname.startswith("_"):
            continue
        module = importlib.import_module(f"vault_health.checks.{modname}")
        if hasattr(module, "CHECK_NAME") and hasattr(module, "run"):
            checks[module.CHECK_NAME] = module
    return checks


def run_checks(
    available: dict,
    vault_data: dict,
    config: dict,
    only: str | None = None,
) -> list[dict]:
    """Run enabled checks and return results."""
    results = []
    checks_config = config.get("checks", {})

    for name, module in sorted(available.items()):
        if only and name != only:
            continue

        check_conf = checks_config.get(name, {})
        if not check_conf.get("enabled", True):
            continue

        print(f"  Running check: {name}", file=sys.stderr)
        result = module.run(vault_data, check_conf)
        results.append(result)

    return results
