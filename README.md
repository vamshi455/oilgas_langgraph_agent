# Oil & Gas LangGraph Agent (Medium)

A medium-complexity example project using **LangGraph** to build an AI agent
for common Oil & Gas workflows: decline-curve forecasting, cost estimation,
and policy lookup over local documents (no vector DB required).

## Features
- **LangGraph** orchestration with a single agent node (tool-calling LLM).
- **Tooling**
  - Decline-curve forecast (Arps) with simple CSV export.
  - OPEX / cost-per-barrel calculator.
  - Policy / SOP lookup over local Markdown files via lightweight keyword search.
- **CLI** (`python -m app.main`) and **FastAPI server** (`python -m app.server`).

## Quickstart
1. Python 3.10+ recommended.
2. Install deps:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your API key (OpenAI shown; swap with any LangChain-supported LLM if desired):
   ```bash
   cp .env.example .env
   # edit .env and set OPENAI_API_KEY
   ```
4. Run a sample query via CLI:
   ```bash
   python -m app.main "Forecast production for well A-12 for 12 months with qi=1200, Di=0.65, b=0.9"
   ```
5. Start the API server:
   ```bash
   uvicorn app.server:app --reload --port 8000
   ```

## Project Layout
```
oilgas_langgraph_agent/
├── .env.example
├── requirements.txt
├── pyproject.toml        # optional, deps are in requirements.txt too
├── README.md
├── data/
│   └── docs/             # local markdown knowledge base
├── src/
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── state.py
│       ├── tools.py
│       ├── graph.py
│       ├── main.py
│       └── server.py
└── tests/
    └── test_tools.py
```

## Notes
- This project uses **tool calling**; the LLM selects the right tool and the graph
  feeds the tool result back for final reasoning.
- Replace the model in `graph.py` with your preferred provider (OpenAI, Anthropic, etc.).
