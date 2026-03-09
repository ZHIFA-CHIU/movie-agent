# AGENTS.md

## Purpose

This repository contains a terminal-based movie database agent built with the OpenAI Agents SDK, PostgreSQL, and `rich`.

The main workflow is:

1. `main.py` reads a user question from the terminal.
2. `app_agents/sql_generation_agent.py` converts the question into SQL.
3. `app_agents/sql_validation_agent.py` validates the SQL and runs `EXPLAIN`.
4. `app_agents/sql_runner_agent.py` executes the validated query.
5. `app_agents/orchestration_agent.py` coordinates the flow and formats the final answer.

## Working Rules

- Use `uv` for dependency management and command execution.
- Keep changes small and targeted; prefer simple Python over extra abstraction.
- Do not commit or expose secrets from `.env`.
- Do not commit local IMDB data files from `dataset/`; that folder is for local downloads only.
- Preserve the read-only database contract: generated SQL must stay limited to `SELECT`/`WITH`.
- Do not invent schema beyond `title_basics` and `title_ratings` unless the repository is updated to support it.
- Keep terminal output concise and user-friendly.
- Prefer ASCII-safe output because the orchestration agent is instructed to render plain ASCII tables.

## Setup And Run

Install dependencies:

```bash
uv sync --dev
```

Download the required IMDB datasets into `dataset/`:

- [https://datasets.imdbws.com/title.basics.tsv.gz](https://datasets.imdbws.com/title.basics.tsv.gz)
- [https://datasets.imdbws.com/title.ratings.tsv.gz](https://datasets.imdbws.com/title.ratings.tsv.gz)

Example:

```bash
mkdir -p dataset
curl -L https://datasets.imdbws.com/title.basics.tsv.gz -o dataset/title.basics.tsv.gz
curl -L https://datasets.imdbws.com/title.ratings.tsv.gz -o dataset/title.ratings.tsv.gz
```

Run the app:

```bash
uv run python main.py
```

Start PostgreSQL:

```bash
docker compose up -d
```

## Validation

Before finishing substantial code changes, run:

```bash
uv run ruff check .
uv run ruff format .
uv run mypy
```

Note: `mypy` is currently configured only for `main.py` in `pyproject.toml`.

## Project Notes

- Database access lives in `db/db.py` and requires `DATABASE_URL`.
- Docker expects local files at `dataset/title.basics.tsv.gz` and `dataset/title.ratings.tsv.gz`.
- The runner currently fetches at most 5 rows and reports truncation.
- If you change agent prompts, keep the responsibilities between generation, validation, execution, and orchestration clearly separated.
