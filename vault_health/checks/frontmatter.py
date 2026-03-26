"""Check for missing required frontmatter tags/fields per folder rules."""

from pathlib import Path

CHECK_NAME = "frontmatter"
CHECK_DESCRIPTION = "Missing required frontmatter"


def run(vault_data: dict, config: dict) -> dict:
    rules = config.get("rules", [])
    files = vault_data["files"]

    items = []
    for rule in rules:
        folder = rule.get("folder", "")
        match_type = rule.get("match", "all_in_folder")
        required_tags = rule.get("required_tags", [])
        required_fields = rule.get("required_fields", [])

        for path, data in sorted(files.items()):
            if not path.startswith(folder + "/"):
                continue

            # "folder_name_equals_file_name" means only check the index note
            # (the note whose stem matches its parent folder name)
            if match_type == "folder_name_equals_file_name":
                file_stem = Path(path).stem
                parent_name = Path(path).parent.name
                if file_stem != parent_name:
                    continue

            fm = data["frontmatter"]
            file_tags = data["tags"]

            missing = []
            for tag in required_tags:
                normalized = tag if tag.startswith("#") else f"#{tag}"
                if normalized not in file_tags:
                    missing.append(tag)

            for field in required_fields:
                if field not in fm or fm[field] is None:
                    missing.append(f"field:{field}")

            if missing:
                items.append({
                    "file": path,
                    "missing": ", ".join(missing),
                    "rule_folder": folder,
                })

    return {
        "name": CHECK_NAME,
        "description": CHECK_DESCRIPTION,
        "severity": "warning",
        "items": items,
        "summary": f"{len(items)} notes with missing frontmatter",
    }
