"""CLI entry point for vault health checks."""

import argparse
import sys
from pathlib import Path

from vault_health.config import load_config
from vault_health.scanner import scan_vault
from vault_health.checks import discover_checks, run_checks
from vault_health.report import generate_report, write_report


def main():
    parser = argparse.ArgumentParser(
        prog="vault-health",
        description="Run health checks against an Obsidian vault",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.json"),
        help="Path to JSON config file (default: ./config.json)",
    )
    parser.add_argument(
        "--vault",
        type=str,
        default=None,
        help="Override vault path from config",
    )
    parser.add_argument(
        "--check",
        type=str,
        default=None,
        help="Run only this named check",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print report to stdout instead of writing to file",
    )
    args = parser.parse_args()

    # Load config
    overrides = {}
    if args.vault:
        overrides["vault_path"] = args.vault
    config = load_config(args.config, overrides or None)

    vault_path = config["vault_path"]
    print(f"Scanning vault: {vault_path}", file=sys.stderr)

    # Scan vault (single pass)
    vault_data = scan_vault(vault_path, config.get("exclude_folders", []))
    print(
        f"Found {len(vault_data['files'])} notes, "
        f"{len(vault_data['non_md_files'])} non-markdown files",
        file=sys.stderr,
    )

    # Discover and run checks
    available_checks = discover_checks()
    results = run_checks(available_checks, vault_data, config, only=args.check)

    # Generate report
    report = generate_report(results, vault_data)

    if args.dry_run:
        print(report)
    else:
        output_path = config.get("output_path", "Vault Health Report.md")
        dest = write_report(report, vault_path, output_path)
        print(f"Report written to: {dest}", file=sys.stderr)

    # Exit code based on severity
    has_errors = any(r.get("severity") == "error" and r.get("items") for r in results)
    has_warnings = any(r.get("severity") == "warning" and r.get("items") for r in results)
    if has_errors:
        sys.exit(2)
    elif has_warnings:
        sys.exit(1)
    else:
        sys.exit(0)
