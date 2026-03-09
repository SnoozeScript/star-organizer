import asyncio
from collections.abc import Callable

import httpx
from rich.console import Console

from .config import GitHubConfig
from .models import StarredRepo

console = Console(stderr=True)

_MAX_RETRIES = 3
_RETRY_BACKOFF = 1.5  # seconds, multiplied by attempt number


async def _request_with_retry(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    **kwargs,
) -> httpx.Response:
    """Make an HTTP request with retry + exponential backoff on transient errors."""
    last_exc: Exception | None = None
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            resp = await client.request(method, url, **kwargs)
            if resp.status_code < 500:
                return resp
            # Server error — worth retrying
            last_exc = httpx.HTTPStatusError(
                f"Server error {resp.status_code}",
                request=resp.request,
                response=resp,
            )
        except (httpx.TimeoutException, httpx.ConnectError) as exc:
            last_exc = exc

        if attempt < _MAX_RETRIES:
            wait = _RETRY_BACKOFF * attempt
            console.print(
                f"  [dim]Retry {attempt}/{_MAX_RETRIES} for {url} "
                f"(waiting {wait:.1f}s)...[/dim]"
            )
            await asyncio.sleep(wait)

    # Exhausted retries — raise the last error
    raise last_exc  # type: ignore[misc]


async def fetch_starred_repos(
    cfg: GitHubConfig,
    on_page: Callable[[int, int], None] | None = None,
) -> list[StarredRepo]:
    """Fetch all starred repos via GitHub REST API with pagination.

    on_page(page, count_so_far) is called after each page if provided.
    """
    repos: list[StarredRepo] = []
    url = "https://api.github.com/user/starred"
    headers = {
        "Authorization": f"Bearer {cfg.token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    async with httpx.AsyncClient(headers=headers, timeout=30) as client:
        page = 1
        while True:
            resp = await _request_with_retry(
                client, "GET", url, params={"per_page": "100", "page": str(page)}
            )
            resp.raise_for_status()

            data = resp.json()
            if not data:
                break

            for item in data:
                repos.append(
                    StarredRepo(
                        id=item["id"],
                        full_name=item["full_name"],
                        description=item.get("description") or "",
                        language=item.get("language") or "",
                        topics=item.get("topics") or [],
                        html_url=item["html_url"],
                    )
                )

            if on_page:
                on_page(page, len(repos))

            if 'rel="next"' not in resp.headers.get("link", ""):
                break
            page += 1

    return repos
