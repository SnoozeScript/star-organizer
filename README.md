# ⭐ Star Organizer

Automatically categorize your GitHub starred repos into **Star Lists** using an LLM.

GitHub's official API doesn't support Star Lists — this tool uses reverse-engineered web APIs (session cookie + CSRF token) to create lists and assign repos.

## ✨ Features

- **LLM-powered categorization** — repos are grouped into meaningful lists (AI/ML, DevOps, CLI Tools, etc.)
- **Incremental** — only newly starred repos are sent to the LLM; results are cached locally
- **Concurrent** — parallel requests for fast list creation and repo assignment
- **Safe** — dry-run mode to preview changes before applying
- **Retry-resilient** — automatic retries with backoff on transient failures

## 🔧 How It Works

1. Fetch all your starred repos via the GitHub REST API
2. Fetch existing Star Lists via the GitHub web API
3. Send repo metadata to an LLM for categorization
4. Create new lists and assign repos accordingly

## 📦 Setup

```bash
uv sync
cp config.example.toml config.toml
```

Edit `config.toml` with your credentials:

```toml
[github]
username = "your-username"
token = "ghp_xxxx"                    # GitHub personal access token

[github.session]
cookies = "_octo=...; user_session=...; logged_in=yes; ..."
concurrency = 5                       # GitHub web API concurrency

[llm]
base_url = "https://api.openai.com/v1"
api_key = "sk-xxxx"
model = "gpt-4o"
concurrency = 3                       # Max concurrent LLM batch requests
```

### Getting Cookies

1. Open [github.com](https://github.com) in your browser
2. DevTools (`F12`) → **Network** tab → any `github.com` request → **Headers** → **Cookie**
3. Copy the full cookie string

> **Note:** Session cookies expire periodically. Refresh if you get CSRF or 403 errors.

## 🚀 Usage

```bash
# Preview categorization without making changes
uv run python -m star_organizer --dry-run

# Run and apply changes (will ask for confirmation)
uv run python -m star_organizer

# Skip cache (re-fetch repos & re-categorize)
uv run python -m star_organizer --no-cache

# Enable debug output for GitHub web API calls
uv run python -m star_organizer --debug

# Use a custom config path
uv run python -m star_organizer --config path/to/config.toml

# Show all options
uv run python -m star_organizer --help
```

## 📄 License

MIT
