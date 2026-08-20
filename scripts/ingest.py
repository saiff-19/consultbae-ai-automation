import os
import sys
import pandas as pd
from app.database import Base, engine, SessionLocal
from app.services.ingestion import process_dataframe

def init_db():
    Base.metadata.create_all(bind=engine)

def main():
    init_db()
    db = SessionLocal()
    
    raw_dir = "data/raw"
    files = {
        "source1_naukri_applicants.csv": {
            "name": "Full Name",
            "email": "Email",
            "phone": "Phone"
        },
        "source2_gig_workers.csv": {
            "name": "worker_name",
            "email": "email_id",
            "phone": "phone" # does not exist, safe fallback
        },
        "source3_cbnexus_contacts.csv": {
            "name": "Name",
            "email": "Email", # does not exist
            "phone": "Phone Number"
        }
    }
    
    for filename, field_map in files.items():
        filepath = os.path.join(raw_dir, filename)
        if not os.path.exists(filepath):
            print(f"Skipping {filename}, not found.")
            continue
            
        print(f"Ingesting {filename}...")
        try:
            df = pd.read_csv(filepath)
            processed, new, matched = process_dataframe(df, filename, db, field_map)
            print(f"Source {filename}:")
            print(f"  Records processed: {processed}")
            print(f"  New people: {new}")
            print(f"  Matched people: {matched}\n")
        except Exception as e:
            print(f"Failed to process {filename}: {e}")
            
    db.close()

if __name__ == "__main__":
    main()
