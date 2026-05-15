import asyncio
import json
from pathlib import Path
from typing import Any, AsyncIterator


class AgentClient:
    """Client that talks to a running `agent start` over a Unix socket.

    The server handles one request per connection and closes when done,
    so each `send()` opens a fresh connection rather than reusing one.
    """

    def __init__(self, socket_path: Path) -> None:
        self.socket_path = socket_path

    async def connect(self) -> None:
        # No persistent connection; verify the socket is reachable.
        _, writer = await asyncio.open_unix_connection(str(self.socket_path))
        writer.close()
        try:
            await writer.wait_closed()
        except OSError:
            pass

    async def send(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        reader, writer = await asyncio.open_unix_connection(str(self.socket_path))
        try:
            payload: dict[str, Any] = {"messages": messages}
            writer.write((json.dumps(payload) + "\n").encode())
            await writer.drain()
            while True:
                raw = await reader.readline()
                if not raw:
                    break
                try:
                    msg = json.loads(raw.decode())
                except json.JSONDecodeError:
                    continue
                if msg.get("done"):
                    break
                if "chunk" in msg and isinstance(msg["chunk"], str):
                    yield msg["chunk"]
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass

    async def close(self) -> None:
        return
