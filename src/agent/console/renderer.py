import sys
from typing import AsyncIterator


async def stream(chunks: AsyncIterator[str], prefix: str = "[agent] ") -> str:
    """Print prefix once, then stream chunks to stdout. Returns the full text."""
    sys.stdout.write(prefix)
    sys.stdout.flush()
    parts: list[str] = []
    async for chunk in chunks:
        parts.append(chunk)
        sys.stdout.write(chunk)
        sys.stdout.flush()
    sys.stdout.write("\n")
    sys.stdout.flush()
    return "".join(parts)
