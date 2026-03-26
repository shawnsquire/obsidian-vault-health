"""Assemble and write the markdown health report."""

from datetime import datetime, timezone
from pathlib import Path


def generate_report(results: list[dict], vault_data: dict) -> str:
    """Build markdown report from check results."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    total_notes = len(vault_data["files"])

    lines = [
        "---",
        f"generated: {now}",
        "type: automated-report",
        "---",
        "",
        "# Vault Health Report",
        "",
        "> [!info] Generated automatically by obsidian-vault-health",
        "",
        "## Summary",
        f"- {total_notes} total notes scanned",
    ]

    for r in results:
        count = len(r.get("items", []))
        lines.append(f"- {count} {r['description'].lower()}")

    lines.append("")

    # Detail sections for each check that found issues
    for r in results:
        items = r.get("items", [])
        if not items:
            continue

        lines.append(f"## {r['description']}")
        lines.append("")

        if r.get("severity") == "error":
            lines.append("> [!danger] Errors found")
        elif r.get("severity") == "warning":
            lines.append("> [!warning] Warnings found")
        else:
            lines.append("> [!info] Informational")
        lines.append("")

        # Build a table from items
        if items:
            # Get all keys from first item to build table headers
            keys = list(items[0].keys())
            headers = " | ".join(k.replace("_", " ").title() for k in keys)
            separator = " | ".join("---" for _ in keys)
            lines.append(f"| {headers} |")
            lines.append(f"| {separator} |")
            for item in items:
                values = " | ".join(str(item.get(k, "")) for k in keys)
                lines.append(f"| {values} |")
            lines.append("")

    return "\n".join(lines)


def write_report(report: str, vault_path: str, output_path: str) -> Path:
    """Write report to the output path within the vault."""
    full_path = Path(vault_path) / output_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(report, encoding="utf-8")
    return full_path
