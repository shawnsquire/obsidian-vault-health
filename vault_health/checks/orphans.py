"""Check for notes with zero inbound links."""

CHECK_NAME = "orphans"
CHECK_DESCRIPTION = "Orphaned notes (no inbound links)"


def run(vault_data: dict, config: dict) -> dict:
    backlinks = vault_data["backlinks"]
    files = vault_data["files"]

    items = []
    for path, data in sorted(files.items()):
        if path not in backlinks or len(backlinks[path]) == 0:
            folder = path.rsplit("/", 1)[0] if "/" in path else "(root)"
            mtime = data["mtime"].strftime("%Y-%m-%d")
            items.append({"file": path, "folder": folder, "last_modified": mtime})

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "warning",
        "items": items,
        "summary": f"{len(items)} orphaned notes found",
    }
