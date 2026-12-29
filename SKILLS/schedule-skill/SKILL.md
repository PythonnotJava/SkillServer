---
name: schedule-skill
description: Maintain a project backlog in SCHEDULE.md. Use for prioritizing tasks, resuming work from a checklist, recording completions, reviewing progress, or archiving old entries.
---

# Project task planning

Use this skill when the user wants a persistent Markdown plan. Calendar events, timed reminders, and recurring jobs require a separate scheduler.

## Read the plan

Use `schedule_load` with the same project-relative `path` throughout the task. The default is `SCHEDULE.md`. Loading a missing file **creates it**, so check for an existing plan first when the request is read-only. The runtime expects this structure.

```markdown
# Work Plan

## 🔴 P0 - Urgent
- [ ] Restore the failing build

## 🟡 P1 - Important
- [ ] Add a regression test

## 🟢 P2 - General
- [ ] Update the example

## ✅ Done
- [x] Reproduce the failure
```

The executor rebuilds these sections on write. If a plan contains custom headings, nested lists, or free-form notes, edit the Markdown directly to preserve them. Keep the user's priority and ordering unless asked to reprioritize.

## Change only the requested tasks

| Intent | Tool | Details |
| --- | --- | --- |
| Add | `schedule_add_task` | Supply `task` and `priority`. Optional `after` locates a task in the same section. Use `tags` and `note` for context. |
| Revise or move | `schedule_update` | Set `task_match` and the changed fields among `new_text`, `new_priority`, and `new_note`. |
| Finish | `schedule_complete` | Set `task_match` and a short `summary` of the verified result. |
| Summarize | `schedule_review` | Report open work by priority, completed work, and the next actionable task. |
| Archive | `schedule_archive` | Move dated completions older than `days` (default 7) to the adjacent `SCHEDULE_ARCHIVE.md`. Leave undated entries in place. |

Match by a distinctive substring. If several items match, resolve the ambiguity before writing. After a change, reload the plan and confirm the intended item changed once. Keep blocked work open and record the dependency in its note.

The bundled [ScheduleExecutor](runtime/schedule_executor.py) accepts the function names in [tools.json](tools.json) and returns a JSON string. If the host has no executor, apply the same changes directly to the plan.
