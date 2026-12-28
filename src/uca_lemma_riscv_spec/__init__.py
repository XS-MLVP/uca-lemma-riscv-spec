"""Locate bundled CC-BY-4.0 official RISC-V specification PDFs and package skills."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any

import yaml


_PKG_ROOT = Path(__file__).resolve().parent
_SKILLS_ROOT = _PKG_ROOT / "skills"
PRIMARY_SKILL = "uca-lemma-riscv-spec"
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def spec_root() -> Path:
    """Return the package directory containing index.yaml and pdfs/."""
    return _PKG_ROOT


def pdf_dir() -> Path:
    """Return the directory containing bundled official RISC-V PDFs."""
    return _PKG_ROOT / "pdfs"


def load_index() -> list[dict[str, Any]]:
    """Load the verified specification manifest entries."""
    raw = yaml.safe_load((_PKG_ROOT / "index.yaml").read_text(encoding="utf-8"))
    return list(raw["specs"])


def find_specs(topic: str | None = None) -> list[dict[str, Any]]:
    """Return spec entries matching a topic tag (or all entries if omitted)."""
    entries = load_index()
    if not topic:
        return entries
    needle = topic.strip().lower()
    return [
        entry for entry in entries
        if needle == entry["id"].lower() or needle in [t.lower() for t in entry.get("topics", [])]
    ]


def spec_path(spec_id: str) -> Path:
    """Return the absolute path to one bundled PDF by spec ID."""
    for entry in load_index():
        if entry["id"] == spec_id:
            return pdf_dir() / entry["filename"]
    raise KeyError(f"Unknown RISC-V spec id: {spec_id!r}")


def skill_root() -> Path:
    """Return the package directory containing bundled SKILL.md collections."""
    return _SKILLS_ROOT


def list_skills() -> list[str]:
    """Return sorted names of all skills bundled in this package."""
    if not _SKILLS_ROOT.is_dir():
        return []
    return sorted(
        child.name for child in _SKILLS_ROOT.iterdir()
        if child.is_dir() and (child / "SKILL.md").is_file()
    )


def skill_path(name: str | None = None) -> Path:
    """Return the path to a bundled skill's SKILL.md (defaults to primary skill)."""
    target_name = (name or PRIMARY_SKILL).strip()
    if "/" in target_name or "\\" in target_name or target_name in ("", ".", ".."):
        raise KeyError(f"Invalid skill name: {name!r}")
    path = _SKILLS_ROOT / target_name / "SKILL.md"
    if not path.is_file():
        raise KeyError(f"Unknown skill {target_name!r}; available: {list_skills()}")
    return path


def _parse_markdown_sections(text: str) -> list[tuple[int, int, str]]:
    lines = text.splitlines()
    in_fence = False
    in_frontmatter = bool(lines and lines[0].strip() == "---")
    sections: list[tuple[int, int, str]] = []
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if in_frontmatter:
            if idx > 0 and stripped == "---":
                in_frontmatter = False
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _HEADING_RE.match(line)
        if m:
            sections.append((len(m.group(1)), idx, m.group(2).strip()))
    return sections


def query_skill(name: str | None = None, *, section: str | None = None) -> dict[str, Any]:
    """Return structured skill content or a requested Markdown section."""
    path = skill_path(name)
    text = path.read_text(encoding="utf-8")
    headings = _parse_markdown_sections(text)
    sections_map = {str(i): title for i, (_, _, title) in enumerate(headings, 1)}
    base = {
        "ok": True,
        "package": "uca-lemma-riscv-spec",
        "skill": path.parent.name,
        "available_skills": list_skills(),
        "source": f"skills/{path.parent.name}/SKILL.md",
        "sections": sections_map,
    }
    if section is None:
        return {**base, "content": text}
    key = section.strip()
    matches = [int(key) - 1] if key in sections_map else [
        i for i, (_, _, title) in enumerate(headings) if title == key
    ]
    if len(matches) != 1:
        return {
            **base,
            "ok": False,
            "error": f"Unknown or ambiguous section {section!r}.",
            "next_action": "Choose a section ID or exact heading from 'sections'.",
        }
    idx = matches[0]
    level, start, title = headings[idx]
    lines = text.splitlines(keepends=True)
    end = next((line_no for depth, line_no, _ in headings[idx + 1:] if depth <= level), len(lines))
    return {**base, "section": title, "content": "".join(lines[start:end])}


def read_skill(name: str | None = None, *, section: str | None = None) -> str:
    """Return raw Markdown text for a bundled skill (or a single section)."""
    result = query_skill(name, section=section)
    if not result["ok"]:
        raise KeyError(result["error"])
    return str(result["content"])
