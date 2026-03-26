"""Check for wikilinks pointing to nonexistent files."""

CHECK_NAME = "broken_links"
CHECK_DESCRIPTION = "Broken links (target does not exist)"


def run(vault_data: dict, config: dict) -> dict:
    files = vault_data["files"]
    all_stems = vault_data["all_stems"]

    items = []
    for src_path, data in sorted(files.items()):
        for raw_link in data["raw_links"]:
            target = raw_link.split("#")[0].strip()
            if not target:
                continue
            # Try to resolve
            resolved = None
            if "/" in target:
                if target in all_stems:
                    resolved = all_stems[target]
                else:
                    stem = target.rsplit("/", 1)[-1]
                    resolved = all_stems.get(stem)
            else:
                resolved = all_stems.get(target)

            if resolved is None:
                items.append({"source": src_path, "broken_link": raw_link})

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "error",
        "items": items,
        "summary": f"{len(items)} broken links found",
    }
