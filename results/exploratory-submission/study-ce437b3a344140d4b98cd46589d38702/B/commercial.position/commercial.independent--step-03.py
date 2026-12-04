import pandas as pd
import os

# List all CSV files in /data
dirs = [os.path.join('/data', d) for d in os.listdir('/data') if os.path.isdir(os.path.join('/data', d))]
files = [os.path.join(d, f) for d in dirs for f in os.listdir(d) if f.endswith('.csv')]

print('Scanning files:')
for file in files:
    print(f"{file} (exists: {os.path.exists(file)})")

try:
    df = pd.read_csv(files[0] if files else '')
    print(f"First file headers: {list(df.columns)}\nRows: {len(df)}")
except Exception as e:
    print(f"Error reading first file: {str(e)}")