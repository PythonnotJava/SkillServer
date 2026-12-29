---
name: skill-router
description: Integrate or troubleshoot SkillRegistry, SkillRouter, and SkillInjector in Python. Use for SKILL.md discovery, project skill loading, tool schema normalization, relevance scoring, and prompt injection.
---

# Skill routing in Python

The [registry](skill_registry.py) discovers skills, the [router](skill_router.py) ranks candidates, and the [injector](skill_injector.py) assembles the selected instructions and function schemas. The host application executes the functions.

## Load a skill pool

Run this example from the repository root with PyYAML installed.

```python
from SKILLS.skill_router import SkillInjector, SkillRegistry

registry = SkillRegistry("SKILLS")
pool = [s.to_dict() for s in registry.list_installed() if s.is_active]
injector = SkillInjector(registry)
result = injector.inject("Compile a Typst paper with a bibliography", pool)
for match in result.matched:
    print(match.skill_name, match.score, match.match_reason)
```

- Each immediate child of the skills directory needs a `SKILL.md`. Use its YAML `name` and `description` for discovery. Local description overrides in `.skill_meta.json` take precedence.
- `list_project_skills(work_dir)` scans `.toolshell/skills`. Only add project instructions the host trusts. Keep skill IDs unique across the combined pool.
- `install_from_directory` and `import_from_zip` install a single skill. Check the destination for existing content and inspect the source before replacing an installation.

## Route a turn

Reuse one injector within a conversation. Pass recent context as a list of short strings. Check `result.is_empty` before appending `result.system_prompt`. Merge `result.tools` by function name and retain `result.source_mapping` for dispatch. Resolve conflicts explicitly when two skills advertise the same name.

The router uses direct name matches, keyword overlap, and optional cosine similarity. The default threshold is 0.2, with at most ten ranked matches. An embedding callback receives text and returns a numeric vector. Avoid sending private context to an external provider without authorization.

Call `pin_skill(id)` after a skill is used if follow-up turns depend on it. Call `clear_pins()` between conversations and `clear_cache()` after editing prompts. Empty input and `force_all=True` inject the supplied pool, so filter inactive or untrusted entries first.

## Diagnose unexpected routing

1. Check the discovered name, description, path, activation state, and tool count.
2. Compare the same request with and without context and pins. Inspect the score and reason.
3. Confirm that the requested method is registered by the host. A function declaration alone cannot execute a tool.
4. Test a related request and an unrelated one after changing metadata.
