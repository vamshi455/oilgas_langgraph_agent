from __future__ import annotations
from typing import List
from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import Tool
from .tools import decline_curve_forecast, cost_per_barrel, policy_lookup
from .config import settings

TOOLS: List[Tool] = [decline_curve_forecast, cost_per_barrel, policy_lookup]

def build_graph():
    llm = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key)
    llm_with_tools = llm.bind_tools(TOOLS)

    def agent_node(state: MessagesState) -> MessagesState:
        # Call LLM; it may decide to use tools
        ai = llm_with_tools.invoke(state["messages"])
        messages = state["messages"] + [ai]

        # If the AI asked for tools, execute them and feed results back
        if hasattr(ai, "tool_calls") and ai.tool_calls:
            for tc in ai.tool_calls:
                name = tc["name"]
                args = tc.get("args", {})
                if name == decline_curve_forecast.name:
                    result = decline_curve_forecast.invoke(args)
                elif name == cost_per_barrel.name:
                    result = cost_per_barrel.invoke(args)
                elif name == policy_lookup.name:
                    result = policy_lookup.invoke(args)
                else:
                    result = {"error": f"Unknown tool {name}"}
                messages.append(ToolMessage(tool_call_id=tc["id"], content=str(result)))
            # After tools, call LLM again to produce a final answer
            final = llm.invoke(messages)
            messages.append(final)

        return {"messages": messages}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)
    graph.add_edge(START, "agent")
    graph.add_edge("agent", END)
    return graph.compile()
