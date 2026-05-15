# Financial Agent CLI

Two commands, exposed via the `agent` entry point.

## Setup

```
uv sync
source .venv/bin/activate
```

## `agent start`

Starts the agent and blocks until interrupted.

```
agent start
```

On startup the process prints a single line `AGENT READY socket=<path>` to stdout, then blocks serving requests on that Unix socket until interrupted. Tooling and tests should wait for this line before connecting.

## `agent chat`

Opens an interactive console connected to a running agent.

```
agent chat
```

Slash commands inside the console: `/help`, `/clear`, `/history`, `/exit`.
Multi-line input: `Esc, Enter`. Exit: `Ctrl+D` or `/exit`.

## Tests

From the project venv (see Setup), install the test extras and run pytest:

```
uv sync --extra test
source .venv/bin/activate
pytest
```

Integration tests spawn `agent start` and require `OPENAI_API_KEY` in the
environment (or in a `.env` file at the project root — see `.env.example`).
Tests are skipped when the key is not set.

