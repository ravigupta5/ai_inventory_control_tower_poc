import sqlite3
import pandas as pd
from pathlib import Path
from langchain_core.tools import tool

# Dynamically locate the database file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "processed" / "erp_database.sqlite"

@tool
def check_inventory_level(part_id: str) -> str:
    """
    Queries the structured ERP database to return the current stock level, 
    reorder point, and location for a specific part ID (e.g., 'HYD-1032').
    """
    try:
        with sqlite3.connect(DB_PATH) as conn:
            query = f"SELECT * FROM inventory_ledger WHERE part_id = '{part_id}'"
            df = pd.read_sql_query(query, conn)
            
            if df.empty:
                return f"No inventory record found for Part ID: {part_id}"
            
            # Format the output for the LLM to read easily
            record = df.iloc[0]
            status = "CRITICAL STOCKOUT" if record['stock_on_hand'] <= 0 else "NORMAL"
            
            return (
                f"Part: {record['part_id']} | Desc: {record['description']} | "
                f"Location: {record['location']} | Stock: {record['stock_on_hand']} | "
                f"Reorder Point: {record['reorder_point']} | Status: {status}"
            )
    except Exception as e:
        return f"Database query failed: {str(e)}"


# @tool
# def run_demand_projection(part_id: str) -> str:
#     """
#     Simulates time-series forecasting to project monthly demand for a given part ID.
#     """
#     # Simple rule-based mock response for the PoC
#     if part_id == "HYD-1032":
#         return "Forecast Engine Alert: Predicted consumption spike of +35% over next 30 days due to planned heavy usage."
#     return f"Demand projection for {part_id}: Stable baseline consumption of 5 units/month."

# @tool
# def check_obsolescence_status(part_id: str) -> str:
#     """
#     Checks if a component is nearing end-of-life or has active supersession links.
#     """
#     if part_id == "HYD-1032":
#         return "Obsolescence Check: Part HYD-1032 is ACTIVE. No supersession links or write-off risks detected."
#     return f"Part {part_id} is active and fully supported by OEM."


@tool
def run_demand_projection(part_id: str) -> str:
    """
    Simulates time-series forecasting to project monthly demand for a given part ID.
    """
    # In a real environment, this would hit a predictive ML model. 
    # For this PoC, we instruct the agent to cross-reference this baseline with unstructured logs.
    return f"Baseline forecast for {part_id}: Historical average is 15 units/month. Please cross-reference with 'scan_unstructured_logs' for strategic operational spikes or drops."

@tool
def check_obsolescence_status(part_id: str) -> str:
    """
    Checks if a component is nearing end-of-life or has active supersession links.
    """
    # Pointing the agent back to the OEM bulletins in the vector store.
    return f"Lifecycle baseline for {part_id} loaded. Please use 'scan_unstructured_logs' to verify if any recent OEM Engineering Bulletins or End-of-Life (EOL) notices override this status."