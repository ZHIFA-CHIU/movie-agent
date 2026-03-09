# Movie Agent

This project is a terminal-based movie database agent built with the
OpenAI Agents SDK, PostgreSQL, and `rich`.

It uses IMDB data loaded into Postgres and lets you ask movie database
questions interactively from the terminal.

## Features

- terminal app with a simple interactive question loop
- SQL generation agent for movie database questions
- SQL validation agent with Postgres `EXPLAIN`
- SQL runner agent for read-only queries
- streamed agent output in the terminal
- local PostgreSQL database loaded from IMDB datasets

## Setup

Install dependencies, including dev tools:

```bash
uv sync --dev
```

Create a `.env` file:

```env
OPENAI_API_KEY=your_key_here
DATABASE_URL=postgresql://imdb:imdb@localhost:5432/imdb
```

Create a local `dataset/` directory and download the required IMDB files:

- `title.basics.tsv.gz`: [https://datasets.imdbws.com/title.basics.tsv.gz](https://datasets.imdbws.com/title.basics.tsv.gz)
- `title.ratings.tsv.gz`: [https://datasets.imdbws.com/title.ratings.tsv.gz](https://datasets.imdbws.com/title.ratings.tsv.gz)

Example:

```bash
mkdir -p dataset
curl -L https://datasets.imdbws.com/title.basics.tsv.gz -o dataset/title.basics.tsv.gz
curl -L https://datasets.imdbws.com/title.ratings.tsv.gz -o dataset/title.ratings.tsv.gz
```

The `dataset/` directory is ignored by Git and is intended for local data files only.

## Run The App

Start the terminal app:

```bash
uv run python main.py
```

Then ask questions like:

```text
Show details for The Dark Knight
Top 5 movies by rating
Show 5 Christopher Nolan movies
```

Type `exit` or `quit` to stop.

## How It Works

The app uses a small agent workflow:

1. `sql_generation_agent` turns a movie question into SQL.
2. `sql_validation_agent` checks the SQL and runs `EXPLAIN`.
3. `sql_runner_agent` executes the validated SQL query.
4. `orchestration_agent` coordinates the flow and formats the final
   answer.

## Lint And Type Check

Run Ruff:

```bash
uv run ruff check .
```

Format imports and code with Ruff:

```bash
uv run ruff format .
```

Run MyPy:

```bash
uv run mypy
```

## IMDB Postgres Setup

This project includes a `docker-compose.yml` file that starts PostgreSQL and, on the first run, imports:

- `dataset/title.basics.tsv.gz`
- `dataset/title.ratings.tsv.gz`

Download sources:

- [IMDB title.basics.tsv.gz](https://datasets.imdbws.com/title.basics.tsv.gz)
- [IMDB title.ratings.tsv.gz](https://datasets.imdbws.com/title.ratings.tsv.gz)

Make sure those files exist in the local `dataset/` folder before starting Docker.

Start the database:

```bash
docker compose up -d
```

Postgres will be available at `localhost:5432` by default.

Default connection settings:

- database: `imdb`
- user: `imdb`
- password: `imdb`
- host: `localhost`
- port: `5432`

You can override them with environment variables before starting Docker:

- `IMDB_POSTGRES_DB`
- `IMDB_POSTGRES_USER`
- `IMDB_POSTGRES_PASSWORD`
- `IMDB_POSTGRES_PORT`

Connect with `psql`:

```bash
psql postgresql://imdb:imdb@localhost:5432/imdb
```

Or from inside the container:

```bash
docker compose exec postgres psql -U imdb -d imdb
```

Example query:

```sql
SELECT b.primary_title, b.start_year, r.average_rating, r.num_votes
FROM title_basics AS b
JOIN title_ratings AS r USING (tconst)
WHERE b.title_type = 'movie'
ORDER BY r.num_votes DESC
LIMIT 10;
```

Reset and re-import:

```bash
docker compose down -v
docker compose up -d
```
