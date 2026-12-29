"""Discover, install, and configure global and project skills."""

import json
import shutil
import zipfile
import hashlib
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, asdict

from .frontmatter import read_skill, skill_identity


@dataclass
class Skill:
    """A discovered skill and its installation settings."""

    id: str
    name: str
    description: str
    path: str
    tool_count: int
    is_active: bool = True
    is_built_in: bool = False
    installed_at: str = ""
    sort_index: int = 0
    is_project_level: bool = False

    def to_dict(self) -> Dict:
        return asdict(self)


class SkillRegistry:
    """Manage single-skill directories and optional local metadata."""

    PROJECT_SKILLS_REL_PATH = ".toolshell/skills"

    def __init__(self, skills_path: str = ""):
        self.skills_path = Path(skills_path) if skills_path else None

    def get_skills_dir(self) -> Path:
        """Return the configured skills directory, creating it if necessary."""
        if self.skills_path:
            skills_dir = self.skills_path
        else:
            skills_dir = Path.cwd() / "SKILLS"

        skills_dir.mkdir(parents=True, exist_ok=True)
        return skills_dir

    def list_installed(self) -> List[Skill]:
        """Discover immediate children and sort by configured order and installation time."""
        skills_dir = self.get_skills_dir()
        skills = []

        if not skills_dir.exists():
            return skills

        for entity in skills_dir.iterdir():
            if entity.is_dir():
                skill = self._load_skill_from_dir(entity)
                if skill:
                    skills.append(skill)

        skills.sort(
            key=lambda s: (s.sort_index, -self._parse_timestamp(s.installed_at))
        )
        return skills

    def list_project_skills(self, work_dir: str) -> List[Skill]:
        """Load project skills from .toolshell/skills with project-scoped IDs."""
        if not work_dir:
            return []

        skills_dir = Path(work_dir) / ".toolshell" / "skills"
        if not skills_dir.exists():
            return []

        skills = []
        for entity in skills_dir.iterdir():
            if not entity.is_dir():
                continue

            skill_md = entity / "SKILL.md"
            if not skill_md.exists():
                continue

            name, description = skill_identity(skill_md)

            tool_count = self._count_tools(entity / "tools.json")

            try:
                installed_at = datetime.fromtimestamp(
                    skill_md.stat().st_mtime
                ).isoformat()
            except OSError:
                installed_at = datetime.now().isoformat()

            skills.append(
                Skill(
                    id=f"project:{entity.name}",
                    name=name,
                    description=description,
                    path=str(entity),
                    tool_count=tool_count,
                    is_active=True,
                    installed_at=installed_at,
                    sort_index=0,
                    is_project_level=True,
                )
            )

        skills.sort(key=lambda s: s.name)
        return skills

    def _destination(self, name: str) -> Path:
        root = self.get_skills_dir().resolve()
        if not name.strip() or name in {".", ".."} or any(c in name for c in "/\\:"):
            raise ValueError("Expected a single skill directory name")
        target = root / name
        if target.is_symlink() or target.resolve().parent != root:
            raise ValueError("Invalid skill destination")
        return target

    def import_from_zip(self, zip_path: str) -> Skill:
        """Install a ZIP with SKILL.md at its root or inside one enclosing directory."""
        zip_file = Path(zip_path)
        if not zip_file.exists():
            raise FileNotFoundError(f"ZIP file not found: {zip_path}")

        with zipfile.ZipFile(zip_file, "r") as zf:
            common_prefix = self._detect_common_prefix(zf.namelist())

            has_skill_md = any(
                self._strip_prefix(name, common_prefix) == "SKILL.md"
                for name in zf.namelist()
                if not name.endswith("/")
            )

            if not has_skill_md:
                raise ValueError("Missing SKILL.md at the archive root")

            skill_name = zip_file.stem
            skill_id = self._generate_id()
            skill_dir = self._destination(skill_name)
            for member in zf.namelist():
                relative = self._strip_prefix(member, common_prefix)
                parts = relative.split("/")
                if relative.startswith("/") or ".." in parts or ":" in relative:
                    raise ValueError(
                        "Expected a relative path inside the skill archive"
                    )

            if skill_dir.exists():
                shutil.rmtree(skill_dir)
            skill_dir.mkdir(parents=True)

            for name in zf.namelist():
                if name.endswith("/"):
                    continue
                rel_path = self._strip_prefix(name, common_prefix)
                if not rel_path:
                    continue
                out_path = skill_dir / rel_path
                out_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(name) as src, open(out_path, "wb") as dst:
                    dst.write(src.read())

        meta = {
            "id": skill_id,
            "installed_at": datetime.now().isoformat(),
            "is_active": True,
            "sort_index": self._next_sort_index(),
        }
        meta_file = skill_dir / ".skill_meta.json"
        meta_file.write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        skill = self._load_skill_from_dir(skill_dir)
        if not skill:
            raise RuntimeError("Could not load the installed skill")
        return skill

    def install_from_directory(
        self, source_dir: str, name: Optional[str] = None
    ) -> Skill:
        """Copy a standalone skill without carrying over local installation settings."""
        src = Path(source_dir)
        if not src.exists():
            raise FileNotFoundError(f"Source directory not found: {source_dir}")

        src_skill_md = src / "SKILL.md"
        if not src_skill_md.exists():
            raise FileNotFoundError(f"Source directory lacks SKILL.md: {source_dir}")

        skill_name = name.strip() if name and name.strip() else src.name
        skill_id = self._generate_id()
        skill_dir = self._destination(skill_name)
        resolved = src.resolve()
        if resolved.is_relative_to(skill_dir) or skill_dir.is_relative_to(resolved):
            raise ValueError("Source and destination directories must be separate")

        if skill_dir.exists():
            shutil.rmtree(skill_dir)
        skill_dir.mkdir(parents=True)

        for item in src.rglob("*"):
            rel = item.relative_to(src)
            if str(rel) == ".skill_meta.json" or "__pycache__" in rel.parts:
                continue
            out_path = skill_dir / rel
            if item.is_dir():
                out_path.mkdir(parents=True, exist_ok=True)
            elif item.is_file():
                out_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, out_path)

        meta = {
            "id": skill_id,
            "installed_at": datetime.now().isoformat(),
            "is_active": True,
            "sort_index": self._next_sort_index(),
        }
        meta_file = skill_dir / ".skill_meta.json"
        meta_file.write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        skill = self._load_skill_from_dir(skill_dir)
        if not skill:
            raise RuntimeError("Could not load the installed skill")
        return skill

    def remove(self, skill_id: str):
        skills = self.list_installed()
        skill = next((s for s in skills if s.id == skill_id), None)
        if not skill:
            raise ValueError("Skill not found")

        skill_dir = Path(skill.path)
        if skill_dir.exists():
            shutil.rmtree(skill_dir)

    def set_active(self, skill_id: str, active: bool):
        skills = self.list_installed()
        skill = next((s for s in skills if s.id == skill_id), None)
        if not skill:
            raise ValueError("Skill not found")

        meta_file = Path(skill.path) / ".skill_meta.json"
        meta = (
            json.loads(meta_file.read_text(encoding="utf-8"))
            if meta_file.exists()
            else {}
        )
        meta["is_active"] = active
        meta_file.write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def set_description(self, skill_id: str, description: str):
        skills = self.list_installed()
        skill = next((s for s in skills if s.id == skill_id), None)
        if not skill:
            raise ValueError("Skill not found")

        meta_file = Path(skill.path) / ".skill_meta.json"
        if meta_file.exists():
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        else:
            meta = {
                "id": skill.id,
                "installed_at": skill.installed_at,
                "is_active": skill.is_active,
                "sort_index": skill.sort_index,
            }
        meta["description"] = description
        meta_file.write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def reorder(self, ordered_ids: List[str]):
        """Assign sort indices in the given ID order."""
        skills = self.list_installed()
        by_id = {s.id: s for s in skills}

        for i, skill_id in enumerate(ordered_ids):
            skill = by_id.get(skill_id)
            if not skill:
                continue

            meta_file = Path(skill.path) / ".skill_meta.json"
            if meta_file.exists():
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
            else:
                meta = {
                    "id": skill.id,
                    "installed_at": skill.installed_at,
                    "is_active": skill.is_active,
                }
            meta["sort_index"] = i
            meta_file.write_text(
                json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
            )

    def load_skill_prompt(self, skill: Dict) -> str:
        """Return the Markdown instructions without the YAML header."""
        skill_path = Path(skill.get("path", ""))
        skill_md = skill_path / "SKILL.md"
        if not skill_md.exists():
            return ""
        return read_skill(skill_md)[1]

    def load_skill_tools(self, skill: Dict) -> List[Dict]:
        """Normalize arrays, tools wrappers, and individual functions to nested schemas."""
        skill_path = Path(skill.get("path", ""))
        tools_json = skill_path / "tools.json"
        if not tools_json.exists():
            return []

        try:
            content = tools_json.read_text(encoding="utf-8")
            if not content.strip():
                return []

            decoded = json.loads(content)

            raw_list = None
            if isinstance(decoded, list):
                raw_list = decoded
            elif isinstance(decoded, dict):
                inner = decoded.get("tools")
                if isinstance(inner, list):
                    raw_list = inner
                elif any(k in decoded for k in ["function", "name", "type"]):
                    raw_list = [decoded]

            if raw_list is None:
                print(
                    f"[SKILL] {skill.get('name')} has an unsupported tools.json format"
                )
                return []

            result = []
            for item in raw_list:
                if not isinstance(item, dict):
                    continue
                normalized = self._normalize_tool_def(item)
                if normalized:
                    result.append(normalized)

            return result
        except Exception as e:
            print(f"[SKILL] {skill.get('name')} could not load tools.json: {e}")
            return []

    def _load_skill_from_dir(self, dir_path: Path) -> Optional[Skill]:
        skill_md = dir_path / "SKILL.md"
        if not skill_md.exists():
            return None

        skill_id = dir_path.name
        is_active = True
        installed_at = datetime.fromtimestamp(skill_md.stat().st_mtime).isoformat()
        sort_index = 0
        name, description = skill_identity(skill_md)

        meta_file = dir_path / ".skill_meta.json"
        if meta_file.exists():
            try:
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                skill_id = meta.get("id", skill_id)
                is_active = meta.get("is_active", True)
                sort_index = meta.get("sort_index", 0)
                description = meta.get("description", "").strip() or description
                installed_at = meta.get("installed_at", installed_at)
            except (OSError, ValueError, TypeError, AttributeError):
                pass

        tool_count = self._count_tools(dir_path / "tools.json")

        return Skill(
            id=skill_id,
            name=name,
            description=description,
            path=str(dir_path),
            tool_count=tool_count,
            is_active=is_active,
            installed_at=installed_at,
            sort_index=sort_index,
        )

    def _count_tools(self, tools_json: Path) -> int:
        if not tools_json.exists():
            return 0

        try:
            content = tools_json.read_text(encoding="utf-8")
            if not content.strip():
                return 0

            decoded = json.loads(content)
            if isinstance(decoded, list):
                return len(decoded)
            elif isinstance(decoded, dict):
                inner = decoded.get("tools")
                if isinstance(inner, list):
                    return len(inner)
                elif any(k in decoded for k in ["function", "name", "type"]):
                    return 1
            return 0
        except (OSError, ValueError):
            return 0

    def _normalize_tool_def(self, tool: Dict) -> Optional[Dict]:
        fn = tool.get("function")
        if isinstance(fn, dict) and isinstance(fn.get("name"), str):
            return tool

        if isinstance(tool.get("name"), str):
            return {
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool.get("description", ""),
                    "parameters": tool.get(
                        "parameters", {"type": "object", "properties": {}}
                    ),
                },
            }

        return None

    def _detect_common_prefix(self, namelist: List[str]) -> str:
        prefix = None
        for name in namelist:
            if name.endswith("/"):
                continue
            name = name.replace("\\", "/")
            slash = name.find("/")
            if slash < 0:
                return ""
            top = name[: slash + 1]
            if prefix is None:
                prefix = top
            elif prefix != top:
                return ""
        return prefix or ""

    def _strip_prefix(self, name: str, prefix: str) -> str:
        normalized = name.replace("\\", "/")
        if prefix and normalized.startswith(prefix):
            return normalized[len(prefix) :]
        return normalized

    def _generate_id(self) -> str:
        return hashlib.md5(f"{datetime.now().isoformat()}".encode()).hexdigest()[:16]

    def _next_sort_index(self) -> int:
        skills = self.list_installed()
        if not skills:
            return 0
        return max(s.sort_index for s in skills) + 1

    def _parse_timestamp(self, timestamp: str) -> float:
        try:
            return datetime.fromisoformat(timestamp).timestamp()
        except (TypeError, ValueError, OverflowError):
            return 0.0
