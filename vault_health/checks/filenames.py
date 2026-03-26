"""Check for illegal characters in filenames."""

import re

CHECK_NAME = "filenames"
CHECK_DESCRIPTION = "Filename hygiene issues"


def run(vault_data: dict, config: dict) -> dict:
    pattern_str = config.get("illegal_pattern", r'[\\/*?:"<>|]')
    pattern = re.compile(pattern_str)
    files = vault_data["files"]

    items = []
    for path in sorted(files.keys()):
        filename = path.rsplit("/", 1)[-1] if "/" in path else path
        matches = pattern.findall(filename)
        if matches:
            items.append({
                "file": path,
                "illegal_chars": "".join(sorted(set(matches))),
            })

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "error",
        "items": items,
        "summary": f"{len(items)} files with illegal characters",
    }
