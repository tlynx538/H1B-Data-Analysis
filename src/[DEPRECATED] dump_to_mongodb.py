import pandas as pd
from pymongo import MongoClient
import os
import time
import math
import datetime
import json

# Mongo connection
client = MongoClient("mongodb://localhost:27017/")
db = client["h1b"]
collection = db["records"]

data_path = "../data/"
files = os.listdir(data_path)

# remove unwanted files
if "file_paths.json" in files:
    files.remove("file_paths.json")

# -----------------------------
# Logging setup
# -----------------------------
log_dir = "logs"
log_file = os.path.join(log_dir, "processed_files.json")

os.makedirs(log_dir, exist_ok=True)

if os.path.exists(log_file):
    with open(log_file, "r") as f:
        processed_files = set(json.load(f))
else:
    processed_files = set()

# -----------------------------
BATCH_SIZE = 5000
total_files = len(files)
counter = 1

print(f"Total Files to Process: {total_files}")
start_time = time.perf_counter()

for file in files:

    # Skip already processed files
    if file in processed_files:
        print(f"\nSkipping already processed file: {file}")
        counter += 1
        continue

    file_path = os.path.join(data_path, file)
    print(f"\nProcessing File ({counter}/{total_files}): {file_path}")

    df = pd.read_excel(file_path)
    df.reset_index(inplace=True)

    # -----------------------------
    # Fix datetime columns
    # -----------------------------
    datetime_cols = df.select_dtypes(include=["datetime64[ns]"]).columns
    for col in datetime_cols:
        df[col] = df[col].apply(lambda x: x.to_pydatetime() if pd.notnull(x) else None)

    # -----------------------------
    # Convert time objects
    # -----------------------------
    for col in df.columns:
        df[col] = df[col].apply(lambda x: str(x) if isinstance(x, datetime.time) else x)

    # -----------------------------
    # Replace NaN with None
    # -----------------------------
    df = df.astype(object).where(pd.notnull(df), None)

    # -----------------------------
    # Batch insert
    # -----------------------------
    total_rows = len(df)
    batches = math.ceil(total_rows / BATCH_SIZE)
    print(f"Rows: {total_rows} | Batches: {batches}")

    for i in range(0, total_rows, BATCH_SIZE):
        batch = df.iloc[i:i+BATCH_SIZE].to_dict("records")
        collection.insert_many(batch, ordered=False)

    # -----------------------------
    # Update processed log
    # -----------------------------
    processed_files.add(file)

    with open(log_file, "w") as f:
        json.dump(sorted(list(processed_files)), f, indent=2)

    print(f"Finished processing: {file}")

    counter += 1

end_time = time.perf_counter()
print(f"\nCompleted in {round(end_time-start_time,2)} seconds")