"""Score skills using keywords, conversation pins, and optional embeddings."""

import re
import math
from typing import List, Dict, Set, Optional
from dataclasses import dataclass


@dataclass
class ScoredSkill:
    """A matched skill with a score and reason for inclusion."""

    skill_id: str
    skill_name: str
    score: float
    match_reason: str


class SkillRouter:
    """Rank candidates by keyword overlap, explicit pins, and optional cosine similarity."""

    MAX_ACTIVE_SKILLS = 10

    RELEVANCE_THRESHOLD = 0.2

    # Keep multilingual trigger terms separate from the English instructions.
    ALIASES = {
        "gurobi-expert": ("gurobi", "gurobipy", "整数规划", "线性规划", "优化模型"),
        "schedule-skill": (
            "schedule.md",
            "task backlog",
            "待办",
            "任务计划",
            "进度报告",
        ),
        "skill-router": (
            "skill routing",
            "skill registry",
            "技能路由",
            "技能注入",
            "技能注册",
        ),
        "system-detection": (
            "system detection",
            "系统检测",
            "环境检测",
            "系统信息",
            "环境变量",
        ),
        "toolshell": ("工具壳", "项目记忆", "文件搜索"),
        "typst-guide-skill": ("typst", ".typ", "文档排版", "论文排版"),
    }

    STOP_WORDS = {
        "的",
        "了",
        "是",
        "在",
        "我",
        "有",
        "和",
        "就",
        "不",
        "人",
        "都",
        "一",
        "一个",
        "上",
        "也",
        "很",
        "到",
        "说",
        "要",
        "去",
        "你",
        "会",
        "着",
        "没有",
        "看",
        "好",
        "自己",
        "这",
        "他",
        "她",
        "它",
        "们",
        "那",
        "些",
        "帮我",
        "请",
        "怎么",
        "如何",
        "什么",
        "哪个",
        "能不能",
        "可以",
        "the",
        "is",
        "at",
        "which",
        "on",
        "a",
        "an",
        "and",
        "or",
        "but",
        "in",
        "with",
        "to",
        "for",
        "of",
        "not",
        "no",
        "can",
        "do",
        "be",
        "this",
        "that",
        "it",
        "you",
        "we",
        "they",
        "he",
        "she",
        "my",
        "your",
        "have",
        "has",
        "had",
        "will",
        "would",
        "could",
        "should",
        "may",
    }

    def __init__(self, embedding_func: Optional[callable] = None):
        self.embedding_func = embedding_func
        self._pinned_skill_ids: Set[str] = set()

    def pin_skill(self, skill_id: str):
        """Keep a used skill available for follow-up turns."""
        self._pinned_skill_ids.add(skill_id)

    def clear_pins(self):
        """Clear conversation state before starting another session."""
        self._pinned_skill_ids.clear()

    def resolve(
        self,
        user_input: str,
        recent_context: List[str],
        all_skills: List[Dict],
        skill_prompts: Dict[str, str],
    ) -> List[ScoredSkill]:
        """Rank candidates using the current request and recent context."""
        if not all_skills:
            return []

        results: List[ScoredSkill] = []
        context_text = " ".join([user_input] + recent_context)

        for skill in all_skills:
            if skill["id"] in self._pinned_skill_ids:
                results.append(
                    ScoredSkill(
                        skill_id=skill["id"],
                        skill_name=skill["name"],
                        score=1.0,
                        match_reason="pinned",
                    )
                )

        unpinned = [s for s in all_skills if s["id"] not in self._pinned_skill_ids]

        for skill in unpinned:
            score = self._keyword_score(
                skill=skill,
                prompt=skill_prompts.get(skill["id"], ""),
                context_text=context_text,
            )
            if score >= self.RELEVANCE_THRESHOLD:
                results.append(
                    ScoredSkill(
                        skill_id=skill["id"],
                        skill_name=skill["name"],
                        score=score,
                        match_reason="keyword",
                    )
                )

        if len(results) < self.MAX_ACTIVE_SKILLS and self.embedding_func:
            matched_ids = {r.skill_id for r in results}
            unmatched = [s for s in unpinned if s["id"] not in matched_ids]
            if unmatched:
                semantic_results = self._semantic_match(
                    context_text=context_text,
                    candidates=unmatched,
                    skill_prompts=skill_prompts,
                )
                results.extend(semantic_results)

        results.sort(key=lambda x: x.score, reverse=True)
        selected = results[: self.MAX_ACTIVE_SKILLS]

        self._log_loaded_skills(selected)

        return selected

    def _keyword_score(self, skill: Dict, prompt: str, context_text: str) -> float:
        """Combine direct matches and bounded keyword overlap in both directions."""
        input_lower = context_text.lower()
        name_lower = skill["name"].lower()
        desc_lower = skill.get("description", "").lower()
        prompt_lower = prompt[:300].lower() if len(prompt) > 300 else prompt.lower()

        score = 0.0

        aliases = self.ALIASES.get(name_lower, ())
        if name_lower in input_lower or any(alias in input_lower for alias in aliases):
            score += 0.5

        skill_text = f"{name_lower} {desc_lower} {prompt_lower}"
        skill_keywords = self._extract_keywords(skill_text)
        reverse_score = sum(0.08 for kw in skill_keywords if kw in input_lower)
        score += min(reverse_score, 0.5)

        input_keywords = self._extract_keywords(input_lower)
        forward_score = sum(
            0.06
            for kw in input_keywords
            if kw in name_lower or kw in desc_lower or kw in prompt_lower
        )
        score += min(forward_score, 0.4)

        return min(score, 1.0)

    def _extract_keywords(self, text: str) -> List[str]:
        """Tokenize English words and overlapping Chinese character pairs."""
        raw_tokens = re.split(r"[^\w\u4e00-\u9fff]+", text)
        raw_tokens = [w for w in raw_tokens if w]

        result = set()

        for token in raw_tokens:
            if len(token) < 2 or token in self.STOP_WORDS:
                continue

            if re.match(r"^[a-z0-9_]+$", token):
                result.add(token)
                continue

            en_parts = re.findall(r"[a-z0-9_]+", token)
            for part in en_parts:
                if len(part) >= 2:
                    result.add(part)

            zh_matches = re.finditer(r"[\u4e00-\u9fff]+", token)
            for match in zh_matches:
                chars = match.group(0)
                if len(chars) >= 2:
                    result.add(chars)
                    for i in range(len(chars) - 1):
                        bigram = chars[i : i + 2]
                        if bigram not in self.STOP_WORDS:
                            result.add(bigram)

        return list(result)

    def _semantic_match(
        self,
        context_text: str,
        candidates: List[Dict],
        skill_prompts: Dict[str, str],
    ) -> List[ScoredSkill]:
        """Compare the request with candidate names and descriptions."""
        if not self.embedding_func:
            return []

        try:
            input_embedding = self.embedding_func(context_text)
            if not input_embedding:
                return []

            results = []
            for skill in candidates:
                skill_text = f"{skill['name']}: {skill.get('description', '')}"
                skill_embedding = self.embedding_func(skill_text)
                if not skill_embedding:
                    continue

                similarity = self._cosine_similarity(input_embedding, skill_embedding)
                if similarity >= self.RELEVANCE_THRESHOLD:
                    results.append(
                        ScoredSkill(
                            skill_id=skill["id"],
                            skill_name=skill["name"],
                            score=similarity,
                            match_reason=f"semantic ({int(similarity * 100)}%)",
                        )
                    )

            return results
        except Exception as e:
            print(f"[SkillRouter] Semantic matching failed, using keywords: {e}")
            return []

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        if len(a) != len(b) or not a:
            return 0.0

        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return dot_product / (norm_a * norm_b)

    def _log_loaded_skills(self, skills: List[ScoredSkill]):
        if not skills:
            return

        print(f"[SkillRouter] ╭─ Loaded {len(skills)} skills ─────────")
        for scored in skills:
            pct = int(scored.score * 100)
            print(
                f"[SkillRouter] │ {scored.skill_name} "
                f"(score {pct}%, {scored.match_reason})"
            )
        print("[SkillRouter] ╰────────────────────────────────────────")
