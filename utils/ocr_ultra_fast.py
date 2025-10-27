import easyocr
import re
import cv2
import numpy as np
from functools import lru_cache

# Global OCR reader cache
_ocr_reader = None

def get_ultra_fast_ocr_reader():
    """Get cached OCR reader - loads only once."""
    global _ocr_reader
    if _ocr_reader is None:
        try:
            _ocr_reader = easyocr.Reader(['en'], gpu=True)
        except:
            _ocr_reader = easyocr.Reader(['en'], gpu=False)
    return _ocr_reader

@lru_cache(maxsize=256)
def verhoeff_checksum_cached(number):
    """Cached Verhoeff checksum validation for better performance."""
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

def ultra_fast_preprocess(image_path):
    """Ultra-fast image preprocessing - minimal steps only."""
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    # Resize if too large (much faster)
    h, w = img.shape[:2]
    if w > 600 or h > 600:  # Smaller max size for speed
        scale = min(600/w, 600/h)
        new_w, new_h = int(w * scale), int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Single contrast enhancement
    enhanced = cv2.convertScaleAbs(gray, alpha=1.4, beta=30)
    
    return enhanced

def extract_aadhaar_ultra_fast(image_path):
    """Ultra-fast Aadhaar extraction - optimized for maximum speed."""
    try:
        # Ultra-fast preprocessing
        processed_img = ultra_fast_preprocess(image_path)
        
        # Get cached OCR reader
        reader = get_ultra_fast_ocr_reader()
        
        # Single OCR pass with optimized settings for speed
        results = reader.readtext(processed_img, 
                                allowlist='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz /-',
                                width_ths=0.9,  # Higher threshold for speed
                                height_ths=0.9,  # Higher threshold for speed
                                paragraph=False,
                                detail=0,
                                batch_size=1)  # Process one at a time for speed
        
        # Combine text
        raw_text = ' '.join(results)
        
        # Fast Aadhaar number extraction with immediate validation
        aadhaar_number = ''
        # Clean common OCR mistakes
        cleaned_text = raw_text.replace('O', '0').replace('I', '1').replace('l', '1').replace('o', '0').replace('S', '5').replace('B', '8')
        
        # More flexible patterns to catch OCR errors
        patterns = [
            r'\b([2-9][0-9]{3}[\s-]?[0-9]{4}[\s-]?[0-9]{4})\b',  # Most common
            r'\b([2-9][0-9]{11})\b',  # No separators
            r'([2-9][0-9]{3}\s[0-9]{4}\s[0-9]{4})',  # Space separated
            r'(\d{4}\s\d{4}\s\d{4})',  # Any 4-4-4 pattern
            r'(\d{12})',  # Any 12 digits
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, cleaned_text)
            for match in matches:
                num = re.sub(r'[^0-9]', '', match.group(1))
                if len(num) == 12:
                    # Try to fix common OCR errors in first digit
                    if num[0] == '1':
                        # Try replacing with 2-9 and test
                        for replacement in '23456789':
                            test_num = replacement + num[1:]
                            if verhoeff_checksum_cached(test_num):
                                aadhaar_number = test_num
                                break
                        if aadhaar_number:
                            break
                    elif num[0] in '23456789':
                        if verhoeff_checksum_cached(num):
                            aadhaar_number = num
                            break
            if aadhaar_number:
                break
        
        # Fast name extraction - try most common patterns first
        name = ''
        name_patterns = [
            r'Name[:\s]+([A-Za-z\s]{3,50})',  # Most common
            r'([A-Z][a-z]+\s[A-Z][a-z]+)',  # Proper case
            r'([A-Z][A-Z\s]{3,30})',  # All caps
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, raw_text, re.IGNORECASE)
            if match:
                candidate = match.group(1).strip()
                if len(candidate) >= 3 and not any(char.isdigit() for char in candidate):
                    name = candidate
                    break
        
        # Fast DOB extraction - try most common patterns first
        dob = ''
        dob_patterns = [
            r'DOB[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})',  # Most common
            r'(\d{2}[/-]\d{2}[/-]\d{4})',  # Any date
            r'(\d{2}\s\w+\s\d{4})',  # Text month
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # Flexible date
            r'(\d{4}[/-]\d{2}[/-]\d{2})',  # Year first
        ]
        
        for pattern in dob_patterns:
            match = re.search(pattern, raw_text, re.IGNORECASE)
            if match:
                candidate = match.group(1).strip()
                # Basic validation - should look like a date
                if len(candidate) >= 8 and any(c in candidate for c in '/-'):
                    dob = candidate
                    break
        
        # Fast format detection
        format_type = 'unknown'
        text_lower = raw_text.lower()
        if 'e-aadhaar' in text_lower or 'electronic' in text_lower or 'computer generated' in text_lower:
            format_type = 'e-aadhaar'
        elif 'आधार' in raw_text or 'aadhaar' in text_lower or 'government of india' in text_lower:
            format_type = 'physical'
        
        return {
            'raw_text': raw_text,
            'aadhaar_number': aadhaar_number,
            'name': name,
            'dob': dob,
            'format': format_type
        }
        
    except Exception as e:
        return {
            'raw_text': '',
            'aadhaar_number': '',
            'name': '',
            'dob': '',
            'format': 'unknown',
            'error': str(e)
        }

def validate_aadhaar_ultra_fast(aadhaar_number):
    """Ultra-fast Aadhaar validation - only essential checks."""
    if not aadhaar_number:
        return False, "Missing Aadhaar number"
    
    # Clean number
    cleaned = re.sub(r'[^0-9]', '', str(aadhaar_number))
    
    # Basic checks
    if len(cleaned) != 12:
        return False, f"Invalid length: {len(cleaned)} digits"
    
    if cleaned[0] not in '23456789':
        return False, f"Invalid first digit: {cleaned[0]}"
    
    # Verhoeff checksum (cached)
    if not verhoeff_checksum_cached(cleaned):
        return False, "Invalid checksum"
    
    return True, "Valid Aadhaar number"

def detect_forgery_ultra_fast(fields):
    """Ultra-fast fraud detection - only critical checks."""
    issues = []
    
    # Aadhaar validation
    aadhaar = fields.get("aadhaar_number", "")
    if aadhaar:
        is_valid, reason = validate_aadhaar_ultra_fast(aadhaar)
        if not is_valid:
            issues.append(f"Aadhaar validation failed: {reason}")
    else:
        issues.append("Missing Aadhaar number")
    
    # Name validation - basic check
    name = fields.get("name", "").strip()
    if not name:
        issues.append("Missing name")
    elif len(name) < 3:
        issues.append("Name too short")
    
    return issues
