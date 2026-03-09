import asyncio

from agents import Runner
from dotenv import load_dotenv
from openai.types.responses import ResponseTextDeltaEvent
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt

from app_agents import orchestration_agent

load_dotenv()
console = Console()

_always_approved_tools: set[str] = set()


def prompt_approval(tool_name: str, arguments: object | None = None) -> bool:
    console.print(
        Panel(
            f"Approve tool call: {tool_name}",
            title=f"Tool Approval: {tool_name}",
            subtitle="Approve this tool call?",
            border_style="yellow",
        )
    )
    return Confirm.ask("[bold yellow]Approve[/bold yellow]", default=False)


async def run_query(question: str) -> None:
    console.rule("[bold cyan]Movie Agent[/bold cyan]")
    current_input = question

    while True:
        result = Runner.run_streamed(orchestration_agent, current_input)

        async for event in result.stream_events():
            if event.type == "raw_response_event" and isinstance(
                event.data, ResponseTextDeltaEvent
            ):
                console.out(event.data.delta, end="")

            if event.type == "agent_updated_stream_event":
                continue

            if event.type == "run_item_stream_event":
                if event.item.type == "tool_call_item":
                    console.print("[dim]Running tool...[/dim]")
                elif event.item.type == "tool_call_output_item":
                    continue

        if not result.interruptions:
            break

        state = result.to_state()
        for interruption in result.interruptions:
            tool_name = interruption.name or "unknown_tool"
            call_id = interruption.call_id
            # Auto-approve tools the user permanently approved in this session,
            # or ones already recorded as approved in the current run context.
            if tool_name in _always_approved_tools:
                state.approve(interruption, always_approve=True)
                continue
            already_approved = state._context.is_tool_approved(tool_name, call_id)
            if already_approved:
                state.approve(interruption)
                continue
            approved = await asyncio.get_running_loop().run_in_executor(
                None,
                prompt_approval,
                tool_name,
                interruption.arguments,
            )
            if approved:
                _always_approved_tools.add(tool_name)
                state.approve(interruption, always_approve=True)
            else:
                state.reject(interruption)

        current_input = state

    console.rule()


async def main() -> None:
    console.print("[bold cyan]Movie Agent Terminal[/bold cyan]")
    console.print("Ask a movie database question. Type 'exit' or 'quit' to stop.\n")

    try:
        for _ in iter(int, 1):
            question = Prompt.ask("[bold yellow]Question[/bold yellow]").strip()

            if question.lower() in {"exit", "quit"}:
                console.print("[bold green]Goodbye![/bold green]")
                break

            if not question:
                console.print("[red]Please enter a question.[/red]")
                continue

            await run_query(question)
    except EOFError, KeyboardInterrupt:
        console.print("\n[bold green]Goodbye![/bold green]")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except EOFError, KeyboardInterrupt:
        pass
