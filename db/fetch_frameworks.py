"""Downloads real data on open-source AI/dev tool projects from GitHub's public API
and saves it to db/data/frameworks.csv.

Source: GitHub REST API, https://api.github.com/repos/{owner}/{repo}
No login or key is needed for this many requests, so there is nothing to put in .env.

Run it with: uv run python db/fetch_frameworks.py
"""

import time
from pathlib import Path

import requests

# One real GitHub repository per row, picked because BabsonAI Labs' three project
# categories (LLM app, data pipeline, internal tool) each need a few well-known tools.
REPOS = [
    ("langchain-ai/langchain", "LLM app"),
    ("run-llama/llama_index", "LLM app"),
    ("ollama/ollama", "LLM app"),
    ("openai/openai-python", "LLM app"),
    ("huggingface/transformers", "LLM app"),
    ("apache/airflow", "data pipeline"),
    ("dbt-labs/dbt-core", "data pipeline"),
    ("PrefectHQ/prefect", "data pipeline"),
    ("great-expectations/great_expectations", "data pipeline"),
    ("duckdb/duckdb", "data pipeline"),
    ("streamlit/streamlit", "internal tool"),
    ("gradio-app/gradio", "internal tool"),
    ("marimo-team/marimo", "internal tool"),
    ("pallets/flask", "internal tool"),
]


def fetch_repo(full_name):
    """Gets one repository's real, current stats from GitHub. Returns a dict, or
    None if the request failed (so one bad name does not stop the whole script)."""
    url = f"https://api.github.com/repos/{full_name}"
    response = requests.get(url, headers={"Accept": "application/vnd.github+json"}, timeout=20)
    if response.status_code != 200:
        print(f"  skipped {full_name}: HTTP {response.status_code}")
        return None
    body = response.json()
    return {
        "repo": full_name,
        "name": body["name"],
        "stars": body["stargazers_count"],
        "open_issues": body["open_issues_count"],
        "language": body["language"] or "",
        "pushed_at": body["pushed_at"][:10],
        "url": body["html_url"],
    }


def main():
    rows = []
    for full_name, category in REPOS:
        print(f"fetching {full_name} ...")
        repo = fetch_repo(full_name)
        if repo is not None:
            repo["category"] = category
            rows.append(repo)
        time.sleep(1)  # stays well under GitHub's rate limit for anonymous requests

    out_path = Path(__file__).parent / "data" / "frameworks.csv"
    columns = ["repo", "name", "category", "stars", "open_issues", "language", "pushed_at", "url"]
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(",".join(columns) + "\n")
        for row in rows:
            values = [str(row[c]).replace(",", ";") for c in columns]
            f.write(",".join(values) + "\n")

    print(f"wrote {len(rows)} of {len(REPOS)} repos to {out_path}")


if __name__ == "__main__":
    main()
