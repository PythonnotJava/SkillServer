"""Maintain a Markdown task list with priority sections and a completion archive."""

import re
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict


class ScheduleExecutor:
    """Run schedule tools relative to the selected project."""

    def __init__(self, project_root: str):
        self.root = Path(project_root).resolve()
        self.default_path = self.root / "SCHEDULE.md"

    def run(self, tool_name: str, args: dict) -> str:
        """Run a request and return the result as JSON."""
        dispatch = {
            "schedule_load": self._load,
            "schedule_add_task": self._add_task,
            "schedule_complete": self._complete,
            "schedule_update": self._update,
            "schedule_review": self._review,
            "schedule_archive": self._archive,
        }
        fn = dispatch.get(tool_name)
        if not fn:
            return self._err(f"Unknown tool: {tool_name}")
        try:
            return fn(args)
        except Exception as e:
            return self._err(str(e))

    def _load(self, args: dict) -> str:
        path = self._resolve_path(args.get("path", "SCHEDULE.md"))

        if not path.exists():
            template = self._create_template()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(template, encoding="utf-8")
            return self._ok(
                message="Created the schedule template",
                pending_count=0,
                completed_count=0,
                tasks={"P0": [], "P1": [], "P2": [], "Done": []},
            )

        content = path.read_text(encoding="utf-8")
        tasks = self._parse_schedule(content)

        pending = sum(len(tasks[p]) for p in ["P0", "P1", "P2"])
        completed = len(tasks["Done"])

        top_task = None
        if tasks["P0"]:
            top_task = tasks["P0"][0]["text"]
        elif tasks["P1"]:
            top_task = tasks["P1"][0]["text"]

        recent_done = tasks["Done"][-1]["text"] if tasks["Done"] else None

        return self._ok(
            pending_count=pending,
            completed_count=completed,
            top_priority_task=top_task,
            recent_completed=recent_done,
            tasks=tasks,
            suggestion=self._generate_suggestion(tasks),
        )

    def _add_task(self, args: dict) -> str:
        path = self._resolve_path(args.get("path", "SCHEDULE.md"))
        task = args["task"]
        priority = args["priority"]
        after = args.get("after")
        tags = args.get("tags", [])
        note = args.get("note", "")

        path.parent.mkdir(parents=True, exist_ok=True)
        content = (
            path.read_text(encoding="utf-8")
            if path.exists()
            else self._create_template()
        )
        tasks = self._parse_schedule(content)

        tag_str = " ".join(f"`#{t}`" for t in tags) if tags else ""
        note_str = f" — {note}" if note else ""
        task_line = f"- [ ] {task} {tag_str}{note_str}".strip()

        target_list = tasks[priority]
        insert_index = len(target_list)

        if after:
            for i, existing in enumerate(target_list):
                if after.lower() in existing["text"].lower():
                    insert_index = i + 1
                    break

        target_list.insert(insert_index, {"text": task, "raw": task_line})

        new_content = self._rebuild_schedule(tasks, content)
        path.write_text(new_content, encoding="utf-8")

        return self._ok(
            message=f"Added task to {priority}",
            task=task,
            position=insert_index + 1,
        )

    def _complete(self, args: dict) -> str:
        path = self._resolve_path(args.get("path", "SCHEDULE.md"))
        task_match = args["task_match"]
        summary = args.get("summary", "")

        content = path.read_text(encoding="utf-8")
        tasks = self._parse_schedule(content)

        found = None
        found_priority = None

        for priority in ["P0", "P1", "P2"]:
            for task in tasks[priority]:
                if task_match.lower() in task["text"].lower():
                    found = task
                    found_priority = priority
                    break
            if found:
                break

        if not found:
            return self._err("No matching task found", task_match)

        tasks[found_priority].remove(found)
        completed_text = found["text"]
        if summary:
            completed_text += f" — {summary}"

        now = datetime.now().strftime("%Y-%m-%d")
        completed_line = f"- [x] {completed_text} — Completed on {now}"
        tasks["Done"].append({"text": completed_text, "raw": completed_line})

        new_content = self._rebuild_schedule(tasks, content)
        path.write_text(new_content, encoding="utf-8")

        return self._ok(
            message="Marked task complete",
            task=found["text"],
            priority=found_priority,
        )

    def _update(self, args: dict) -> str:
        path = self._resolve_path(args.get("path", "SCHEDULE.md"))
        task_match = args["task_match"]
        new_priority = args.get("new_priority")
        new_text = args.get("new_text")
        new_note = args.get("new_note")

        content = path.read_text(encoding="utf-8")
        tasks = self._parse_schedule(content)

        found = None
        found_priority = None

        for priority in ["P0", "P1", "P2"]:
            for i, task in enumerate(tasks[priority]):
                if task_match.lower() in task["text"].lower():
                    found = (i, task)
                    found_priority = priority
                    break
            if found:
                break

        if not found:
            return self._err("No matching task found", task_match)

        idx, task = found

        if new_text:
            task["text"] = new_text

        if new_note:
            task["text"] = re.sub(r" — .*$", "", task["text"])
            task["text"] += f" — {new_note}"

        task["raw"] = f"- [ ] {task['text']}"

        if new_priority and new_priority != found_priority:
            tasks[found_priority].pop(idx)
            tasks[new_priority].append(task)

        new_content = self._rebuild_schedule(tasks, content)
        path.write_text(new_content, encoding="utf-8")

        return self._ok(
            message="Updated task",
            old_priority=found_priority,
            new_priority=new_priority or found_priority,
            updated_task=task["text"],
        )

    def _review(self, args: dict) -> str:
        path = self._resolve_path(args.get("path", "SCHEDULE.md"))
        content = path.read_text(encoding="utf-8")
        tasks = self._parse_schedule(content)

        stats = {
            "P0": len(tasks["P0"]),
            "P1": len(tasks["P1"]),
            "P2": len(tasks["P2"]),
            "Done": len(tasks["Done"]),
        }

        report_lines = [
            "## 📊 Progress report",
            f"- 🔴 P0 urgent: {stats['P0']} pending",
            f"- 🟡 P1 important: {stats['P1']} pending",
            f"- 🟢 P2 general: {stats['P2']} pending",
            f"- ✅ Done: {stats['Done']}",
            "",
        ]

        if tasks["P0"]:
            report_lines.append(f"**Next P0 task** — {tasks['P0'][0]['text']}")
        elif tasks["P1"]:
            report_lines.append(f"**Next P1 task** — {tasks['P1'][0]['text']}")
        elif tasks["P2"]:
            report_lines.append(f"**Next P2 task** — {tasks['P2'][0]['text']}")
        else:
            report_lines.append("All tasks are complete.")

        report = "\n".join(report_lines)

        return self._ok(
            report=report,
            stats=stats,
            suggestion=self._generate_suggestion(tasks),
        )

    def _archive(self, args: dict) -> str:
        path = self._resolve_path(args.get("path", "SCHEDULE.md"))
        days = args.get("days", 7)

        content = path.read_text(encoding="utf-8")
        tasks = self._parse_schedule(content)

        cutoff = datetime.now().timestamp() - (days * 86400)
        to_archive = []
        to_keep = []

        for task in tasks["Done"]:
            match = re.search(
                r"(?:Completed on|完成于) (\d{4}-\d{2}-\d{2})", task["text"]
            )
            if match:
                date_str = match.group(1)
                task_time = datetime.strptime(date_str, "%Y-%m-%d").timestamp()
                if task_time < cutoff:
                    to_archive.append(task)
                else:
                    to_keep.append(task)
            else:
                to_keep.append(task)

        if not to_archive:
            return self._ok(
                message="No tasks to archive",
                archived_count=0,
            )

        archive_path = path.parent / "SCHEDULE_ARCHIVE.md"
        archive_content = ""
        if archive_path.exists():
            archive_content = archive_path.read_text(encoding="utf-8") + "\n\n"

        archive_content += f"## Archived on {datetime.now().strftime('%Y-%m-%d')}\n\n"
        for task in to_archive:
            archive_content += task["raw"] + "\n"

        archive_path.write_text(archive_content, encoding="utf-8")

        tasks["Done"] = to_keep
        new_content = self._rebuild_schedule(tasks, content)
        path.write_text(new_content, encoding="utf-8")

        return self._ok(
            message=f"Archived {len(to_archive)} tasks",
            archived_count=len(to_archive),
            archive_file=str(archive_path),
        )

    def _resolve_path(self, path: str) -> Path:
        root = Path(self.root).resolve()
        target = (root / path).resolve()
        if target == root or not target.is_relative_to(root):
            raise ValueError("Schedule path must be inside the project")
        return target

    def _create_template(self) -> str:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return f"""# Work Plan
> Last updated: {now}

## 🔴 P0 - Urgent


## 🟡 P1 - Important


## 🟢 P2 - General


## ✅ Done

"""

    def _parse_schedule(self, content: str) -> Dict[str, List[Dict]]:
        """Recognize English and legacy Chinese headings and preserve raw checklist rows."""
        tasks = {"P0": [], "P1": [], "P2": [], "Done": []}
        current_section = None

        for line in content.split("\n"):
            if line.startswith("- [ ]") or line.startswith("- [x]"):
                if current_section:
                    text = line[5:].strip()
                    tasks[current_section].append({"text": text, "raw": line})
                continue
            if not line.lstrip().startswith("#"):
                continue
            if "P0" in line and ("Urgent" in line or "紧急" in line):
                current_section = "P0"
            elif "P1" in line and ("Important" in line or "重要" in line):
                current_section = "P1"
            elif "P2" in line and ("General" in line or "一般" in line):
                current_section = "P2"
            elif "Done" in line or "已完成" in line or "✅" in line:
                current_section = "Done"
        return tasks

    def _rebuild_schedule(self, tasks: Dict[str, List[Dict]], original: str) -> str:
        """Write the managed sections in priority order and refresh the timestamp."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        lines = original.split("\n")
        header_end = 0
        for i, line in enumerate(lines):
            if line.lstrip().startswith("#") and any(
                k in line for k in ("P0", "P1", "P2")
            ):
                header_end = i
                break

        header = "\n".join(lines[:header_end]).rstrip()
        header = re.sub(r"Last updated:.*", f"Last updated: {now}", header)

        sections = [
            header,
            "",
            "## 🔴 P0 - Urgent",
            *[t["raw"] for t in tasks["P0"]],
            "",
            "## 🟡 P1 - Important",
            *[t["raw"] for t in tasks["P1"]],
            "",
            "## 🟢 P2 - General",
            *[t["raw"] for t in tasks["P2"]],
            "",
            "## ✅ Done",
            *[t["raw"] for t in tasks["Done"]],
            "",
        ]

        return "\n".join(sections)

    def _generate_suggestion(self, tasks: Dict[str, List[Dict]]) -> str:
        if tasks["P0"]:
            return f"Next urgent task: {tasks['P0'][0]['text']}"
        elif tasks["P1"]:
            return f"Next important task: {tasks['P1'][0]['text']}"
        elif tasks["P2"]:
            return f"Next general task: {tasks['P2'][0]['text']}"
        else:
            return "All tasks are complete."

    def _ok(self, **kwargs) -> str:
        return json.dumps({"status": "ok", **kwargs}, ensure_ascii=False, default=str)

    def _err(self, msg: str, detail: str = "") -> str:
        return json.dumps(
            {"status": "error", "message": msg, "detail": detail}, ensure_ascii=False
        )
