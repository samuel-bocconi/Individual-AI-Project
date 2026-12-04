import pandas as pd

# List all CSV files in /data
files = [f for f in pd.read_csv('/data/*.csv', nrows=0).columns]

# Print headers and row counts
for f in files:
    try:
        df = pd.read_csv(f'/data/{f}', nrows=0)
        print(f'\nFile: {f}\nHeaders: {df.columns.tolist()}\nRows: {df.shape[0]}')
    except Exception as e:
        print(f'\nFile: {f}\nError: {str(e)}')

# Check for review-related fields
review_fields = [col for col in files if 'review' in col.lower() or 'score' in col.lower()]
print('\nPotential review-related fields:', review_fields)