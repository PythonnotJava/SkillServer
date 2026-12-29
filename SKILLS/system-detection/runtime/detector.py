"""Inspect the local platform and recommend commands for common setup tasks."""

import os
import sys
import shutil
import json
import platform
import subprocess
import socket
import time
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor


class SystemDetector:
    """Collect platform information and check installed command-line tools."""

    COMMON_TOOLS = [
        "git",
        "svn",
        "hg",
        "npm",
        "yarn",
        "pnpm",
        "pip",
        "conda",
        "cargo",
        "go",
        "make",
        "cmake",
        "gcc",
        "clang",
        "rustc",
        "docker",
        "podman",
        "kubectl",
        "psql",
        "mysql",
        "redis-cli",
        "mongo",
        "code",
        "vim",
        "emacs",
        "nano",
    ]

    VERSION_COMMANDS = {
        "git": ["git", "--version"],
        "node": ["node", "--version"],
        "npm": ["npm", "--version"],
        "python": ["python", "--version"],
        "pip": ["pip", "--version"],
        "docker": ["docker", "--version"],
        "cargo": ["cargo", "--version"],
        "go": ["go", "version"],
        "gcc": ["gcc", "--version"],
        "make": ["make", "--version"],
    }

    def __init__(self):
        self._tool_cache = {}
        self._cache_time = {}
        self._cache_ttl = 300

    def detect_os(self, anonymize: bool = False) -> Dict:
        try:
            os_name = platform.system()
            os_version = platform.release()
            architecture = platform.machine()
            hostname = platform.node()
            username = os.getenv("USER") or os.getenv("USERNAME") or "unknown"

            is_wsl = False
            if os_name == "Linux":
                try:
                    with open("/proc/version", "r") as f:
                        is_wsl = "microsoft" in f.read().lower()
                except OSError:
                    pass

            if anonymize:
                hostname = hostname[:3] + "***" if len(hostname) > 3 else hostname
                username = username[:3] + "***" if len(username) > 3 else username

            return {
                "status": "ok",
                "os": os_name,
                "version": os_version,
                "architecture": architecture,
                "is_wsl": is_wsl,
                "hostname": hostname,
                "username": username,
                "platform": sys.platform,
            }
        except Exception as e:
            return {
                "status": "error",
                "code": "DETECTION_FAILED",
                "detail": str(e),
                "fallback": {"os": "unknown", "version": "unknown"},
            }

    def detect_python(self) -> Dict:
        try:
            py_version = ".".join(map(str, sys.version_info[:3]))
            py_executable = sys.executable

            venv_active = hasattr(sys, "real_prefix") or (
                hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix
            )
            venv_path = sys.prefix if venv_active else None

            pip_version = None
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if result.returncode == 0:
                    parts = result.stdout.split()
                    if len(parts) >= 2:
                        pip_version = parts[1]
            except (OSError, subprocess.SubprocessError, IndexError):
                pass

            import site

            site_packages = (
                site.getsitepackages()[0] if site.getsitepackages() else None
            )

            return {
                "status": "ok",
                "version": py_version,
                "executable": py_executable,
                "venv_active": venv_active,
                "venv_path": venv_path,
                "pip_version": pip_version,
                "site_packages": site_packages,
            }
        except Exception as e:
            return {
                "status": "error",
                "code": "DETECTION_FAILED",
                "detail": str(e),
            }

    def detect_tools(self, tools: List[str] = None, timeout: int = 5) -> Dict:
        """Query tool versions with a per-command timeout and a short-lived cache."""
        tools = tools or self.COMMON_TOOLS
        available = {}
        unavailable = []

        now = time.time()
        for tool in tools:
            if tool in self._tool_cache:
                if now - self._cache_time.get(tool, 0) < self._cache_ttl:
                    cached = self._tool_cache[tool]
                    if cached:
                        available[tool] = cached
                    else:
                        unavailable.append(tool)
                    continue

            version = self._detect_single_tool(tool, timeout)
            self._tool_cache[tool] = version
            self._cache_time[tool] = now

            if version:
                available[tool] = version
            else:
                unavailable.append(tool)

        return {
            "status": "ok",
            "available": available,
            "unavailable": unavailable,
        }

    def _detect_single_tool(self, tool: str, timeout: int) -> Optional[str]:
        if not self._is_in_path(tool):
            return None

        cmd = self.VERSION_COMMANDS.get(tool, [tool, "--version"])
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if result.returncode == 0:
                output = result.stdout.strip().split("\n")[0]
                import re

                match = re.search(r"\d+\.\d+(?:\.\d+)?", output)
                return match.group(0) if match else "installed"
            return None
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            return None

    def _is_in_path(self, tool: str) -> bool:
        return shutil.which(tool) is not None

    def get_env(self, keys: List[str], anonymize_paths: bool = False) -> Dict:
        result = {}
        for key in keys:
            value = os.getenv(key)
            if value and anonymize_paths:
                username = os.getenv("USER") or os.getenv("USERNAME")
                if username:
                    value = value.replace(username, username[:3] + "***")
            result[key] = value
        return {"status": "ok", "env": result}

    def test_network(self, targets: List[str] = None, timeout: int = 3) -> Dict:
        """Check name resolution and TCP connectivity for selected hosts."""
        targets = targets or ["github.com", "pypi.org", "npmjs.com"]
        results = {}
        dns_working = True
        proxy_detected = bool(os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY"))

        def test_single(target: str) -> Dict:
            try:
                start = time.time()
                ip = socket.gethostbyname(target)
                with socket.create_connection((ip, 80), timeout=timeout):
                    pass
                latency = int((time.time() - start) * 1000)
                return {"reachable": True, "latency_ms": latency, "ip": ip}
            except socket.gaierror:
                return {"reachable": False, "error": "DNS resolution failed"}
            except OSError:
                return {"reachable": False, "error": "Connection failed"}

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(test_single, t): t for t in targets}
            for future in futures:
                target = futures[future]
                try:
                    results[target] = future.result(timeout=timeout + 1)
                    if "DNS resolution failed" in results[target].get("error", ""):
                        dns_working = False
                except (OSError, TimeoutError):
                    results[target] = {"reachable": False, "error": "Timeout"}

        connected = any(r.get("reachable") for r in results.values())

        return {
            "status": "ok",
            "connected": connected,
            "results": results,
            "dns_working": dns_working,
            "proxy_detected": proxy_detected,
        }

    def recommend_commands(self, task: str, context: Dict = None) -> Dict:
        """Suggest a command using the host operating system and optional context."""
        context = context or {}
        os_info = self.detect_os()
        os_name = os_info.get("os", "unknown")

        # Accept existing task names as well as the English tool schema.
        recommendations = (
            (
                ("install python package", "安装 Python 包"),
                lambda: self._recommend_python_install(os_name, context),
            ),
            (
                ("list processes", "查看进程"),
                lambda: self._recommend_process_list(os_name),
            ),
            (("clear cache", "清理缓存"), lambda: self._recommend_cache_clean(os_name)),
            (
                ("start service", "启动服务"),
                lambda: self._recommend_service_start(os_name, context),
            ),
        )
        query = task.strip().casefold()
        for aliases, recommend in recommendations:
            if query and any(
                key.casefold() in query or query in key.casefold() for key in aliases
            ):
                return {"status": "ok", "task": task, **recommend()}

        return {
            "status": "ok",
            "task": task,
            "recommended": "No matching command",
            "alternatives": [],
            "notes": f"Operating system: {os_name}",
        }

    def _recommend_python_install(self, os_name: str, context: Dict) -> Dict:
        package = context.get("package_name", "package_name")
        tools = self.detect_tools(["pip", "conda", "poetry"])

        if "pip" in tools["available"]:
            return {
                "recommended": f"pip install {package}",
                "alternatives": [
                    f"pip install --upgrade {package}",
                    f"python -m pip install {package}",
                ],
                "notes": "pip is available",
            }
        elif "conda" in tools["available"]:
            return {
                "recommended": f"conda install {package}",
                "alternatives": [f"pip install {package}"],
                "notes": "Conda environment detected",
            }
        else:
            return {
                "recommended": "Install pip first",
                "alternatives": [],
                "notes": "No Python package manager detected",
            }

    def _recommend_process_list(self, os_name: str) -> Dict:
        if os_name == "Windows":
            return {
                "recommended": "tasklist",
                "alternatives": [
                    "Get-Process (PowerShell)",
                    "Task Manager (Ctrl+Shift+Esc)",
                ],
                "notes": "Windows",
            }
        else:
            return {
                "recommended": "ps aux",
                "alternatives": ["top", "htop", "pgrep -l <name>"],
                "notes": "Unix-like system",
            }

    def _recommend_cache_clean(self, os_name: str) -> Dict:
        if os_name == "Windows":
            return {
                "recommended": "pip cache purge",
                "alternatives": ["npm cache clean --force", "yarn cache clean"],
                "notes": "Clear the package manager cache",
            }
        else:
            return {
                "recommended": "sudo apt clean && sudo apt autoclean",
                "alternatives": ["pip cache purge", "npm cache clean --force"],
                "notes": "Clear system and package manager caches",
            }

    def _recommend_service_start(self, os_name: str, context: Dict) -> Dict:
        service = context.get("service_name", "service_name")
        if os_name == "Windows":
            return {
                "recommended": f"net start {service}",
                "alternatives": [f"Start-Service {service} (PowerShell)"],
                "notes": "Requires administrator privileges",
            }
        else:
            return {
                "recommended": f"sudo systemctl start {service}",
                "alternatives": [f"sudo service {service} start"],
                "notes": "Requires root privileges",
            }

    def run(self, tool_name: str, args: Dict) -> str:
        """Run a request and return the result as JSON."""
        dispatch = {
            "system_detect_os": lambda a: self.detect_os(a.get("anonymize", False)),
            "system_detect_python": lambda a: self.detect_python(),
            "system_detect_tools": lambda a: self.detect_tools(
                a.get("tools", []), a.get("timeout", 5)
            ),
            "system_get_env": lambda a: self.get_env(
                a.get("keys", []), a.get("anonymize_paths", False)
            ),
            "system_test_network": lambda a: self.test_network(
                a.get("targets", []), a.get("timeout", 3)
            ),
            "system_recommend_commands": lambda a: self.recommend_commands(
                a.get("task", ""), a.get("context", {})
            ),
        }

        fn = dispatch.get(tool_name)
        if not fn:
            return json.dumps(
                {
                    "status": "error",
                    "code": "UNKNOWN_TOOL",
                    "detail": f"Unknown tool: {tool_name}",
                }
            )

        try:
            result = fn(args)
            return json.dumps(result, ensure_ascii=False, default=str)
        except Exception as e:
            return json.dumps(
                {"status": "error", "code": "EXECUTION_FAILED", "detail": str(e)},
                ensure_ascii=False,
            )
