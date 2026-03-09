import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from rich.console import Console

console = Console(stderr=True)


@dataclass
class GitHubConfig:
    username: str
    token: str
    cookies: str  # Full cookie string from browser


@dataclass
class LLMConfig:
    base_url: str
    api_key: str
    model: str
    concurrency: int = 3


@dataclass
class Config:
    github: GitHubConfig
    llm: LLMConfig
    concurrency: int = 5  # GitHub web API concurrency


def _require(data: dict, key: str, section: str) -> str:
    """Extract a required config key with a helpful error on missing."""
    value = data.get(key)
    if not value:
        console.print(
            f"[red]✗[/red] Missing required config key: "
            f"[bold]{section}.{key}[/bold]"
        )
        sys.exit(1)
    return value


def load_config(path: Path | None = None) -> Config:
    if path is None:
        path = Path("config.toml")

    if not path.exists():
        console.print(f"[red]✗[/red] Config file not found: [bold]{path}[/bold]")
        console.print(
            "  Run [cyan]cp config.example.toml config.toml[/cyan] "
            "and fill in your credentials."
        )
        sys.exit(1)

    with open(path, "rb") as f:
        raw = tomllib.load(f)

    if "github" not in raw:
        console.print("[red]✗[/red] Missing [bold][github][/bold] section in config.")
        sys.exit(1)
    if "llm" not in raw:
        console.print("[red]✗[/red] Missing [bold][llm][/bold] section in config.")
        sys.exit(1)

    gh = raw["github"]
    session = gh.get("session", {})
    llm = raw["llm"]

    return Config(
        github=GitHubConfig(
            username=_require(gh, "username", "github"),
            token=_require(gh, "token", "github"),
            cookies=_require(session, "cookies", "github.session"),
        ),
        llm=LLMConfig(
            base_url=_require(llm, "base_url", "llm"),
            api_key=_require(llm, "api_key", "llm"),
            model=_require(llm, "model", "llm"),
            concurrency=llm.get("concurrency", 3),
        ),
        concurrency=session.get("concurrency", 5),
    )
