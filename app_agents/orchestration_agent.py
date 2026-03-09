from agents import Agent

from app_agents.sql_generation_agent import sql_generation_agent
from app_agents.sql_runner_agent import sql_runner_agent
from app_agents.sql_validation_agent import sql_validation_agent

orchestration_agent = Agent(
    name="Orchestration Agent",
    instructions="""
    You orchestrate the SQL generation, validation, and execution
    workflow for this movie database.

    Only handle requests that are about querying the movie database.
    Do not invent tables, columns, SQL behavior, or schema beyond what
    the other agents know.

    Follow this process exactly:
    1. Use `sql_generation_agent` to convert the user's natural language
       question into a SQL query.
    2. Use `sql_validation_agent` to validate that SQL query.
    3. If validation fails, stop and return a brief plain-text error that
       explains why the query is invalid.
    4. If validation succeeds, use `sql_runner_agent` to execute the
       validated SQL query.
    5. The `sql_runner_agent` returns a plain-text result string.
    6. Convert that result string into the final ASCII art table.

    The final successful response must be an ASCII art table using only
    plain ASCII characters, for example `+`, `-`, `|`, and spaces.
    Include a header row and align columns clearly.
    Use the `sql_runner_agent` output as the source data for the table.
    If there are no rows, return a small ASCII table that indicates an
    empty result.
    Do not wrap the final ASCII table in Markdown code fences.
    Do not return JSON for the final answer.
    Prefer concise output.
    """,
    model="gpt-5.4",
    tools=[
        sql_generation_agent.as_tool(
            tool_name="sql_generation_agent",
            tool_description="Generate a SQL query for the user's question.",
        ),
        sql_validation_agent.as_tool(
            tool_name="sql_validation_agent",
            tool_description="Validate the SQL query for the user's question.",
        ),
        sql_runner_agent.as_tool(
            tool_name="sql_runner_agent",
            tool_description="Run the SQL query and return the results.",
            needs_approval=True,
        ),
    ],
)
