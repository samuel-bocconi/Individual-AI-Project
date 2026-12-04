import pandas as pd
import os

# Re-examine step-01's output to identify correct table names
# Assume tables are in /data directory
files = [os.path.join('/data', f) for f in os.listdir('/data') if f.endswith('.csv')]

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

print('Available tables:')
for res in results:
    if 'error' not in res:
        print(f"{res['file']}\nHeaders: {res['headers']}\nRows: {res['row_count']}\nSample data: {res['sample_data']}\n")
    else:
        print(f"{res['file']}\nError: {res['error']}\n")