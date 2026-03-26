"""Single-pass vault scanner that builds data structures for all checks."""

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?\n)---\n", re.DOTALL)


def _parse_frontmatter(content: str) -> tuple[dict, str]:
    """Split frontmatter from body. Returns (metadata_dict, body_text)."""
    m = FRONTMATTER_RE.match(content)
    if not m:
        return {}, content

    raw_fm = m.group(1)
    body = content[m.end():]
    try:
        fm = yaml.safe_load(raw_fm)
        if not isinstance(fm, dict):
            fm = {}
    except yaml.YAMLError:
        fm = {}
    return fm, body


def _extract_tags(fm: dict, body: str) -> list[str]:
    """Extract tags from frontmatter and inline #tags."""
    tags = []
    # Frontmatter tags
    fm_tags = fm.get("tags", [])
    if isinstance(fm_tags, str):
        fm_tags = [fm_tags]
    if isinstance(fm_tags, list):
        for t in fm_tags:
            if isinstance(t, str):
                tag = t.strip().lstrip("#")
                if tag:
                    tags.append(f"#{tag}")

    # Inline tags (simple extraction)
    for m in re.finditer(r"(?:^|\s)#([a-zA-Z][a-zA-Z0-9_/-]*)", body):
        tag = f"#{m.group(1)}"
        if tag not in tags:
            tags.append(tag)
    return tags


def _resolve_wikilink(link_target: str, all_stems: dict[str, str]) -> str | None:
    """Resolve a wikilink target to a file path.

    Obsidian resolves [[Name]] by matching the stem (filename without .md).
    Handles paths like [[folder/Name]] and strips heading/block refs.
    """
    # Strip heading/block references
    target = link_target.split("#")[0].strip()
    if not target:
        return None

    # If it's a path with /, try exact match first
    if "/" in target:
        # Try as relative path
        if target in all_stems:
            return all_stems[target]
        # Try just the stem part
        target = target.rsplit("/", 1)[-1]

    return all_stems.get(target)


def scan_vault(vault_path: str, exclude_folders: list[str]) -> dict:
    """Scan all .md files in the vault, building data for checks.

    Returns:
        {
            "files": {rel_path: {frontmatter, body, links, tags, size, mtime, body_hash}},
            "backlinks": {target_rel_path: set of source_rel_paths},
            "all_paths": set of all relative file paths,
            "all_stems": {stem: rel_path} for wikilink resolution,
            "non_md_files": {rel_path: size} for non-markdown files,
        }
    """
    root = Path(vault_path)
    exclude_set = set(exclude_folders)

    files: dict[str, dict] = {}
    all_stems: dict[str, str] = {}
    non_md_files: dict[str, int] = {}

    # First pass: collect all .md files and their stems for link resolution
    md_paths: list[Path] = []
    for p in root.rglob("*"):
        if p.name.startswith("."):
            continue
        rel = str(p.relative_to(root))

        # Skip excluded folders
        top_folder = rel.split("/")[0]
        if top_folder.startswith(".") or top_folder in exclude_set:
            continue

        if p.is_file():
            if p.suffix == ".md":
                md_paths.append(p)
                stem = p.stem
                # For ambiguous stems, first-found wins (matches Obsidian "shortest path" heuristic loosely)
                if stem not in all_stems:
                    all_stems[stem] = rel
                # Also register full relative path without extension
                path_stem = rel.removesuffix(".md")
                all_stems[path_stem] = rel
            else:
                non_md_files[rel] = p.stat().st_size

    # Second pass: parse each .md file
    for p in md_paths:
        rel = str(p.relative_to(root))
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        stat = p.stat()
        fm, body = _parse_frontmatter(content)
        tags = _extract_tags(fm, body)
        raw_links = WIKILINK_RE.findall(body)

        body_hash = hashlib.sha256(body.strip().encode()).hexdigest()

        files[rel] = {
            "frontmatter": fm,
            "body": body,
            "raw_links": raw_links,
            "tags": tags,
            "size": stat.st_size,
            "mtime": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc),
            "body_hash": body_hash,
        }

    # Build backlink index
    backlinks: dict[str, set[str]] = {}
    for src_path, file_data in files.items():
        for raw_link in file_data["raw_links"]:
            resolved = _resolve_wikilink(raw_link, all_stems)
            if resolved:
                backlinks.setdefault(resolved, set()).add(src_path)

    all_paths = set(files.keys())

    return {
        "files": files,
        "backlinks": backlinks,
        "all_paths": all_paths,
        "all_stems": all_stems,
        "non_md_files": non_md_files,
    }
