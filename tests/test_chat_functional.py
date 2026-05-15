import re
from pathlib import Path

import pytest

from tests.conftest import ask

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
TICKER_RE = re.compile(r"^([A-Z]+)_10Q_.*\.htm$")


def _tickers() -> list[str]:
    return sorted({m.group(1) for f in DATA_DIR.glob("*_10Q_*.htm") if (m := TICKER_RE.match(f.name))})


def _chat(socket_path, query: str, capfd) -> str:
    reply = ask(socket_path, query, timeout=30.0)
    # Disable pytest's fd-level capture so chat is visible even on passing tests.
    with capfd.disabled():
        print("\n---------------------------------------------------------\n");
        print(f">>> {query}\n<<< {reply}", flush=True)
    return reply


def test_ready_signal(socket_path):
    # The fixture only yields once `AGENT READY socket=<path>` was parsed from stdout.
    assert socket_path is not None
    assert str(socket_path)


def test_simple_query_responds(socket_path, capfd):
    reply = _chat(socket_path, "hello", capfd)
    assert isinstance(reply, str) and reply.strip()


@pytest.mark.parametrize("ticker", _tickers())
def test_query_per_company(socket_path, ticker, capfd):
    reply = _chat(socket_path, f"What was {ticker}'s most recent quarterly revenue?", capfd)
    assert reply.strip(), f"empty reply for {ticker}"
    lower = reply.lower()
    assert "traceback" not in lower
    assert "error" not in lower


def test_multiple_queries_same_session(socket_path, capfd):
    for q in ["hello", "what companies do you know about?", "summarize AAPL"]:
        reply = _chat(socket_path, q, capfd)
        assert reply.strip(), f"empty reply for {q!r}"
