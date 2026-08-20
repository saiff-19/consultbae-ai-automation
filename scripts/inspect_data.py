import pandas as pd
import os

RAW_DIR = "data/raw"

def inspect_file(filename):
    filepath = os.path.join(RAW_DIR, filename)
    print(f"--- Inspecting {filename} ---")
    
    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        return
    
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print(f"Missing Values:\n{df.isnull().sum()}")
    print("Duplicate Rows:", df.duplicated().sum())
    print("\n")

if __name__ == "__main__":
    for f in os.listdir(RAW_DIR):
        if f.endswith('.csv'):
            inspect_file(f)
