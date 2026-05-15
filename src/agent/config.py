import os
from pathlib import Path

DEFAULT_SOCKET_PATH = Path("~/.agent/agent.sock").expanduser()
DEFAULT_LOG_LEVEL = "info"
DEFAULT_MODEL = "gpt-5.4-nano"


def openai_model() -> str:
    return os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
