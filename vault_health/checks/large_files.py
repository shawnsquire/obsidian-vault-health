"""Check for large non-markdown files exceeding a size threshold."""

CHECK_NAME = "large_files"
CHECK_DESCRIPTION = "Large files"


def run(vault_data: dict, config: dict) -> dict:
    threshold_bytes = config.get("threshold_mb", 5) * 1024 * 1024
    include_ext = set(config.get("include_extensions", []))
    non_md = vault_data["non_md_files"]

    items = []
    for path, size in sorted(non_md.items()):
        if include_ext:
            ext = path.rsplit(".", 1)[-1].lower() if "." in path else ""
            if ext not in include_ext:
                continue
        if size >= threshold_bytes:
            size_mb = round(size / (1024 * 1024), 1)
            items.append({"file": path, "size_mb": size_mb})

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "info",
        "items": items,
        "summary": f"{len(items)} files exceed {config.get('threshold_mb', 5)} MB",
    }
