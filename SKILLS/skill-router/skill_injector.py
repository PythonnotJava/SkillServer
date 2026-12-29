"""Assemble a prompt and function definitions for a conversation turn."""

from typing import List, Dict, Optional
from dataclasses import dataclass

from .skill_router import SkillRouter, ScoredSkill
from .skill_registry import SkillRegistry


@dataclass
class SkillInjection:
    """Selected skills, prompt text, function definitions, and their sources."""

    matched: List[ScoredSkill]

    system_prompt: str

    tools: List[Dict]

    source_mapping: Dict[str, str]

    @property
    def is_empty(self) -> bool:
        return len(self.matched) == 0

    @property
    def is_not_empty(self) -> bool:
        return len(self.matched) > 0

    @property
    def skill_count(self) -> int:
        return len(self.matched)


EMPTY_INJECTION = SkillInjection(
    matched=[],
    system_prompt="",
    tools=[],
    source_mapping={},
)


class SkillInjector:
    """Reuse one injector per conversation to retain pins and cache instructions."""

    def __init__(
        self,
        registry: SkillRegistry,
        embedding_func: Optional[callable] = None,
        source: str = "SkillInjector",
    ):
        self.registry = registry
        self.embedding_func = embedding_func
        self.source = source

        self._router = SkillRouter(embedding_func=embedding_func)

        self._prompt_cache: Dict[str, str] = {}

    def inject(
        self,
        user_input: str,
        skill_pool: List[Dict],
        context: List[str] = None,
        force_all: bool = False,
    ) -> SkillInjection:
        """Return a prompt and tool set for active matches. Empty input loads the active pool."""
        skill_pool = [s for s in skill_pool if s.get("is_active", True)]
        if not skill_pool:
            return EMPTY_INJECTION

        context = context or []

        skill_prompts = self._load_prompts(skill_pool)

        if force_all or not user_input:
            matched = [
                ScoredSkill(
                    skill_id=s["id"],
                    skill_name=s["name"],
                    score=1.0,
                    match_reason="forced" if force_all else "empty request",
                )
                for s in skill_pool
            ]
            self._log_injection(matched, full_mode=True)
        else:
            matched = self._router.resolve(
                user_input=user_input,
                recent_context=context,
                all_skills=skill_pool,
                skill_prompts=skill_prompts,
            )

            if not matched:
                print(f"[{self.source}] No matching skills")
                return EMPTY_INJECTION

        tools = []
        source_mapping = {}
        prompt_parts = []

        for scored in matched:
            skill = next((s for s in skill_pool if s["id"] == scored.skill_id), None)
            if not skill:
                continue

            skill_tools = self.registry.load_skill_tools(skill)
            for tool in skill_tools:
                name = tool.get("function", {}).get("name", "")
                if name:
                    source_mapping[name] = f"Skill:{skill['name']}"
            tools.extend(skill_tools)

            prompt = skill_prompts.get(skill["id"], "")
            if prompt:
                path_line = (
                    f"> Skill directory: {skill.get('path', '')}\n"
                    if skill.get("path")
                    else ""
                )
                prompt_parts.append(
                    f"\n\n---\n# Skill: {skill['name']}\n{path_line}\n{prompt}"
                )

        return SkillInjection(
            matched=matched,
            system_prompt="".join(prompt_parts),
            tools=tools,
            source_mapping=source_mapping,
        )

    def pin_skill(self, skill_id: str):
        """Keep a used skill available for follow-up turns."""
        self._router.pin_skill(skill_id)

    def clear_pins(self):
        """Clear conversation state before starting another session."""
        self._router.clear_pins()

    def clear_cache(self):
        """Invalidate cached prompts after editing or reinstalling a skill."""
        self._prompt_cache.clear()

    def _load_prompts(self, skills: List[Dict]) -> Dict[str, str]:
        result = {}
        for skill in skills:
            skill_id = skill["id"]
            if skill_id in self._prompt_cache:
                result[skill_id] = self._prompt_cache[skill_id]
            else:
                try:
                    prompt = self.registry.load_skill_prompt(skill)
                    self._prompt_cache[skill_id] = prompt
                    result[skill_id] = prompt
                except Exception as e:
                    print(
                        f"[{self.source}] Failed to load prompt for {skill['name']}: {e}"
                    )
                    result[skill_id] = ""
        return result

    def _log_injection(self, skills: List[ScoredSkill], full_mode: bool = False):
        if full_mode:
            names = ", ".join(s.skill_name for s in skills)
            print(f"[{self.source}] Loaded all {len(skills)} skills: {names}")
