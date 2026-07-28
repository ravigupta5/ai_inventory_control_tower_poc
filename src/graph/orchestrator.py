from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from src.state.graph_state import AgentState
from src.agents.specialist_nodes import (
    demand_intelligence_node, 
    lead_time_tracker_node, 
    replenishment_node, forecast_engine_node,
    obsolescence_scanner_node,
    synthesizer_node
)
from src.agents.supervisor import supervisor_node

def build_inventory_control_tower() -> StateGraph:
    """Builds and compiles the Multi-Agent Orchestration workflow."""
    
    # 1. Initialize the Graph with our State blueprint
    workflow = StateGraph(AgentState)
    
    # 2. Add all nodes to the workflow
    workflow.add_node("Supervisor", supervisor_node)
    workflow.add_node("Demand_Intelligence", demand_intelligence_node)
    workflow.add_node("Lead_Time_Tracker", lead_time_tracker_node)
    workflow.add_node("Replenishment_Agent", replenishment_node)
    workflow.add_node("Forecast_Engine", forecast_engine_node)
    workflow.add_node("Obsolescence_Scanner", obsolescence_scanner_node)
    workflow.add_node("Synthesizer", synthesizer_node)
    
    # 3. Define standard edges (Workers always report back to the Supervisor)
    workflow.add_edge("Demand_Intelligence", "Supervisor")
    workflow.add_edge("Lead_Time_Tracker", "Supervisor")
    workflow.add_edge("Replenishment_Agent", "Supervisor")
    workflow.add_edge("Forecast_Engine", "Supervisor")
    workflow.add_edge("Obsolescence_Scanner", "Supervisor")
    
    # 4. Define the conditional routing logic
    def route_from_supervisor(state: AgentState):
        """Returns the name of the next node based on Supervisor's output."""
        if state["next_agent"] == "FINISH":
            return "Synthesizer"
        return state["next_agent"]
    
    # Add the conditional edge coming out of the Supervisor
    workflow.add_conditional_edges(
        "Supervisor",
        route_from_supervisor,
        {
            "Demand_Intelligence": "Demand_Intelligence",
            "Lead_Time_Tracker": "Lead_Time_Tracker",
            "Replenishment_Agent": "Replenishment_Agent",
            "Forecast_Engine": "Forecast_Engine",
            "Obsolescence_Scanner": "Obsolescence_Scanner",
            "Synthesizer": "Synthesizer"
            
        }
    )
    
    # 5. Define entry and exit points
    workflow.add_edge(START, "Supervisor")
    workflow.add_edge("Synthesizer", END)

    # Initialize the memory checkpointer
    memory = MemorySaver()
    
    # Compile the graph WITH the checkpointer
    return workflow.compile(checkpointer=memory)
    
    # # Compile the graph into an executable application
    # return workflow.compile()