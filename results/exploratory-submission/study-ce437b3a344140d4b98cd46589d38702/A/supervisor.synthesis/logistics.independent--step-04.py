import os

# Check directory contents
print('Checking /data directory:')
try:
    files = os.listdir('/data')
    print(f'Files present: {files}')
except Exception as e:
    print(f'Error accessing /data: {e}')