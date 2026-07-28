import sqlite3
import pandas as pd
from faker import Faker
import random
import shutil
from pathlib import Path

fake = Faker()
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "processed" / "erp_database.sqlite"
DOCS_DIR = PROJECT_ROOT / "data" / "mock_documents"

def setup_directories():
    """Wipes old data and sets up cumulative directories."""
    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def generate_production_dataset():
    """Generates a unified dataset containing noise and specific multi-agent triggers."""
    print("Generating unified production dataset...")
    
    inventory_data = []
    locations = ["Sishen", "Kolomela", "Thabazimbi"]
    
    # 1. Generate Noise (50 random items)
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
        with open(DOCS_DIR / f"routine_logistics_{i}.txt", "w") as f:
            f.write(f"Routine weekly logistics update. {fake.paragraph()}")

    # 2. Inject HYD-1032 (Tactical Emergency)
    inventory_data.append({"part_id": "HYD-1032", "description": "High-Pressure Hydraulic Pump", "location": "Sishen", "stock_on_hand": 0, "reorder_point": 5, "unit_cost_zar": 24500})
    with open(DOCS_DIR / "maintenance_delay_sishen.txt", "w") as f: f.write("EMERGENCY WORK ORDER - SISHEN PIT. Severe cavitation on Excavator EX-200. Immediate replacement of part HYD-1032 required.")
    with open(DOCS_DIR / "customs_hold_durban.txt", "w") as f: f.write("SHIPPING MANIFEST SHP-8829: 5x HYD-1032. Status: DELAYED. Cargo flagged for secondary customs inspection. 14 day delay.")

    # 3. Inject ELEC-009 (Strategic Phase-Out)
    inventory_data.append({"part_id": "ELEC-009", "description": "Legacy Electrical Control Panel", "location": "Kolomela", "stock_on_hand": 150, "reorder_point": 20, "unit_cost_zar": 45000})
    with open(DOCS_DIR / "oem_bulletin_elec009.txt", "w") as f: f.write("OEM ENGINEERING BULLETIN: Part ELEC-009 is officially End-of-Life (EOL) effective immediately. Superseded by ELEC-010.")

    # 4. Inject CONV-884 (The Perfect Storm)
    inventory_data.append({"part_id": "CONV-884", "description": "Heavy-Duty Conveyor Roller", "location": "Thabazimbi", "stock_on_hand": 12, "reorder_point": 50, "unit_cost_zar": 8500})
    with open(DOCS_DIR / "expansion_forecast.txt", "w") as f: f.write("Q3 MINE EXPANSION PLAN: Thabazimbi pit conveyor network overhaul. Forecasted consumption for CONV-884 will spike by 400%.")
    with open(DOCS_DIR / "vendor_strike_notice.txt", "w") as f: f.write("VENDOR ALERT: Primary supplier for CONV-884 is currently experiencing labor strikes. Lead times extended by 45 days.")

    # Save to SQLite
    df_inventory = pd.DataFrame(inventory_data)
    with sqlite3.connect(DB_PATH) as conn:
        df_inventory.to_sql("inventory_ledger", conn, if_exists="replace", index=False)
        
    print("-> Cumulative Database and Vector Documents successfully populated.")

if __name__ == "__main__":
    setup_directories()
    generate_production_dataset()