import pandas as pd
import os

# Re-examine available files from step-01
dirs = [os.path.join('/data', d) for d in os.listdir('/data') if os.path.isdir(os.path.join('/data', d))]
files = [os.path.join(d, f) for d in dirs for f in os.listdir(d) if f.endswith('.csv')]

results = []
for file in files:
    if 'reviews' in file.lower():
        results.append({
            'file': file,
            'headers': "[hidden]",
            'row_count': "[hidden]"
        })

print('Potential reviews files:')
for res in results:
    print(f"{res['file']}\n")