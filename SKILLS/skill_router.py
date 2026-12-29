"""Keep Python imports stable while the skill directory uses a hyphen."""

from pathlib import Path

__package__ = __name__
__path__ = [str(Path(__file__).with_name("skill-router"))]
if __spec__ is not None:
    __spec__.submodule_search_locations = __path__

from .skill_registry import Skill, SkillRegistry
from .skill_router import ScoredSkill, SkillRouter
from .skill_injector import EMPTY_INJECTION, SkillInjection, SkillInjector

__all__ = [
    "SkillRegistry",
    "Skill",
    "SkillRouter",
    "ScoredSkill",
    "SkillInjector",
    "SkillInjection",
    "EMPTY_INJECTION",
]
