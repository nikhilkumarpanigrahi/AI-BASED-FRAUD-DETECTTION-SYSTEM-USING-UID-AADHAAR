from utils.ocr_extractor import extract_aadhaar_data

paths = [
    r"static\uploads\WhatsApp Image 2025-10-22 at 22.03.58_609d4fb8.jpg",
    r"static\uploads\WhatsApp Image 2025-10-22 at 12.18.31_129d14ec.jpg",
]

for p in paths:
    print('\n== Processing:', p)
    try:
        res = extract_aadhaar_data(p)
        print('Format:', res.get('format'))
        print('Name:', res.get('name'))
        print('Aadhaar:', res.get('aadhaar_number'))
        print('DOB:', res.get('dob'))
    except Exception as e:
        print('Error:', e)
