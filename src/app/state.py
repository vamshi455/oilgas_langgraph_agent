from __future__ import annotations
from typing import TypedDict, List, Any
from langgraph.graph import MessagesState

# We can extend MessagesState if needed. For now, MessagesState gives us:
# state = { "messages": List[BaseMessage] }
class AgentState(MessagesState):
    pass
