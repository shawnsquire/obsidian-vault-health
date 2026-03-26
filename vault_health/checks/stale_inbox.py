"""Check for inbox notes older than a threshold."""

from datetime import datetime, timezone

CHECK_NAME = "stale_inbox"
CHECK_DESCRIPTION = "Stale inbox items"


def run(vault_data: dict, config: dict) -> dict:
    inbox_folder = config.get("inbox_folder", "01 - Inbox")
    max_age_days = config.get("max_age_days", 14)
    files = vault_data["files"]
    now = datetime.now(timezone.utc)

    items = []
    for path, data in sorted(files.items()):
        if not path.startswith(inbox_folder + "/"):
            continue
        age_days = (now - data["mtime"]).days
        if age_days > max_age_days:
            items.append({
                "file": path,
                "age_days": age_days,
                "last_modified": data["mtime"].strftime("%Y-%m-%d"),
            })

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "warning",
        "items": items,
        "summary": f"{len(items)} stale inbox items (> {max_age_days} days)",
    }
