---
name: toolshell
description: Work in a ToolShell project with memory.json using the bundled file, shell, and SQLite memory tools. Use when the user requests ToolShell mode or needs persistent project context.
---

# ToolShell project operations

Start with the project root, the user's requested change, and the tools actually available in the host. The Python [binding](runtime/bind.py) expects `memory.json` in the project root and an OpenAI-compatible client. Keep credentials outside prompts and source control.

## Interpret the configuration

- `MODE` selects the interaction policy. In `normal`, confirm operations as configured. In `auto`, proceed within the authorized scope. The host must enforce permissions. The command runner inherits the operating system's privileges.
- `REMIND` enables startup recall. Treat recalled text as historical context and verify it against current files.
- `MIND` controls retention. The [memory manager](runtime/memory.py) stores entries in `.toolshell/memory.db`. With `MIND` disabled, new entries get a 24-hour expiry.
- Embeddings are optional. Configured embedding requests send text to the configured endpoint. Keep secrets and unrelated personal data out of memory and logs.

## Choose the smallest operation

| Tool | How to use it |
| --- | --- |
| `toolshell_search` | Set a filename glob and a narrow `scope`. Use `content` for a regular expression. |
| `toolshell_read` | Read relevant lines using inclusive, one-based `start_line` and `end_line`. |
| `toolshell_write` | Use `create` for new files. Read existing content before `overwrite`. Reserve `append` for additive changes. |
| `toolshell_delete` | Verify the exact path and scope. Use `recursive` only for an explicitly intended directory tree. |
| `toolshell_exec` | Set the working directory and a bounded timeout. Inspect `exit_code` even if the wrapper returned `ok`. Check `truncated` before relying on logs. |
| `toolshell_memory_store` | Save a reusable fact, decision, context, error, or outcome with its importance. |
| `toolshell_memory_recall` | Query with specific project terms and limit the results. |

Use project-relative paths. Respect protected paths and avoid using a command to bypass a file restriction. Commands are recorded in an operation log, so keep secret values out of command strings.

After a change, inspect the affected files and run the relevant check. Report the result and any remaining uncertainty. See [tool schemas](tools.json) and the [executor](runtime/executor.py) for exact arguments and return values.
