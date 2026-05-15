from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from prompt_toolkit.shortcuts import clear

if TYPE_CHECKING:
    from agent.console.session import ChatSession


SlashHandler = Callable[["ChatSession", list[str]], None]
COMMANDS: dict[str, SlashHandler] = {}


def register(name: str) -> Callable[[SlashHandler], SlashHandler]:
    def deco(fn: SlashHandler) -> SlashHandler:
        COMMANDS[name] = fn
        return fn
    return deco


def dispatch(line: str, session: "ChatSession") -> None:
    parts = line.strip().split()
    if not parts:
        return
    name, args = parts[0], parts[1:]
    handler = COMMANDS.get(name)
    if handler is None:
        print(f"Unknown command: {name}. Try /help.")
        return
    handler(session, args)


@register("/help")
def _help(session: "ChatSession", args: list[str]) -> None:
    """List available slash commands."""
    for name, fn in COMMANDS.items():
        doc = (fn.__doc__ or "").strip().splitlines()[0] if fn.__doc__ else ""
        print(f"  {name:<10} {doc}")


@register("/clear")
def _clear(session: "ChatSession", args: list[str]) -> None:
    """Clear the screen and conversation history."""
    clear()
    session.history.clear()


@register("/history")
def _history(session: "ChatSession", args: list[str]) -> None:
    """Show prior turns in this session."""
    if not session.history:
        print("(no history yet)")
        return
    for i, turn in enumerate(session.history, 1):
        print(f"[{i}] > {turn.user}")
        print(f"    [agent] {turn.agent}")


@register("/exit")
def _exit(session: "ChatSession", args: list[str]) -> None:
    """Close the session and return to the shell."""
    raise EOFError
