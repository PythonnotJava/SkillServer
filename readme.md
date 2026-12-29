# SkillServer

A collection of six reusable skills for coding assistants. Each folder in [SKILLS](SKILLS) contains an English `SKILL.md` with a YAML name and description. Copy the entire skill folder to keep its examples, references, and optional runtime together.

## Choose a skill

| Skill | When to use it | Included resources |
| --- | --- | --- |
| [Gurobi Expert](SKILLS/gurobi-expert/SKILL.md) | Formulate, solve, and diagnose optimization models | 16 reference guides, 12 Python templates, and a diagnostic script |
| [Schedule](SKILLS/schedule-skill/SKILL.md) | Maintain a prioritized project backlog in Markdown | Python executor and six task tools |
| [Skill Router](SKILLS/skill-router/SKILL.md) | Discover skills, score requests, and assemble prompts | Python registry, router, and injector |
| [System Detection](SKILLS/system-detection/SKILL.md) | Diagnose OS, interpreter, PATH, and connectivity issues | Python detector and six environment tools |
| [ToolShell](SKILLS/toolshell/SKILL.md) | Operate on project files and recall project decisions | Seven tool definitions, a command runner, and SQLite memory |
| [Typst Guide](SKILLS/typst-guide-skill/SKILL.md) | Author, compile, and debug Typst documents | 13 examples, sample data, CLI recipes, and three optional tool definitions |

## Use the skills

For a host that discovers `SKILL.md` files, install the selected directory in its configured skills location. Keep the directory name unchanged. A host that loads a ZIP should receive one skill with `SKILL.md` at the archive root or inside a single enclosing directory.

The Markdown guides can be read independently. Function definitions in `tools.json` describe an interface. A host must bind each function to an implementation before calling it. Review executable code and local permissions when installing skills.

### Python discovery

From the repository root, use Python 3.10 or later and install the router dependency in your development environment.

```sh
python -m pip install -r SKILLS/skill-router/requirements.txt
```

```python
from SKILLS.skill_router import SkillInjector, SkillRegistry

registry = SkillRegistry("SKILLS")
skills = [skill.to_dict() for skill in registry.list_installed()]
result = SkillInjector(registry).inject("Compile a Typst paper with a bibliography", skills)
print([item.skill_name for item in result.matched])
```

The registry reads YAML metadata for both installed and project skills. A local description in `.skill_meta.json` can override the bundled description. The injector skips disabled skills and sends the Markdown body without the YAML header. Existing Python imports using `SKILLS.skill_router` and `SKILLS.system_detection.runtime` remain available.

### Optional dependencies

- Gurobi examples use `gurobipy` and a suitable Gurobi license. Matrix examples also use NumPy and SciPy.
- Run Typst examples from [the guide directory](SKILLS/typst-guide-skill) with the Typst CLI. Use `--root assets` for shared data and bibliography files. Generated PDFs are excluded from the repository.
- The ToolShell chat binding uses the `openai` Python package and a project-local `memory.json`. Only enable command execution in a trusted environment. Keep local credentials and memory databases out of version control.

## Contribute a skill

Create `SKILLS/my-skill/SKILL.md` with a lowercase, hyphenated directory name and a short description that says when the skill is useful.

```markdown
---
name: my-skill
description: Compare project release notes with a changelog before publishing a version.
---

# Release note review

Compare the version, date, and user-visible changes. Flag any mismatches and link to the relevant entries.
```

Use relative links for supporting files. Keep instructions specific to the task. Validate the catalog, local links, tool definitions, and Python integrations before pushing.

```sh
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
