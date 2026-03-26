"""Check for files with identical body content (SHA-256 hash)."""

CHECK_NAME = "duplicates"
CHECK_DESCRIPTION = "Duplicate content"


def run(vault_data: dict, config: dict) -> dict:
    files = vault_data["files"]

    # Group files by body hash
    by_hash: dict[str, list[str]] = {}
    for path, data in files.items():
        body = data["body"].strip()
        if not body:
            continue
        h = data["body_hash"]
        by_hash.setdefault(h, []).append(path)

    items = []
    for h, paths in sorted(by_hash.items()):
        if len(paths) < 2:
            continue
        paths_sorted = sorted(paths)
        # Report each duplicate group, showing the first file as "original"
        for dup in paths_sorted[1:]:
            items.append({"file": dup, "duplicate_of": paths_sorted[0]})

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "warning",
        "items": items,
        "summary": f"{len(items)} duplicate files found",
    }
