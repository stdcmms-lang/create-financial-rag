# Financial Agent — Implementation Test

Implement a **financial Q&A agent** that ingests the SEC 10-Q filings in [`data/`](data/) and answers freeform questions about them. This is a timed exercise: use AI to help you finish the implementation in the time window. Work inside the provided Python CLI (`agent start` / `agent chat`); any retrieval, chunking, and prompting approach is fine.

## What to build

On startup, your agent should **ingest and index** the HTML documents under `data/` (one filing per company, named like `AAPL_10Q_…htm`). When a user asks a question—via the interactive console or the Unix-socket protocol—responses should be **grounded in those filings** (revenue, risks, segment data, etc.).

The CLI contract, socket protocol, and slash commands are defined in [`agent-interface.md`](agent-interface.md). The starter server forwards queries to the model without retrieval; replace that with your RAG pipeline while keeping the same `agent start` / `agent chat` interface and ready signal (`AGENT READY socket=<path>`).

## Quick check

see [`agent-interface.md`](agent-interface.md) for more information:

```bash
source .venv/bin/activate
pip install -e '.[test]'
pytest
```

## How you will be evaluated

| Dimension | What we look for |
|-----------|------------------|
| **Accuracy** | How many questions the agent answers correctly—answers should match the facts in the filings (figures, dates, company-specific details). |
| **Adaptability** | Your ingestion should handle **all** files in `data/` generically (same HTML format); tests may add filings for companies beyond the ones provided, without code changes. |

