import os
import sqlite3
import pandas as pd
from faker import Faker
import random
from pathlib import Path

# Initialize Faker
fake = Faker()

# Dynamically calculate the Project Root Directory
# (__file__ -> generate_mock_data.py -> generators -> data -> inventory_control_tower_poc)
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Define absolute paths relative to Project Root
DB_PATH = PROJECT_ROOT / "data" / "processed" / "erp_database.sqlite"
DOCS_DIR = PROJECT_ROOT / "data" / "mock_documents"

# Ensure target directories exist inside the project tree
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def generate_structured_data():
    """Generates the SQLite relational database mimicking an ERP."""
    print(f"Generating structured ERP database at: {DB_PATH}")

    inventory_data = []
    locations = ["Sishen", "Kolomela", "Thabazimbi"]

    for _ in range(50):
        inventory_data.append({
            "part_id": f"PART-{fake.random_int(min=1000, max=9999)}",
            "description": fake.word().capitalize() + " Component",
            "location": random.choice(locations),
            "stock_on_hand": fake.random_int(min=10, max=100),
            "reorder_point": 15,
            "unit_cost_zar": fake.random_int(min=1000, max=50000),
        })

    # Inject Use Case 2.1 Crisis Scenario
    inventory_data.append({
        "part_id": "HYD-1032",
        "description": "High-Pressure Hydraulic Pump",
        "location": "Sishen",
        "stock_on_hand": 0,  # Critical Stockout
        "reorder_point": 5,
        "unit_cost_zar": 24500,
    })

    df_inventory = pd.DataFrame(inventory_data)

    with sqlite3.connect(DB_PATH) as conn:
        df_inventory.to_sql("inventory_ledger", conn, if_exists="replace", index=False)

    print("-> Successfully created inventory_ledger table.")


def generate_unstructured_data():
    """Generates text files representing ERP logs and shipping manifests."""
    print(f"Generating unstructured mock documents at: {DOCS_DIR}")

    for i in range(5):
        with open(DOCS_DIR / f"logistics_report_{i}.txt", "w") as f:
            f.write(f"Routine logistics update. {fake.paragraph()}")

    maintenance_log_content = """
    EMERGENCY WORK ORDER - SISHEN PIT
    Timestamp: 2026-07-24 08:00:00
    Issue: Severe cavitation and failure detected on Excavator EX-200.
    Required Action: Immediate replacement of part HYD-1032 required to prevent line shutdown.
    Status: Maintenance delayed pending part availability.
    """

    shipping_manifest_content = """
    SHIPPING MANIFEST & CUSTOMS DECLARATION - DURBAN PORT
    Shipment Ref: SHP-8829
    Contents: 5x HYD-1032 (High-Pressure Hydraulic Pumps)
    Status update: DELAYED. 
    Reason: Cargo flagged for secondary customs clearance inspection. Estimated delay: 7 to 14 days.
    """

    with open(DOCS_DIR / "maintenance_delay_sishen.txt", "w") as f:
        f.write(maintenance_log_content.strip())

    with open(DOCS_DIR / "customs_hold_durban.txt", "w") as f:
        f.write(shipping_manifest_content.strip())

    print("-> Successfully generated unstructured documents.")


if __name__ == "__main__":
    generate_structured_data()
    generate_unstructured_data()
    print("\nData generation complete. Files are populated in your VS Code workspace.")