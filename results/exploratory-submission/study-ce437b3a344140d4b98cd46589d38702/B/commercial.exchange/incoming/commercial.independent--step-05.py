import os
import pandas as pd

# Check if /data directory exists
if os.path.exists('/data'):
    print(f"/data directory exists: {os.listdir('/data')}\n")
else:
    print("/data directory does not exist.")

# Test reading a known file
try:
    df = pd.read_csv('/data/olist_order_reviews_dataset.csv')
    print(f"Sample file headers: {list(df.columns)}\nRows: {len(df)}")
except Exception as e:
    print(f"Error reading sample file: {str(e)}")