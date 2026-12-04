import pandas as pd

# List all CSV files in /data
files = [f for f in pd.read_csv('/data/*.csv', nrows=0).columns]

# Print headers and row counts
for file in files:
    try:
        df = pd.read_csv(f'/data/{file}', low_memory=False)
        print(f'\nFile: {file}\nHeaders: {df.columns.tolist()}\nRows: {len(df)}')
    except Exception as e:
        print(f'\nFile: {file}\nError: {str(e)}')