"""Connect a ToolShell project to a chat model with function calling."""

import json
from pathlib import Path

from .executor import Executor
from .memory import MemoryManager

SKILL_ROOT = Path(__file__).parent.parent.resolve()


def _load_skill_prompt(project_root: Path, config: dict, memory: MemoryManager) -> str:
    """Combine the skill body with project settings and optional recalled context."""
    skill_md = SKILL_ROOT / "SKILL.md"
    base_prompt = skill_md.read_text(encoding="utf-8-sig")
    if base_prompt.startswith("---\n") and "\n---\n" in base_prompt:
        base_prompt = base_prompt.split("\n---\n", 1)[1].lstrip()

    runtime_ctx = f"""

---
## Runtime context

- Project root: {project_root}
- Mode: {config.get("MODE", "normal")}
- Memory retention: {"persistent" if config.get("MIND", True) else "24 hours"}
- Recall: {"enabled" if config.get("REMIND") else "disabled"}
- Storage: {"SQLite with embeddings" if memory.qdrant_ok else "SQLite"}
- Session ID: {memory.session_id[:8]}
"""

    if config.get("REMIND"):
        recalled = memory.recall("project context decision important", limit=5)
        if recalled:
            runtime_ctx += "\n## Recalled project context\n"
            for i, m in enumerate(recalled, 1):
                runtime_ctx += f"{i}. [{m['type']}] (importance:{m.get('importance', 0):.1f}) {m['content'][:200]}\n"

    return base_prompt + runtime_ctx


def _load_tools() -> list:
    tools_path = SKILL_ROOT / "tools.json"
    with open(tools_path, encoding="utf-8") as f:
        return json.load(f)


class ToolShellAgent:
    """Bind tool schemas and project memory to a function-calling client."""

    def __init__(
        self, llm_url: str, llm_key: str, llm_model: str, project_root: str = "."
    ):
        from openai import OpenAI

        self.project_root = Path(project_root).resolve()
        self.llm_model = llm_model

        config_path = self.project_root / "memory.json"
        if not config_path.exists():
            raise FileNotFoundError(f"Missing memory.json: {config_path}")
        with open(config_path, encoding="utf-8") as f:
            self.config = json.load(f)

        self.memory = MemoryManager(self.project_root, self.config)
        self.executor = Executor(self.project_root, self.memory, self.config)
        self.client = OpenAI(base_url=llm_url, api_key=llm_key)

        self.tools = _load_tools()
        self.system_prompt = _load_skill_prompt(
            self.project_root, self.config, self.memory
        )
        self.messages = [{"role": "system", "content": self.system_prompt}]

    def run(self):
        """Start the interactive ToolShell conversation."""
        c = self.config
        print("=" * 60)
        print("  ToolShell Agent")
        print(f"  Model: {self.llm_model}")
        print(
            f"  Mode: {c.get('MODE', 'normal')} | Memory: {'persistent' if c.get('MIND', True) else '24 hours'} | Recall: {'on' if c.get('REMIND') else 'off'}"
        )
        print(
            f"  Storage: {'SQLite with embeddings' if self.memory.qdrant_ok else 'SQLite'}"
        )
        print(f"  Skill: {SKILL_ROOT / 'SKILL.md'}")
        print("=" * 60)
        print("  /quit to exit | /recall <query> to search memory")
        print()

        while True:
            try:
                user_input = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not user_input:
                continue
            if user_input == "/quit":
                break
            if user_input.startswith("/recall "):
                self._handle_recall(user_input[8:])
                continue

            self.chat(user_input)

        self._shutdown()

    def chat(self, user_input: str) -> str:
        """Process a user message and dispatch tool calls until the assistant responds."""
        self.messages.append({"role": "user", "content": user_input})

        while True:
            try:
                response = self.client.chat.completions.create(
                    model=self.llm_model,
                    messages=self.messages,
                    tools=self.tools,
                    tool_choice="auto",
                )
            except Exception as e:
                print(f"\n[ToolShell] LLM error: {e}\n")
                self.messages.pop()
                return ""

            msg = response.choices[0].message
            self.messages.append(msg.model_dump())

            if not msg.tool_calls:
                if msg.content:
                    print(f"\nAssistant: {msg.content}\n")
                return msg.content or ""

            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments)
                print(f"  [Tool] {fn_name}({self._brief(fn_args)})")
                result = self.executor.run(fn_name, fn_args)
                self.messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    }
                )

    def _handle_recall(self, query: str):
        results = self.memory.recall(query)
        print(f"\n[ToolShell] Recalled {len(results)} entries")
        for r in results:
            print(
                f"  [{r['type']}] score={r.get('score', 0):.2f} | {r['content'][:100]}"
            )
        print()

    def _shutdown(self):
        self.memory.store("Session closed normally", "context", 0.3)
        print("\n[ToolShell] Session closed.")

    def _brief(self, args: dict) -> str:
        s = json.dumps(args, ensure_ascii=False)
        return s[:80] + "..." if len(s) > 80 else s


def bind(
    llm_url: str, llm_key: str, llm_model: str, project_root: str = "."
) -> ToolShellAgent:
    """Create a ToolShell session for the specified project root."""
    return ToolShellAgent(llm_url, llm_key, llm_model, project_root)
