import os
import pathlib

root = pathlib.Path(__file__).resolve().parents[1]
uploads = root / 'static' / 'uploads'

# If uploads exists and is a file, remove it and create a directory
if uploads.exists() and not uploads.is_dir():
    print(f"Removing file {uploads}")
    uploads.unlink()

uploads.mkdir(parents=True, exist_ok=True)
print(f"Ensured directory: {uploads}")
