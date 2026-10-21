import os
import subprocess
import sys
from pathlib import Path

# Enable UTF-8 encoding on Windows
if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
        os.system("")
    except Exception:
        pass

# ANSI colour helpers
_BLUE = "\033[38;2;12;32;134m"
_CYAN = "\033[38;2;6;182;212m"
_GREEN = "\033[38;2;16;185;129m"
_YELLOW = "\033[38;2;245;158;11m"
_RED = "\033[38;2;244;63;94m"
_RESET = "\033[0m"


class OrchestratorRunner:
    """
    Development runner for the RAG Orchestrator FastAPI service.

    Discovers uv (preferred) or a plain Python interpreter, loads the
    .env file, then starts uvicorn with --reload for hot-reloading.

    Usage (from repo root)::

        python RunnerScriptsNMSC/OrchestratorRunner.py --action=dev
    """

    CURRENT: "OrchestratorRunner"

    def __init__(self) -> None:
        self.RootDirectory: Path = Path(__file__).resolve().parent.parent
        self.ServerDirectory: Path = (
            self.RootDirectory
            / "RetrievalAugmentedGenerationOrchestratorServiceLayerMSC"
        )

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def DiscoverUv(self) -> str | None:
        """Return the path to the ``uv`` executable if available."""
        try:
            result = subprocess.run(
                ["uv", "--version"],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                return "uv"
        except FileNotFoundError:
            pass

        # Windows: common uv install locations
        if sys.platform == "win32":
            candidates = [
                Path.home() / ".cargo" / "bin" / "uv.exe",
                Path.home() / ".local" / "bin" / "uv.exe",
                Path(os.environ.get("APPDATA", "")) / "uv" / "bin" / "uv.exe",
                Path(os.environ.get("LOCALAPPDATA", "")) / "uv" / "bin" / "uv.exe",
            ]
            for candidate in candidates:
                if candidate.exists():
                    return str(candidate)

        return None

    def DiscoverPython(self) -> str:
        """
        Return the Python interpreter to use.

        Preference order:
        1. .venv inside the server directory (created by ``uv sync``)
        2. System ``python`` / ``python3``
        """
        venv_python = (
            self.ServerDirectory / ".venv" / "Scripts" / "python.exe"
            if sys.platform == "win32"
            else self.ServerDirectory / ".venv" / "bin" / "python"
        )
        if venv_python.exists():
            return str(venv_python)

        for candidate in ("python", "python3"):
            try:
                result = subprocess.run(
                    [candidate, "--version"],
                    capture_output=True,
                    text=True,
                )
                if result.returncode == 0:
                    return candidate
            except FileNotFoundError:
                continue

        return "python"

    # ------------------------------------------------------------------
    # Environment
    # ------------------------------------------------------------------

    def PrepareEnvironment(self) -> dict[str, str]:
        """Load .env from the server directory and merge with os.environ."""
        env = os.environ.copy()

        env_file = self.ServerDirectory / ".env"
        if env_file.exists():
            try:
                with open(env_file, encoding="utf-8") as f:
                    for line in f:
                        clean_line = line.strip()
                        if (
                            clean_line
                            and not clean_line.startswith("#")
                            and "=" in clean_line
                        ):
                            key, val = clean_line.split("=", 1)
                            key = key.strip()
                            val = val.strip().strip('"').strip("'")
                            if key:
                                env[key] = val
            except Exception as ex:
                print(
                    f"{_YELLOW}[RAG Orchestrator Warning]{_RESET} "
                    f"Could not parse .env file: {ex}"
                )
        else:
            print(
                f"{_YELLOW}[RAG Orchestrator Warning]{_RESET} "
                f"No .env file found at {env_file}. "
                f"Copy .env.example → .env and fill in your values."
            )

        return env

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def ExecuteDev(self, env: dict[str, str]) -> int:
        """Start uvicorn with hot-reload (development mode)."""
        uv = self.DiscoverUv()
        python = self.DiscoverPython()

        if uv:
            # Ensure dependencies are in sync before starting
            print(f"{_CYAN}[RAG Orchestrator]{_RESET} Syncing dependencies with uv…")
            sync_result = subprocess.run(
                [uv, "sync"],
                cwd=str(self.ServerDirectory),
                env=env,
            )
            if sync_result.returncode != 0:
                print(
                    f"{_RED}[RAG Orchestrator Error]{_RESET} "
                    f"uv sync failed with exit code {sync_result.returncode}."
                )
                return sync_result.returncode

            command = [
                uv,
                "run",
                "uvicorn",
                "main:App",
                "--host",
                env.get("API_HOST", "0.0.0.0"),
                "--port",
                env.get("API_PORT", "8000"),
                "--reload",
            ]
            print(
                f"{_BLUE}[RAG Orchestrator]{_RESET} "
                f"Starting with uv run uvicorn (hot-reload enabled)"
            )
        else:
            command = [
                python,
                "-m",
                "uvicorn",
                "main:App",
                "--host",
                env.get("API_HOST", "0.0.0.0"),
                "--port",
                env.get("API_PORT", "8000"),
                "--reload",
            ]
            print(
                f"{_BLUE}[RAG Orchestrator]{_RESET} "
                f"Starting with {python} -m uvicorn (hot-reload enabled)"
            )

        print(
            f"{_CYAN}[RAG Orchestrator]{_RESET} "
            f"Listening on http://{env.get('API_HOST', '0.0.0.0')}:"
            f"{env.get('API_PORT', '8000')}"
        )

        try:
            process = subprocess.run(
                command,
                cwd=str(self.ServerDirectory),
                env=env,
            )
            return process.returncode
        except Exception as ex:
            print(f"{_RED}[RAG Orchestrator Error]{_RESET} Failed to start: {ex}")
            return 1

    def ExecuteBuild(self, env: dict[str, str]) -> int:
        """Install / sync all dependencies (no-op build for a Python service)."""
        uv = self.DiscoverUv()
        if uv:
            print(f"{_CYAN}[RAG Orchestrator]{_RESET} Running uv sync…")
            result = subprocess.run(
                [uv, "sync"],
                cwd=str(self.ServerDirectory),
                env=env,
            )
            return result.returncode

        python = self.DiscoverPython()
        print(f"{_CYAN}[RAG Orchestrator]{_RESET} Running pip install -e .…")
        result = subprocess.run(
            [python, "-m", "pip", "install", "-e", "."],
            cwd=str(self.ServerDirectory),
            env=env,
        )
        return result.returncode

    def ExecuteLint(self, env: dict[str, str]) -> int:
        """Run ruff check + pyright."""
        uv = self.DiscoverUv()
        base = [uv, "run"] if uv else [self.DiscoverPython(), "-m"]

        print(f"{_CYAN}[RAG Orchestrator]{_RESET} Running ruff check…")
        ruff_result = subprocess.run(
            [*base, "ruff", "check", "."],
            cwd=str(self.ServerDirectory),
            env=env,
        )

        print(f"{_CYAN}[RAG Orchestrator]{_RESET} Running pyright…")
        pyright_result = subprocess.run(
            [*base, "pyright", "."],
            cwd=str(self.ServerDirectory),
            env=env,
        )

        return ruff_result.returncode or pyright_result.returncode

    def ExecuteClean(self) -> int:
        """Remove .venv and __pycache__ directories."""
        import shutil

        targets = [
            self.ServerDirectory / ".venv",
            *self.ServerDirectory.rglob("__pycache__"),
        ]
        for target in targets:
            if target.exists():
                shutil.rmtree(target, ignore_errors=True)
                print(f"{_GREEN}[RAG Orchestrator]{_RESET} Removed {target}")

        return 0

    # ------------------------------------------------------------------
    # Entry point
    # ------------------------------------------------------------------

    def Execute(self, action: str) -> int:
        env = self.PrepareEnvironment()

        action_map = {
            "dev": lambda: self.ExecuteDev(env),
            "build": lambda: self.ExecuteBuild(env),
            "lint": lambda: self.ExecuteLint(env),
            "clean": lambda: self.ExecuteClean(),
        }

        runner = action_map.get(action)
        if runner is None:
            print(
                f"{_RED}[RAG Orchestrator Error]{_RESET} "
                f"Unknown action '{action}'. Valid actions: dev, build, lint, clean."
            )
            return 1

        return runner()


OrchestratorRunner.CURRENT = OrchestratorRunner()

if __name__ == "__main__":
    action_arg = "dev"
    for arg in sys.argv[1:]:
        if arg.startswith("--action="):
            action_arg = arg.split("=", 1)[1].strip()
        elif arg in ("dev", "build", "lint", "clean"):
            action_arg = arg

    exit_code = OrchestratorRunner.CURRENT.Execute(action_arg)
    sys.exit(exit_code)
