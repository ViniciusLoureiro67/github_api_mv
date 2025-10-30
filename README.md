# GitHub API Consumer (CLI) — Sorting Demo

This repo shows how to **consume the GitHub REST API (v2022-11-28)** and present a **sorting method**
using API features (server-side `sort`/`direction`) and a **local sorting** fallback.

No frontend — just a simple Python CLI.

## What it does

- Lists public repos for a user/org using `/users/{username}/repos` or `/orgs/{org}/repos`
- Supports **API-side sort** (`created`, `updated`, `pushed`, `full_name`) with `--order asc|desc`
- Demonstrates **local sort** (e.g., by `stargazers_count`, `forks_count`, `open_issues_count`) if you choose `--local-sort`
- Supports **search repositories** via `/search/repositories` with `--api-sort stars|forks|help-wanted-issues|updated`
- Handles pagination and pretty-prints selected fields
- Optional auth via `GITHUB_TOKEN` (recommended to avoid rate limits)

> Docs: Quickstart & endpoints → https://docs.github.com/en/rest?apiVersion=2022-11-28

## Requirements

- Python 3.9+
- `pip install -r requirements.txt`

## Setup

1. (Optional) Create a **Personal Access Token** and export it as `GITHUB_TOKEN` to raise your rate limit.
   ```bash
   export GITHUB_TOKEN=ghp_xxx   # PowerShell: setx GITHUB_TOKEN ghp_xxx
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### List repos of a **user**

```bash
python -m src.main list-user-repos viniciusloureiro67 --api-sort updated --order desc --per-page 50
```

### List repos of an **org**

```bash
python -m src.main list-org-repos github --api-sort pushed --order desc
```

### Local sorting (client-side)

```bash
python -m src.main list-user-repos torvalds --local-sort stargazers_count --order desc --limit 10
```

### Search repositories (API sort supports: `stars|forks|help-wanted-issues|updated`)

```bash
python -m src.main search-repos "language:python requests" --api-sort stars --order desc --limit 5
```

### Output example

```
name                          stars  forks  issues  updated_at           html_url
----------------------------  -----  -----  ------  -------------------  ----------------------------------------------
linux                         172k   56k    4692    2025-10-26T12:34:56  https://github.com/torvalds/linux
```

## Notes on Sorting

- **Server-side (recommended when available):**
  - `/users/{u}/repos` and `/orgs/{o}/repos` support `?sort=created|updated|pushed|full_name&direction=asc|desc`
  - `/search/repositories` supports `?sort=stars|forks|help-wanted-issues|updated&order=`
- **Client-side (local):** if an API doesn't support a particular field, we fetch then sort locally.

## Run tests (basic smoke)

```bash
python -m src.main --help
```

## License

MIT
