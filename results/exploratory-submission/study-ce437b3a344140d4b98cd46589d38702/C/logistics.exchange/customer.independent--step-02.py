import os

# Check for CSV files in /data
files = [f for f in os.listdir('/data') if f.endswith('.csv')]
print('\nCSV files found in /data:', files)

# Check if /data directory exists
if not os.path.exists('/data'):
    print('\nError: /data directory does not exist')