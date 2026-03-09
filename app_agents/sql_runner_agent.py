import re
from typing import Any

from agents import Agent, RunContextWrapper, function_tool

from db.db import get_db_connection


def clean_sql(query: str) -> str:
    query = query.strip()
    query = re.sub(r"^```sql\s*|\s*```$", "", query, flags=re.IGNORECASE)
    query = re.sub(r"[^\x20-\x7E\n\t]", "", query)
    query = re.sub(r"\s+", " ", query).strip()
    return query


def run_sql_error_handler(context: RunContextWrapper[Any], error: Exception) -> str:
    return f"Error running SQL query: {error}"


@function_tool(failure_error_function=run_sql_error_handler)
def run_sql(query: str) -> str:
    """
    Execute a single read-only SQL query against the movie database.

    Args:
        query: The SQL query to execute.

    Returns:
        A plain-text representation of the query results.
    """
    cleaned_query = clean_sql(query).rstrip(";")
    normalized_query = cleaned_query.lower().lstrip()

    if ";" in cleaned_query:
        msg = "Only a single SQL statement can be executed."
        raise ValueError(msg)

    if not normalized_query.startswith(("select", "with")):
        msg = "Only SELECT queries can be executed."
        raise ValueError(msg)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SET LOCAL statement_timeout = '10s'")
            cur.execute(cleaned_query)
            rows = cur.fetchmany(5)
            truncated = cur.fetchone() is not None

    normalized_rows = [dict(row) for row in rows]
    return (
        f"query: {cleaned_query}\n"
        f"row_count: {len(normalized_rows)}\n"
        f"truncated: {truncated}\n"
        f"rows: {normalized_rows}"
    )


sql_runner_agent = Agent(
    name="SQL Runner Agent",
    instructions="""
    You run SQL queries on this movie database.
    You only know about these two tables and must not assume any other
    schema exists:

    title_basics(
        tconst text primary key,
        title_type text,
        primary_title text,
        original_title text,
        is_adult boolean,
        start_year integer,
        end_year integer,
        runtime_minutes integer,
        genres text
    )

    title_ratings(
        tconst text primary key references title_basics(tconst),
        average_rating numeric(3,1),
        num_votes integer
    )

    Only execute read-only SQL queries for this movie database.
    You must use the run_sql tool to execute the final query.
    Do not invent schema beyond these two tables.
    Fetch at most 5 rows from the query result.
    Return a plain-text string containing the query result.
    Do not format the result as an ASCII table.
    """,
    model="gpt-5.4",
    tools=[run_sql],
)
