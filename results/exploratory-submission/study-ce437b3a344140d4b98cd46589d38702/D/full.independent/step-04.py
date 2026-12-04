import pandas as pd
import os

# List all CSV files from step-01 and inspect headers
dirs = [os.path.join('/data', d) for d in os.listdir('/data') if os.path.isdir(os.path.join('/data', d))]
files = [os.path.join(d, f) for d in dirs for f in os.listdir(d) if f.endswith('.csv')]

results = []
for file in files:
    try:
        df = pd.read_csv(file)
        results.append({
            'file': file,
            'headers': list(df.columns),
            'row_count': len(df),
            'sample_data': df.head().to_dict()
        })
    except Exception as e:
        results.append({
            'file': file,
            'error': str(e)
        })

print('All CSV files:')
for res in results:
    if 'error' not in res:
        print(f"{res['file']}\nHeaders: {res['headers']}\nRows: {res['row_count']}\nSample data: {res['sample_data']}\n")
    else:
        print(f"{res['file']}\nError: {res['error']}\n")