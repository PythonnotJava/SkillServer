---
name: system-detection
description: Diagnose local OS, Python, PATH, CLI availability, or connectivity issues and suggest platform-specific commands. Use when a setup or troubleshooting decision depends on the actual environment.
---

# System detection

Choose the smallest check that distinguishes the likely causes. Run it in the environment that will execute the user's command. A host shell, virtual environment, container, WSL instance, and remote terminal may see different tools.

## Select a check

| Question | Tool | What to inspect |
| --- | --- | --- |
| Which platform is running? | `system_detect_os` | OS, architecture, release, WSL status. Set `anonymize` for a shared report. |
| Which Python is active? | `system_detect_python` | Interpreter, version, virtual environment and pip. Compare `sys.executable` with the interpreter running the application. |
| Is a dependency available? | `system_detect_tools` | Pass specific executable names, e.g. `["git", "node"]`. Distinguish a missing command from an unsuccessful version probe. |
| Does a setting affect discovery? | `system_get_env` | Request only relevant keys. `anonymize_paths` masks parts of usernames. It does not redact credentials. |
| Is a required host reachable? | `system_test_network` | Supply the required hostnames and a bounded timeout. A DNS or TCP result alone cannot establish API access or authentication. |
| Which command fits this OS? | `system_recommend_commands` | Use `install Python package`, `list processes`, `clear cache`, or `start service`. Pass `package_name` or `service_name` in `context` where appropriate. |

Avoid collecting credentials or dumping an entire environment. Keep network checks specific to the service being diagnosed. A recommended command is a suggestion. Check its arguments, shell syntax, and side effects before execution.

## Example

If an import fails after installation, compare the active Python path with `python -m pip --version` and `python -m pip show PACKAGE` in that same shell. Prefer an interpreter-specific command when several installations coexist. Verify a fix by repeating the original failing check.

Report the relevant observation, the likely cause, and the next action. Label any untested explanation as a hypothesis.

The [detector](runtime/detector.py) implements the functions in [tools.json](tools.json) via `SystemDetector().run(tool_name, args)`. In a host without these bindings, use the equivalent local checks.
