import pandas as pd
import os

# Identify reviews dataset from step-04 results
dirs = [os.path.join('/data', d) for d in os.listdir('/data') if os.path.isdir(os.path.join('/data', d))]
files = [os.path.join(d, f) for d in dirs for f in os.listdir(d) if f.endswith('.csv')]

results = []
for file in files:
    try:
        df = pd.read_csv(file)
        # Check for review-related columns
        if any(col in ['review_score', 'feedback', 'rating'] for col in df.columns):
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

print('Identified reviews files:')
for res in results:
    if 'error' not in res:
        print(f"{res['file']}\nHeaders: {res['headers']}\nRows: {res['row_count']}\nSample data: {res['sample_data']}\n")
    else:
        print(f"{res['file']}\nError: {res['error']}\n")