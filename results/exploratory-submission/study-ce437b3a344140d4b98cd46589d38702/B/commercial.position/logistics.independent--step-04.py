import pandas as pd
import os

# List all CSV files in /data and subdirectories
dirs = [os.path.join('/data', d) for d in os.listdir('/data') if os.path.isdir(os.path.join('/data', d))]
files = [os.path.join(d, f) for d in dirs for f in os.listdir(d) if f.endswith('.csv')]

results = []
for file in files:
    if 'customer_reviews' in file:
        results.append(file)

print('Potential customer reviews files:')
for file in results:
    print(file)