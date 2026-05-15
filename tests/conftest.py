import json
import os
import re
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from agent.env import load_app_environment

load_app_environment()

READY_RE = re.compile(r"^AGENT READY socket=(.+)$")
READY_TIMEOUT = 10.0


@pytest.fixture(scope="session")
def agent_server():
    if not os.environ.get("OPENAI_API_KEY"):
        pytest.skip("OPENAI_API_KEY not set — skipping agent integration tests")
    proc = subprocess.Popen(
        [sys.executable, "-m", "agent", "start"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    socket_path = None
    deadline = time.monotonic() + READY_TIMEOUT
    try:
        while time.monotonic() < deadline:
            if proc.stdout is None:
                break
            line = proc.stdout.readline()
            if not line:
                if proc.poll() is not None:
                    raise RuntimeError(
                        f"agent start exited (code={proc.returncode}) before ready signal"
                    )
                continue
            m = READY_RE.match(line.strip())
            if m:
                socket_path = Path(m.group(1)).expanduser()
                break
        if socket_path is None:
            raise TimeoutError("agent start did not emit ready signal within 10s")
        yield socket_path
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        if socket_path and socket_path.exists():
            try:
                os.unlink(socket_path)
            except OSError:
                pass


@pytest.fixture
def socket_path(agent_server):
    return agent_server


def ask(socket_path: Path, query: str, timeout: float = 20.0) -> str:
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect(str(socket_path))
    try:
        s.sendall((json.dumps({"query": query}) + "\n").encode())
        buf = b""
        chunks: list[str] = []
        while True:
            data = s.recv(4096)
            if not data:
                break
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                if not line:
                    continue
                msg = json.loads(line)
                if msg.get("done"):
                    return "".join(chunks)
                if "chunk" in msg:
                    chunks.append(msg["chunk"])
        return "".join(chunks)
    finally:
        s.close()
