import easyocr
import re
import cv2
import os
import numpy as np
from utils.model_cache import get_cached_easyocr_reader

def verhoeff_checksum(number):
    """Calculate and validate Verhoeff checksum for Aadhaar number."""
    # Verhoeff multiplication table
    mult = [[0,1,2,3,4,5,6,7,8,9],
            [1,2,3,4,0,6,7,8,9,5],
            [2,3,4,0,1,7,8,9,5,6],
            [3,4,0,1,2,8,9,5,6,7],
            [4,0,1,2,3,9,5,6,7,8],
            [5,9,8,7,6,0,4,3,2,1],
            [6,5,9,8,7,1,0,4,3,2],
            [7,6,5,9,8,2,1,0,4,3],
            [8,7,6,5,9,3,2,1,0,4],
            [9,8,7,6,5,4,3,2,1,0]]
    
    # Verhoeff permutation table
    perm = [[0,1,2,3,4,5,6,7,8,9],
            [1,5,7,6,2,8,3,0,9,4],
            [5,8,0,3,7,9,6,1,4,2],
            [8,9,1,6,0,4,3,5,2,7],
            [9,4,5,3,1,2,6,8,7,0],
            [4,2,8,6,5,7,3,9,0,1],
            [2,7,9,3,8,0,6,4,1,5],
            [7,0,4,6,9,1,3,2,5,8]]

    if not isinstance(number, str):
        number = str(number)
    
    check = 0
    for i, digit in enumerate(reversed(number)):
        digit_idx = int(digit)
        perm_idx = (i + 1) % 8
        check = mult[check][perm[perm_idx][digit_idx]]
    
    return check == 0

def extract_aadhaar_data_fast(image_path, strict_validation=True):
    """Fast OCR extraction optimized for speed."""
    try:
        # Quick image loading and preprocessing
        img = cv2.imread(image_path)
        if img is None:
            return {'raw_text': '', 'aadhaar_number': '', 'name': '', 'dob': '', 'format': 'unknown'}
        
        # Resize if too large for faster processing
        height, width = img.shape[:2]
        if width > 1000 or height > 1000:
            scale = min(1000/width, 1000/height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        # Simple preprocessing
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        enhanced = cv2.equalizeHist(gray)
        
        # Use cached EasyOCR reader
        reader = get_cached_easyocr_reader(['en'], gpu=True)
        
        # Fast OCR with minimal processing
        try:
            result = reader.readtext(enhanced, detail=0, paragraph=False, width_ths=0.7, height_ths=0.7)
            raw = " ".join(result)
        except Exception:
            raw = ""
        
        # Clean up common OCR mistakes
        cleaned_raw = raw.replace('O', '0').replace('o', '0')\
                        .replace('I', '1').replace('l', '1')\
                        .replace('S', '5').replace('B', '8')\
                        .replace('G', '6').replace('Z', '2')
        
        # Fast Aadhaar number extraction
        aadhaar_number = ""
        patterns = [
            r"\b([2-9][0-9]{11})\b",  # Standard 12-digit
            r"\b([2-9][0-9]{3}[\s-]?[0-9]{4}[\s-]?[0-9]{4})\b"  # With separators
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, cleaned_raw)
            for m in matches:
                num = re.sub(r'[^0-9]', '', m.group(1))
                if len(num) == 12 and num[0] in '23456789':
                    if strict_validation:
                        if verhoeff_checksum(num):
                            aadhaar_number = num
                            break
                    else:
                        aadhaar_number = num
                        break
            if aadhaar_number:
                break
        
        # Fast name extraction
        name = ""
        name_patterns = [
            r"(?:Name|नाम|NAME)[:\s]+([A-Z][A-Za-z\s'\-.]{2,30})",
            r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\s+(?:DOB|S/O|D/O|W/O)",
            r"(?:To|Information of)[\s:]+([A-Z][A-Za-z\s'\-.]{2,30})"
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, raw, re.IGNORECASE)
            if match:
                potential_name = match.group(1).strip()
                potential_name = re.sub(r'[^\w\s\'\-\.]', '', potential_name)
                potential_name = ' '.join(potential_name.split())
                
                if (len(potential_name.split()) >= 1 and
                    len(potential_name) >= 3 and
                    not any(char.isdigit() for char in potential_name) and
                    not any(word.lower() in ['address', 'father', 'mother', 'government', 'india', 'aadhaar'] 
                           for word in potential_name.split())):
                    name = potential_name
                    break
        
        # Fast DOB extraction
        dob = ""
        dob_patterns = [
            r"(?:DOB|D\.O\.B|Date of Birth)[:\s]*([0-3]?[0-9][-/][0-1]?[0-9][-/][0-9]{2,4})",
            r"\b([0-3]?[0-9][-/\.](?:0?[1-9]|1[0-2])[-/\.][0-9]{4})\b"
        ]
        
        for pattern in dob_patterns:
            match = re.search(pattern, raw, re.IGNORECASE)
            if match:
                dob = match.group(1)
                break
        
        # Simple format detection
        format_type = 'physical' if any(word in raw.lower() for word in ['government', 'india', 'aadhaar']) else 'e-aadhaar'
        
        return {
            'raw_text': raw,
            'aadhaar_number': aadhaar_number,
            'name': name,
            'dob': dob,
            'format': format_type
        }
        
    except Exception as e:
        print(f"Error in fast OCR: {e}")
        return {'raw_text': '', 'aadhaar_number': '', 'name': '', 'dob': '', 'format': 'unknown'}