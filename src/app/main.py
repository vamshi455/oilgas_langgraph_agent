from __future__ import annotations
import sys
from langchain_core.messages import HumanMessage
from .graph import build_graph

def run_cli(query: str):
    graph = build_graph()
    result = graph.invoke({"messages": [HumanMessage(content=query)]})
    # Print only the final AI message
    for m in result["messages"][::-1]:
        if m.type == 'ai':
            print(m.content)
            break

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m app.main \"your question or task...\"")
        sys.exit(1)
    run_cli(" ".join(sys.argv[1:]))
