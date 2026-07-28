from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from pydantic import BaseModel
from typing import Literal

from src.state.graph_state import AgentState
from src.agents.prompts import SUPERVISOR_PROMPT

# Define the exact output schema we expect from the Supervisor
class Route(BaseModel):
    next_agent: Literal[
        "Demand_Intelligence", 
        "Lead_Time_Tracker", 
        "Replenishment_Agent", 
        "Forecast_Engine", 
        "Obsolescence_Scanner", 
        "FINISH"
    ]

def supervisor_node(state: AgentState):
    """
    Acts as the Orchestrator. Analyzes the state and determines the next specialist agent.
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    # Enforce the LLM to reply using the Pydantic Route schema
    supervisor_chain = llm.with_structured_output(Route)
    
    # Format the prompt with the current part ID being investigated
    formatted_prompt = SUPERVISOR_PROMPT.format(current_part_id=state["current_part_id"])
    system_msg = SystemMessage(content=formatted_prompt)
    
    # Execute the LLM to get the routing decision
    route_result = supervisor_chain.invoke([system_msg] + state["messages"])
    
    # Update the 'next_agent' key in the shared Graph State
    return {"next_agent": route_result.next_agent}