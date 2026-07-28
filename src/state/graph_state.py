from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    """
    Represents the shared state of the LangGraph multi-agent system.
    """
    # LangGraph requires a 'messages' key to track the conversation history.
    # The 'operator.add' reducer ensures new messages are appended, not overwritten.
    messages: Annotated[Sequence[BaseMessage], operator.add]
    
    # Custom state variables for our Supply Chain Use Case
    current_part_id: str
    active_alerts: list[str]
    
    # Used by the Supervisor to dictate routing flow
    next_agent: str