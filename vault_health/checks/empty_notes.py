"""Check for notes with minimal body content."""

CHECK_NAME = "empty_notes"
CHECK_DESCRIPTION = "Empty or stub notes"


def run(vault_data: dict, config: dict) -> dict:
    min_chars = config.get("min_body_chars", 50)
    files = vault_data["files"]

    items = []
    for path, data in sorted(files.items()):
        body_len = len(data["body"].strip())
        if body_len < min_chars:
            items.append({"file": path, "body_chars": body_len})

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "warning",
        "items": items,
        "summary": f"{len(items)} empty/stub notes found (< {min_chars} chars)",
    }
