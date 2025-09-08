from __future__ import annotations
from fastapi import FastAPI
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from .graph import build_graph

app = FastAPI(title="Oil & Gas LangGraph Agent")
graph = build_graph()

class Query(BaseModel):
    query: str

@app.post("/ask")
def ask(q: Query):
    res = graph.invoke({"messages": [HumanMessage(content=q.query)]})
    # Return only the last AI message for simplicity
    ai_text = next((m.content for m in reversed(res["messages"]) if m.type == 'ai'), "")
    return {"answer": ai_text}
