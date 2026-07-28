import argparse
import sys
from langchain_core.messages import HumanMessage
from src.graph.orchestrator import build_inventory_control_tower

def main():
    # Set up production-style Argument Parsing
    parser = argparse.ArgumentParser(description="AI Inventory Control Tower Orchestrator")
    parser.add_argument("--part", type=str, required=True, help="The M-Code / Part ID to investigate (e.g., HYD-1032, ELEC-009, CONV-884)")
    args = parser.parse_args()
    
    target_part = args.part.upper()

    print(f"Initializing AI Neural Activity Monitor for Part: {target_part}...\n")
    app = build_inventory_control_tower()
    
    initial_state = {
        "messages": [
            HumanMessage(
                content=f"System Alert: Initiate a full supply chain risk scan for part {target_part}. "
                        "All specialist agents must report their findings."
            )
        ],
        "current_part_id": target_part,
        "active_alerts": [],
        "next_agent": ""
    }
    
    # Thread ID dynamically assigned based on the queried part
    config = {"configurable": {"thread_id": f"run_{target_part.lower()}"}}
    
    print("Executing Multi-Agent Orchestration Workflow...\n")
    print("=" * 60)
    
    for output in app.stream(initial_state, config, stream_mode="updates"):
        for node_name, state_update in output.items():
            print(f"-> Completed execution step: [{node_name}]")
            
    print("=" * 60)
    print("\nFINAL ORCHESTRATION SYNTHESIS:\n")
    
    final_state = app.get_state(config)
    if final_state and "messages" in final_state.values:
        print(final_state.values["messages"][-1].content)
    else:
        print("Error: Could not retrieve final messages from the orchestration state.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExecution aborted by user.")
        sys.exit(1)