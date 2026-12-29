"""Catalog checks and local integration tests. No model or network access required."""

import json
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from SKILLS.skill_router import SkillInjector, SkillRegistry
from SKILLS.skill_router.frontmatter import read_skill
from SKILLS.system_detection.runtime import SystemDetector
from SKILLS.toolshell.runtime.executor import Executor
from SKILLS.toolshell.runtime.memory import MemoryManager

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "SKILLS"


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.registry = SkillRegistry(str(SKILLS))
        self.pool = [skill.to_dict() for skill in self.registry.list_installed()]

    def test_structure_and_metadata(self):
        paths = set(SKILLS.glob("*/SKILL.md"))
        self.assertTrue(paths)
        self.assertEqual(paths, set(SKILLS.rglob("SKILL.md")))
        self.assertEqual(len(paths), len(self.pool))
        catalog = (ROOT / "readme.md").read_text(encoding="utf-8")
        for path in paths:
            with self.subTest(path=path):
                fields, body = read_skill(path, strict=True)
                name = fields["name"]
                self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertLessEqual(len(name), 64)
                self.assertEqual(name, path.parent.name)
                description = fields["description"]
                self.assertIsInstance(description, str)
                self.assertTrue(0 < len(description.strip()) <= 1024)
                self.assertNotRegex(description, r"[<>]")
                self.assertTrue(body.strip())
                self.assertIn(path.relative_to(ROOT).as_posix(), catalog)
                skill = next(s for s in self.pool if s["name"] == name)
                self.assertEqual(skill["description"], description)
                self.assertEqual(self.registry.load_skill_prompt(skill), body)

    def test_local_links(self):
        for doc in [ROOT / "readme.md", *SKILLS.rglob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith(("https://", "http://", "#")):
                    continue
                with self.subTest(doc=doc, link=link):
                    target = (doc.parent / link.split("#")[0]).resolve()
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists())

    def test_tool_contracts(self):
        names = set()
        for skill in self.pool:
            path = Path(skill["path"]) / "tools.json"
            if not path.is_file():
                continue
            raw = json.loads(path.read_text(encoding="utf-8"))
            tools = self.registry.load_skill_tools(skill)
            self.assertTrue(tools)
            self.assertEqual(len(tools), len(raw))
            self.assertEqual(len(tools), skill["tool_count"])
            for tool in tools:
                fn = tool["function"]
                with self.subTest(tool=fn["name"]):
                    self.assertEqual(tool["type"], "function")
                    self.assertNotIn(fn["name"], names)
                    names.add(fn["name"])
                    self.assertTrue(fn["description"].strip())
                    schema = fn["parameters"]
                    self.assertEqual(schema["type"], "object")
                    self.assertTrue(
                        set(schema.get("required", [])) <= set(schema["properties"])
                    )

    def test_routing_and_import_compatibility(self):
        injector = SkillInjector(self.registry)
        examples = {
            "Compile a Typst paper with a bibliography": "typst-guide-skill",
            "Gurobi MIP": "gurobi-expert",
            "Task backlog": "schedule-skill",
            "系统检测": "system-detection",
            "技能路由": "skill-router",
            "ToolShell": "toolshell",
        }
        with redirect_stdout(StringIO()):
            for request, expected in examples.items():
                with self.subTest(request=request):
                    result = injector.inject(request, self.pool)
                    self.assertEqual(result.matched[0].skill_name, expected)
                    self.assertNotIn("description: ", result.system_prompt)
            disabled = [dict(s, is_active=False) for s in self.pool]
            self.assertTrue(injector.inject("Typst", disabled, force_all=True).is_empty)

    def test_project_metadata_and_legacy_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / ".toolshell" / "skills"
            folder = root / "example"
            folder.mkdir(parents=True)
            path = folder / "SKILL.md"
            path.write_text(
                "---\nname: example\ndescription: >-\n  Review a\n  release.\n---\n# Guide\n",
                encoding="utf-8",
            )
            registry = SkillRegistry(str(root))
            self.assertEqual(
                registry.list_project_skills(tmp)[0].description, "Review a release."
            )
            registry.set_active("example", False)
            registry.set_description("example", "Local override")
            skill = registry.list_installed()[0]
            self.assertFalse(skill.is_active)
            self.assertEqual(skill.description, "Local override")
            path.write_text("# Older instructions", encoding="utf-8")
            self.assertEqual(read_skill(path), ({}, "# Older instructions"))
            with self.assertRaises(ValueError):
                read_skill(path, strict=True)


class RuntimeTests(unittest.TestCase):
    def test_detector(self):
        detector = SystemDetector()
        self.assertTrue(
            detector._is_in_path("python") or detector._is_in_path("python3")
        )
        for task in ("list processes", "查看进程"):
            result = detector.recommend_commands(task)
            self.assertIn(result["recommended"], ("tasklist", "ps aux"))

    def test_project_schedule_and_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            memory = MemoryManager(root, {})
            try:
                executor = Executor(root, memory)

                def call(name, **kwargs):
                    response = json.loads(executor.run(name, kwargs))
                    self.assertEqual(response["status"], "ok", response)
                    return response

                call("schedule_load")
                call("schedule_add_task", task="Review Done column", priority="P1")
                call("schedule_update", task_match="Review", new_priority="P0")
                self.assertEqual(call("schedule_load")["pending_count"], 1)
                call("schedule_complete", task_match="Review")
                self.assertEqual(call("schedule_load")["completed_count"], 1)
                path = root / "SCHEDULE.md"
                schedule = path.read_text(encoding="utf-8")
                self.assertIn("Completed on", schedule)
                path.write_text(
                    schedule + "- [x] Old item — 完成于 2001-01-01\n", encoding="utf-8"
                )
                self.assertEqual(call("schedule_archive", days=7)["archived_count"], 1)
                self.assertIn(
                    "Old item",
                    (root / "SCHEDULE_ARCHIVE.md").read_text(encoding="utf-8"),
                )
                call(
                    "toolshell_write", path="hello.txt", mode="create", content="Hello"
                )
                self.assertEqual(
                    call("toolshell_read", path="hello.txt")["content"], "Hello"
                )
                memory.store("Keep release notes in Markdown")
                self.assertTrue(memory.recall("Markdown"))
            finally:
                memory.db.close()


if __name__ == "__main__":
    unittest.main()
