import sys
from pathlib import Path

# Ensure project root is on sys.path so `utils` package can be imported
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from utils.ocr_extractor import extract_aadhaar_data

images = [
    r"static/uploads/WhatsApp Image 2025-10-22 at 22.03.58_609d4fb8.jpg",
    r"static/uploads/WhatsApp Image 2025-10-22 at 12.18.31_129d14ec.jpg",
]

for img in images:
    try:
        res = extract_aadhaar_data(img)
        # Use repr for raw_text length safely and avoid f-string parsing issues
        print("\nImage:", img)
        print("Format:", res.get('format'))
        print("Name:", res.get('name'))
        print("Aadhaar:", res.get('aadhaar_number'))
        print("DOB:", res.get('dob'))
        print("Raw len:", len(res.get('raw_text', '')))
    except Exception as e:
        print(f"Error processing {img}: {e}")
