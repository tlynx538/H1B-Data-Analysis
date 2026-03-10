import pandas as pd
import os
import time
import math
import datetime
import json

# -----------------------------
# Paths
# -----------------------------
data_path = "../data/"
parquet_dir = "../parquet_data"
log_dir = "logs"
log_file = os.path.join(log_dir, "processed_files.json")

os.makedirs(parquet_dir, exist_ok=True)
os.makedirs(log_dir, exist_ok=True)

# -----------------------------
# Load processed files log
# -----------------------------
if os.path.exists(log_file):
    with open(log_file, "r") as f:
        processed_files = set(json.load(f))
else:
    processed_files = set()

# -----------------------------
# Parameters
# -----------------------------
BATCH_SIZE = 5000
files = [f for f in os.listdir(data_path) if f != "file_paths.json"]
total_files = len(files)

print(f"Total Files to Process: {total_files}")
start_time = time.perf_counter()
counter = 1

# -----------------------------
# Process each file
# -----------------------------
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
    # Convert time objects to string
    # -----------------------------
    for col in df.columns:
        df[col] = df[col].apply(lambda x: str(x) if isinstance(x, datetime.time) else x)

    # -----------------------------
    # Replace NaN with None (optional, PyArrow will convert NaN to null)
    # -----------------------------
    df = df.astype(object).where(pd.notnull(df), None)

    # -----------------------------
    # Batch write to Parquet
    # -----------------------------
    total_rows = len(df)
    batches = math.ceil(total_rows / BATCH_SIZE)
    print(f"Rows: {total_rows} | Batches: {batches}")

    parquet_file_prefix = os.path.join(parquet_dir, os.path.splitext(file)[0])
    
    for i, start in enumerate(range(0, total_rows, BATCH_SIZE)):
        batch_df = df.iloc[start:start+BATCH_SIZE]

        # Convert all object/mixed columns to string to avoid PyArrow errors
        for col in batch_df.columns:
            if batch_df[col].dtype == object:
                batch_df[col] = batch_df[col].astype(str)

        batch_file = f"{parquet_file_prefix}_part{i}.parquet"
        batch_df.to_parquet(batch_file, engine="pyarrow", index=False)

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