import os

# Check for CSV files in /data
dir_path = '/data'
files = [f for f in os.listdir(dir_path) if f.endswith('.csv')]

# Print results
if files:
    print(f'\nCSV files found in {dir_path}: {files}')
else:
    print(f'\nNo CSV files found in {dir_path}')