"""Parse a leading YAML block and keep legacy Markdown usable."""

from pathlib import Path

import yaml


def read_skill(path: Path, *, strict: bool = False) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip() != "---":
        if strict:
            raise ValueError(f"{path} needs YAML frontmatter at the start")
        return {}, text

    for index, line in enumerate(lines[1:], 1):
        if line.rstrip() != "---":
            continue
        try:
            fields = yaml.safe_load("".join(lines[1:index]))
        except yaml.YAMLError as exc:
            if strict:
                raise ValueError(f"{path} has invalid YAML") from exc
            break
        if isinstance(fields, dict):
            return fields, "".join(lines[index + 1 :]).lstrip()
        break

    if strict:
        raise ValueError(f"{path} needs a YAML mapping and closing delimiter")
    return {}, text


def skill_identity(path: Path) -> tuple[str, str]:
    fields, _ = read_skill(path)
    name = fields.get("name")
    description = fields.get("description")
    return (
        name.strip() if isinstance(name, str) and name.strip() else path.parent.name,
        description.strip() if isinstance(description, str) else "",
    )
