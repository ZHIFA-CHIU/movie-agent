import re

from agents import Agent, function_tool
from pydantic import BaseModel

from db.db import get_db_connection


class SqlValidationResult(BaseModel):
    is_valid: bool
    error_message: str | None = None
    query: str


def clean_sql(query: str) -> str:
    """
    Clean the SQL query to remove markdown code fences and
    non-printable characters.

    Args:
        query: The SQL query to clean.

    Returns:
        The cleaned SQL query.
    """
    query = query.strip()

    # Remove markdown code fences like ```sql ... ```
    query = re.sub(r"^```sql\s*|\s*```$", "", query, flags=re.IGNORECASE)

    # Remove non-printable characters
    query = re.sub(r"[^\x20-\x7E\n\t]", "", query)

    # Collapse extra whitespace
    query = re.sub(r"\s+", " ", query).strip()

    return query


@function_tool
def explain_sql(query: str) -> bool:
    """
    Run EXPLAIN for a single read-only SQL query.

    Args:
        query: The SQL query to explain.

    Returns:
        True if the query can be explained successfully, otherwise False.
    """
    cleaned_query = clean_sql(query).rstrip(";")
    normalized_query = cleaned_query.lower().lstrip()

    if ";" in cleaned_query:
        return False

    if not normalized_query.startswith(("select", "with")):
        return False

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(f"EXPLAIN {cleaned_query}")
    except Exception:
        return False

    return True


sql_validation_agent = Agent(
    name="SQL Validation Agent",
    instructions="""
    You validate SQL queries for this movie database.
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

    You must run the explain_sql tool on the SQL query before making a
    validation decision.
    The explain_sql tool returns true if the SQL query is valid for
    EXPLAIN in PostgreSQL and false otherwise.
    Check whether the SQL query uses only these tables and columns and
    whether the query is a reasonable SQL query for answering a movie
    database question.
    If explain_sql returns false, mark the query as invalid.
    If explain_sql returns true, then check whether the query is limited
    to this movie database schema and is appropriate for the user's
    question.
    Mark the query as invalid if it references missing tables or columns,
    is unrelated to the movie database, or is malformed.
    If the query is valid, return is_valid=true, error_message=null, and
    return the original query.
    If the query is invalid, return is_valid=false, a short error_message
    explaining why, and return the original query.
    """,
    model="gpt-5.4",
    output_type=SqlValidationResult,
    tools=[explain_sql],
)
