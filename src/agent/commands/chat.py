import asyncio

import click

from agent.config import DEFAULT_SOCKET_PATH
from agent.console.session import ChatSession
from agent.console.transport import AgentClient


@click.command()
def chat() -> None:
    """Open an interactive console to talk to the agent."""
    client = AgentClient(DEFAULT_SOCKET_PATH)
    session = ChatSession(client=client, socket_path=DEFAULT_SOCKET_PATH, session_id=None)
    try:
        asyncio.run(session.run())
    except KeyboardInterrupt:
        pass
