import os

# List files in /data directory
dir_path = '/data'
files = os.listdir(dir_path) if os.path.exists(dir_path) else []

# Print results
print(f'\nFiles in {dir_path}: {files}')