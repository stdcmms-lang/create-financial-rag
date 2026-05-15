from __future__ import annotations

import asyncio
import json
import os
import signal
import sys
from pathlib import Path
from typing import Any

import click
from openai import AsyncOpenAI

from agent.config import DEFAULT_SOCKET_PATH, openai_model


def _build_messages(payload: dict[str, Any]) -> list[dict[str, str]]:
    raw = payload.get("messages")
    if isinstance(raw, list):
        out: list[dict[str, str]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            content = item.get("content")
            if role not in ("user", "assistant") or not isinstance(content, str):
                continue
            out.append({"role": role, "content": content})
        if out:
            return out
    q = payload.get("query")
    if isinstance(q, str) and q.strip():
        return [{"role": "user", "content": q}]
    return []


async def _write_line(writer: asyncio.StreamWriter, obj: dict[str, Any]) -> None:
    writer.write((json.dumps(obj) + "\n").encode())
    await writer.drain()


async def _handle_client(
    client: AsyncOpenAI,
    model: str,
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    try:
        line = await reader.readline()
        if not line:
            return
        try:
            payload = json.loads(line.decode())
        except json.JSONDecodeError:
            await _write_line(writer, {"chunk": "Invalid JSON in request."})
            await _write_line(writer, {"done": True})
            return
        if not isinstance(payload, dict):
            await _write_line(writer, {"chunk": "Request body must be a JSON object."})
            await _write_line(writer, {"done": True})
            return
        messages = _build_messages(payload)
        if not messages:
            await _write_line(writer, {"chunk": "Provide a non-empty query or messages list."})
            await _write_line(writer, {"done": True})
            return
        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                stream=True,
            )
            async for event in stream:
                choice = event.choices[0] if event.choices else None
                if choice is None:
                    continue
                delta = choice.delta
                piece = getattr(delta, "content", None)
                if piece:
                    await _write_line(writer, {"chunk": piece})
        except Exception:
            await _write_line(
                writer,
                {"chunk": "The model request did not complete. Check OPENAI_API_KEY and try again."},
            )
        await _write_line(writer, {"done": True})
    finally:
        writer.close()
        await writer.wait_closed()


async def _run_server(socket_path: str, model: str) -> None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY is not set.", file=sys.stderr)
        raise SystemExit(1)

    path = Path(socket_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()

    oai = AsyncOpenAI(api_key=api_key)

    async def client_connected(
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        await _handle_client(oai, model, reader, writer)

    server = await asyncio.start_unix_server(client_connected, path=socket_path)
    print(f"AGENT READY socket={socket_path}", flush=True)

    loop = asyncio.get_running_loop()
    stop = asyncio.Event()

    def _request_stop() -> None:
        stop.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _request_stop)
        except NotImplementedError:
            pass

    await stop.wait()
    server.close()
    await server.wait_closed()
    if path.exists():
        try:
            path.unlink()
        except OSError:
            pass


@click.command()
def start() -> None:
    """Start the agent process (blocks)."""
    socket_path = str(DEFAULT_SOCKET_PATH)
    model = openai_model()
    asyncio.run(_run_server(socket_path, model))
