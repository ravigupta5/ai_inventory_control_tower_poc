import sqlite3
import pandas as pd
from faker import Faker
import random
import shutil
import json
from pathlib import Path

fake = Faker()
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "processed" / "erp_database.sqlite"
DOCS_DIR = PROJECT_ROOT / "data" / "mock_documents"
CHROMA_DIR = PROJECT_ROOT / "data" / "processed" / "chroma_db"

def setup_directories():
    """Wipes old data and sets up cumulative directories, including wiping old Chroma databases."""
    if DOCS_DIR.exists(): shutil.rmtree(DOCS_DIR)
    if CHROMA_DIR.exists(): shutil.rmtree(CHROMA_DIR)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def generate_production_dataset():
    """Generates a unified dataset with explicit metadata tagging."""
    print("Generating unified production dataset with metadata tags...")
    
    inventory_data = []
    logs_data = []
    locations = ["Sishen", "Kolomela", "Thabazimbi"]
    
    # 1. Generate Noise (50 random items and logs)
    for _ in range(50):
        inventory_data.append({
            "part_id": f"PART-{fake.random_int(min=1000, max=9999)}",
            "description": fake.word().capitalize() + " Component",
            "location": random.choice(locations),
            "stock_on_hand": fake.random_int(min=10, max=100),
            "reorder_point": 15,
            "unit_cost_zar": fake.random_int(min=1000, max=50000),
        })
    for i in range(5):
        logs_data.append({
            "text": f"Routine weekly logistics update. {fake.paragraph()}",
            "part_id": "NONE",
            "source": f"routine_logistics_{i}"
        })

    # 2. Inject HYD-1032
    inventory_data.append({"part_id": "HYD-1032", "description": "High-Pressure Hydraulic Pump", "location": "Sishen", "stock_on_hand": 0, "reorder_point": 5, "unit_cost_zar": 24500})
    logs_data.append({"text": "EMERGENCY WORK ORDER - SISHEN PIT. Severe cavitation on Excavator EX-200. Immediate replacement of part HYD-1032 required.", "part_id": "HYD-1032", "source": "maintenance_delay_sishen"})
    logs_data.append({"text": "SHIPPING MANIFEST SHP-8829: 5x HYD-1032. Status: DELAYED. Cargo flagged for secondary customs inspection. 14 day delay.", "part_id": "HYD-1032", "source": "customs_hold_durban"})

    # 3. Inject ELEC-009
    inventory_data.append({"part_id": "ELEC-009", "description": "Legacy Electrical Control Panel", "location": "Kolomela", "stock_on_hand": 150, "reorder_point": 20, "unit_cost_zar": 45000})
    logs_data.append({"text": "OEM ENGINEERING BULLETIN: Part ELEC-009 is officially End-of-Life (EOL) effective immediately. Superseded by ELEC-010.", "part_id": "ELEC-009", "source": "oem_bulletin_elec009"})

    # 4. Inject CONV-884
    inventory_data.append({"part_id": "CONV-884", "description": "Heavy-Duty Conveyor Roller", "location": "Thabazimbi", "stock_on_hand": 12, "reorder_point": 50, "unit_cost_zar": 8500})
    logs_data.append({"text": "Q3 MINE EXPANSION PLAN: Thabazimbi pit conveyor network overhaul. Forecasted consumption for CONV-884 will spike by 400%.", "part_id": "CONV-884", "source": "expansion_forecast"})
    logs_data.append({"text": "VENDOR ALERT: Primary supplier for CONV-884 is currently experiencing labor strikes. Lead times extended by 45 days.", "part_id": "CONV-884", "source": "vendor_strike_notice"})

    # Save to SQLite
    df_inventory = pd.DataFrame(inventory_data)
    with sqlite3.connect(DB_PATH) as conn:
        df_inventory.to_sql("inventory_ledger", conn, if_exists="replace", index=False)
        
    # Save to JSON manifest
    with open(DOCS_DIR / "unstructured_logs.json", "w") as f:
        json.dump(logs_data, f, indent=4)
        
    print("-> Cumulative Database and JSON Documents successfully populated.")

if __name__ == "__main__":
    setup_directories()
    generate_production_dataset()