
import os
import pandas as pd

folder = "data/raw"

print("\n===== ZIPTTO DATASET INSPECTION =====")

for file in os.listdir(folder):
    path = os.path.join(folder, file)

    if file.endswith(".csv"):
        print(f"\n\nFILE: {file}")

        try:
            df = pd.read_csv(path, nrows=5)

            print("Columns:")
            print(list(df.columns))

            print("\nFirst 3 records:")
            print(df.head(3).to_string(index=False))

        except Exception as e:
            print("Error:", e)

    elif file.endswith(".json"):
        print(f"\nJSON FILE: {file}")
        try:
            print(pd.read_json(path).head(3).to_string(index=False))
        except Exception as e:
            print("Please inspect JSON format:", e)

print("\n===== INSPECTION COMPLETED =====")
