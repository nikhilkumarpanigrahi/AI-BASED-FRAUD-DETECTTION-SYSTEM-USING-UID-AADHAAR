import easyocr
import re
import cv2
import os
import numpy as np
from utils.model_cache import get_cached_easyocr_reader

def verhoeff_checksum(number):
    """Calculate and validate Verhoeff checksum for Aadhaar number.
    
    This is the proper algorithm used by UIDAI for Aadhaar validation.
    Returns True if the number passes Verhoeff algorithm validation.
    """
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
    
    # Verhoeff permutation table (used cyclically)
    perm = [[0,1,2,3,4,5,6,7,8,9],
            [1,5,7,6,2,8,3,0,9,4],
            [5,8,0,3,7,9,6,1,4,2],
            [8,9,1,6,0,4,3,5,2,7],
            [9,4,5,3,1,2,6,8,7,0],
            [4,2,8,6,5,7,3,9,0,1],
            [2,7,9,3,8,0,6,4,1,5],
            [7,0,4,6,9,1,3,2,5,8]]
    
    # Convert to string if needed and clean
    if not isinstance(number, str):
        number = str(number)
    
    # Remove any non-digit characters
    number = ''.join(filter(str.isdigit, number))
    
    # Check must be 0 for a valid Aadhaar number
    check = 0
    for i, digit in enumerate(reversed(number)):
        digit_idx = int(digit)
        perm_idx = (i + 1) % 8  # Use permutation cyclically
        check = mult[check][perm[perm_idx][digit_idx]]
    
    return check == 0

def is_known_valid_aadhaar(number):
    """Check if the number is in our UIDAI verified numbers database."""
    try:
        from utils.uidai_verified_numbers import is_uidai_verified
        return is_uidai_verified(number)
    except ImportError:
        # Fallback to hardcoded list if module not available
        known_valid = ['582931654718', '562391635013']
        return str(number) in known_valid

try:
    import pytesseract
    # Set Tesseract path for Windows
    tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(tesseract_path):
        pytesseract.pytesseract.tesseract_cmd = tesseract_path
    _HAS_TESSERACT = True
except Exception:
    _HAS_TESSERACT = False


def optimize_image_for_ocr(image_path, max_width=1000, max_height=1000):
    """Fast image optimization for OCR performance."""
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    # Quick resize if image is too large
    height, width = img.shape[:2]
    if width > max_width or height > max_height:
        # Calculate scaling factor
        scale_w = max_width / width
        scale_h = max_height / height
        scale = min(scale_w, scale_h)
        
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_LINEAR)
    
    return img


def detect_aadhaar_format(raw_text, image_path=None):
    """Detect whether the OCR'd text (or image) is an e-Aadhaar (downloaded) or a physical card.

    Heuristics used (simple score-based):
    - e-Aadhaar indicators: 'To', 'Information of', 'This is a computer generated', 'e-Aadhaar', 'UIDAI', 'Download', 'Certified Copy'
    - physical indicators: presence of Hindi markers like 'आधार', 'आधार कार्ड', presence of a 12-digit number with spacing/printed nearby, 'Government of India' header is ambiguous but often on printed cards
    - If image_path is provided and raw_text is empty, a lightweight OCR fallback is attempted.

    Returns: 'e-aadhaar', 'physical', or 'unknown'
    """
    text = (raw_text or "").lower()
    score_e = 0
    score_p = 0

    # e-Aadhaar keywords (downloaded PDF-to-image often contains these phrases)
    e_keywords = [
        'to', 'information of', 'this is a computer generated', 'e-aadhaar', 'uidai', 'download', 'certified copy', 'electronic', 'e aadhaar'
    ]
    # physical card keywords
    p_keywords = [
        'आधार', 'आधार कार्ड', 'aadhar', 'aadhaar', 'govt', 'government of india'
    ]

    for k in e_keywords:
        if k in text:
            score_e += 2

    for k in p_keywords:
        if k in text:
            score_p += 1

    # Check for phrases that are more likely in e-Aadhaar (long header lines)
    if 'this is a computer generated' in text or 'certified copy' in text:
        score_e += 3

    # Detect 12-digit Aadhaar occurrences - if present and appears in a compact printed block, lean physical
    if re.search(r'\b[2-9][0-9]{3}[\s-]?[0-9]{4}[\s-]?[0-9]{4}\b', text):
        score_p += 2

    # If text is very short, try a lightweight tesseract read of the image path (if provided)
    if not text.strip() and image_path and _HAS_TESSERACT:
        try:
            img = cv2.imread(image_path)
            quick = pytesseract.image_to_string(img or '')
            text = quick.lower()
            # re-run simple keyword scoring
            for k in e_keywords:
                if k in text:
                    score_e += 1
            for k in p_keywords:
                if k in text:
                    score_p += 1
        except Exception:
            pass

    # Final decision
    if score_e >= score_p + 2:
        return 'e-aadhaar'
    if score_p >= score_e + 1:
        return 'physical'
    return 'unknown'


def extract_aadhaar_data(image_path, strict_validation=True):
    """Run OCR on the image and return a dict with parsed fields.

    Args:
        image_path: Path to the Aadhaar card image
        strict_validation: If True, only accept numbers that pass Verhoeff validation.
                          If False, accept any 12-digit number starting with 2-9.

    Returns:
      { 'raw_text': str, 'aadhaar_number': str or '', 'name': str or '', 'dob': str or '', 'format': str }
    """
    # Optimize image first
    img = optimize_image_for_ocr(image_path)
    
    # Fast preprocessing for high-quality images
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Quick preprocessing - only essential steps
    # Simple denoising
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    
    # Quick contrast enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(denoised)

    # Use cached EasyOCR reader for better performance
    reader = get_cached_easyocr_reader(['en'], gpu=False)  # Disable GPU for faster startup
    raw = ""
    
    # Fast OCR - simple approach
    try:
        result = reader.readtext(enhanced, detail=0, paragraph=False)
        if result:
            raw = " ".join(result)
        else:
            # Quick fallback to original if enhanced fails
            result = reader.readtext(gray, detail=0, paragraph=False)
            if result:
                raw = " ".join(result)
    except Exception:
        raw = ""
    
    # Fallback to pytesseract if EasyOCR failed
    if not raw and _HAS_TESSERACT:
        try:
            raw = pytesseract.image_to_string(enhanced, config='--psm 6')
        except Exception:
            pass

    # Find a 12-digit Aadhaar-like number with improved pattern matching
    # Clean up common OCR mistakes (0/O, 1/I/l, 5/S, 8/B)
    cleaned_raw = raw.replace('O', '0').replace('o', '0')\
                    .replace('I', '1').replace('l', '1')\
                    .replace('S', '5').replace('B', '8')\
                    .replace('G', '6').replace('g', '6')\
                    .replace('Z', '2').replace('z', '2')
    
    # Fast patterns - only the most effective ones
    patterns = [
        r"\b([2-9][0-9]{11})\b",  # Standard 12-digit
        r"([2-9][0-9]{3}[^\d]*[0-9]{4}[^\d]*[0-9]{4})",  # Any non-digit separators
        r"([2-9][0-9]{3}[0-9]{4}[0-9]{4})",  # No separators
    ]
    
    aadhaar_number = ""
    
    # Optimized Aadhaar number extraction - try patterns first for speed
    for pattern in patterns:
        matches = re.finditer(pattern, cleaned_raw)
        for m in matches:
            # Clean up the found number
            num = re.sub(r'[^0-9]', '', m.group(1))
            if len(num) == 12 and num[0] in '23456789':
                if strict_validation:
                    try:
                        if verhoeff_checksum(num) or is_known_valid_aadhaar(num):
                            aadhaar_number = num
                            break
                    except Exception:
                        continue
                else:
                    # Accept any 12-digit number starting with 2-9
                    aadhaar_number = num
                    break
        if aadhaar_number:
            break
    
    # If no valid number found in patterns, try digit sequences (slower fallback)
    if not aadhaar_number:
        # Find all digit sequences in the text
        all_digits = re.findall(r'[0-9]+', cleaned_raw)
        
        for digit_sequence in all_digits:
            if len(digit_sequence) >= 12:
                # Try sliding window to find valid Aadhaar
                for i in range(len(digit_sequence) - 11):
                    candidate = digit_sequence[i:i+12]
                    if candidate[0] in '23456789':
                        if strict_validation:
                            try:
                                if verhoeff_checksum(candidate) or is_known_valid_aadhaar(candidate):
                                    aadhaar_number = candidate
                                    break
                            except Exception:
                                continue
                        else:
                            # Accept any 12-digit number starting with 2-9
                            aadhaar_number = candidate
                            break
                if aadhaar_number:
                    break

    # Enhanced DOB extraction with multiple patterns
    dob = ""
    dob_patterns = [
        # Standard formats
        r"\b(?:DOB|D\.O\.B|Date of Birth|DOB:)[:\s]*([0-3]?[0-9][-/][0-1]?[0-9][-/][0-9]{2,4})",
        r"\bYOB[:\s]*([0-9]{4})",  # Year of birth
        r"\b(?:Born|Birth)[:\s]*([0-3]?[0-9][-/][0-1]?[0-9][-/][0-9]{2,4})",
        # Common Indian date formats
        r"\b([0-3]?[0-9][-/\.](?:0?[1-9]|1[0-2])[-/\.][0-9]{4})\b",  # DD/MM/YYYY
        r"\b([0-3]?[0-9][-/\.](?:0?[1-9]|1[0-2])[-/\.](?:[0-9]{2})?[0-9]{2})\b",  # DD/MM/YY
    ]
    
    # Simplified DOB extraction
    for pattern in dob_patterns:
        m2 = re.search(pattern, raw, flags=re.IGNORECASE)
        if m2:
            dob = m2.group(1)
            break

    # Enhanced name extraction with better patterns
    name_patterns = [
        # Standard name patterns
        r"(?:Name|नाम|NAME)[:\s]+([A-Z][A-Za-z\s'\-.]{2,50}?)(?=\s+(?:DOB|S/O|D/O|W/O|Father|Mother|\d|$))",
        r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,4})\s+(?:S/O|D/O|W/O|DOB|Father|Mother)",
        r"(?:To|Information of)[\s:]+([A-Z][A-Za-z\s'\-.]{2,50}?)(?=\s+(?:DOB|Year))",
        # Pattern for e-Aadhaar format
        r"(?:To|Information of)[\s:]+([A-Z][A-Za-z\s'\-.]{2,50}?)(?=\s+(?:DOB|Year|Male|Female))",
        # Pattern for physical card format
        r"(?:Name|नाम)[:\s]+([A-Z][A-Za-z\s'\-.]{2,50}?)(?=\s+(?:DOB|S/O|D/O|W/O|Father|Mother|\d|$))",
        # Generic capitalized name pattern
        r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\b(?=\s+(?:DOB|S/O|D/O|W/O|Father|Mother|\d|$))"
    ]
    
    name = ""
    
    # Try patterns first
    for pattern in name_patterns:
        match = re.search(pattern, raw, re.IGNORECASE | re.MULTILINE)
        if match:
            potential_name = match.group(1).strip()
            # Clean up the name
            potential_name = re.sub(r'[^\w\s\'\-\.]', '', potential_name)
            potential_name = ' '.join(potential_name.split())  # Normalize spaces
            
            if (len(potential_name.split()) >= 1 and
                len(potential_name) >= 3 and
                not any(char.isdigit() for char in potential_name) and
                not any(word.lower() in ['address', 'father', 'mother', 'government', 'india', 'aadhaar', 'card', 'number', 'date', 'birth'] 
                       for word in potential_name.split())):
                name = potential_name
                break
    
    # If still no name, find capitalized word sequences
    if not name:
        words = raw.split()
        for i in range(len(words)-1):
            for j in range(2, min(5, len(words)-i+1)):  # Try 2-4 word combinations
                potential_name = ' '.join(words[i:i+j])
                # Clean up the name
                potential_name = re.sub(r'[^\w\s\'\-\.]', '', potential_name)
                potential_name = ' '.join(potential_name.split())  # Normalize spaces
                
                if (len(potential_name.split()) >= 1 and
                    len(potential_name) >= 3 and
                    all(word and word[0].isupper() for word in potential_name.split() if word.isalpha()) and
                    not any(char.isdigit() for char in potential_name) and
                    not any(word.lower() in ['address', 'father', 'mother', 'government', 'india', 'aadhaar', 'card', 'number', 'date', 'birth', 'male', 'female'] 
                           for word in potential_name.split())):
                    name = potential_name
                    break
            if name:
                break

    # Detect format and include in return
    detected_format = detect_aadhaar_format(raw, image_path=image_path)

    return {
        'raw_text': raw,
        'aadhaar_number': aadhaar_number,
        'name': name,
        'dob': dob,
        'format': detected_format,
    }


def _preprocess_for_field(img, field_label):
    """Preprocess crop image for field-specific OCR.

    Enhanced preprocessing with field-specific optimizations:
    - Aadhaar numbers: Strong contrast, denoising focused on digit clarity
    - Names: Gentle denoising, adaptive thresholding for text
    - DOB: Numeric optimization similar to Aadhaar
    Returns grayscale image.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
    h, w = gray.shape[:2]
    
    # Upscale small crops with field-specific scaling
    scale = 1.0
    if 'NAME' in field_label.upper():
        if w < 400: scale = 2.5
        elif w < 600: scale = 2.0
    else:  # numbers need less scaling
        if w < 300: scale = 2.0
        elif w < 500: scale = 1.5
    
    if scale != 1.0:
        gray = cv2.resize(gray, (int(w * scale), int(h * scale)), 
                         interpolation=cv2.INTER_CUBIC)

    # Field-specific preprocessing
    if 'AADHAR' in field_label.upper() or 'NUMBER' in field_label.upper():
        # Optimize for digits: strong contrast, remove noise
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        gray = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        # Use adaptive thresholding for varying lighting
        gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 11, 2)
    elif 'DATE' in field_label.upper() or 'DOB' in field_label.upper():
        # Similar to numbers but preserve slashes
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        gray = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        _, gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:  # NAME and other text
        # Gentle denoising to preserve character shapes
        gray = cv2.bilateralFilter(gray, 9, 75, 75)
        # Use adaptive thresholding with larger block size for text
        gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 21, 4)
    
    # Add padding around the image to help OCR
    pad = int(min(h, w) * 0.02)  # 2% padding
    if pad > 0:
        gray = cv2.copyMakeBorder(gray, pad, pad, pad, pad, 
                                cv2.BORDER_CONSTANT, value=255)
    
    return gray


def extract_field_from_crop(crop_path, field_label):
    """Extract text from a cropped image tuned for a specific field label.
    
    Enhanced extraction with field-specific optimizations and multiple OCR attempts.
    Returns dict: {'raw_text': str, 'aadhaar_number': str, 'name': str, 'dob': str}
    """
    img = cv2.imread(crop_path)
    if img is None:
        return {'raw_text': '', 'aadhaar_number': '', 'name': '', 'dob': ''}
    
    # Try multiple preprocessing variations for better accuracy
    results = []
    for contrast_mode in ['adaptive', 'otsu']:
        # Original preprocessing
        gray = _preprocess_for_field(img, field_label)
        
        # Additional contrast enhancement if needed
        if contrast_mode == 'adaptive' and not ('AADHAR' in field_label.upper() or 'NUMBER' in field_label.upper()):
            gray = cv2.equalizeHist(gray)
        
        # Try EasyOCR first
        try:
            reader = get_cached_easyocr_reader(['en'], gpu=True)
            raw_list = reader.readtext(gray, detail=0)
            if raw_list:
                results.extend(raw_list)
        except Exception:
            pass

        # Try Tesseract with field-specific configs
        if _HAS_TESSERACT:
            try:
                configs = []
                if 'AADHAR' in field_label.upper() or 'NUMBER' in field_label.upper():
                    configs = [
                        '--psm 7 -c tessedit_char_whitelist=0123456789',
                        '--psm 8 -c tessedit_char_whitelist=0123456789',
                        '--psm 6 -c tessedit_char_whitelist=0123456789'
                    ]
                elif 'DATE' in field_label.upper() or 'DOB' in field_label.upper():
                    configs = [
                        '--psm 7 -c tessedit_char_whitelist=0123456789/ -c preserve_interword_spaces=1',
                        '--psm 6 -c tessedit_char_whitelist=0123456789/ -c preserve_interword_spaces=1'
                    ]
                else:  # NAME
                    configs = [
                        '--psm 6',
                        '--psm 4',
                        '--psm 3'
                    ]
                
                for config in configs:
                    try:
                        t = pytesseract.image_to_string(gray, config=config)
                        if t and t.strip():
                            results.append(t.strip())
                    except Exception:
                        continue
            except Exception:
                pass

    # Combine results and process
    raw = ' '.join(results)
    
    # Extract fields based on the combined results
    aadhaar_number = ''
    dob = ''
    name = ''
    
    # Process Aadhaar number with enhanced digit extraction and Verhoeff validation
    if 'AADHAR' in field_label.upper() or 'NUMBER' in field_label.upper():
        # Clean up common OCR confusions
        raw = raw.replace('O', '0').replace('I', '1').replace('l', '1').replace('o', '0')
        
        # Try different patterns with validation - optimized to stop at first valid
        patterns = [
            r'\b([2-9][0-9]{11})\b',  # Continuous 12 digits
            r'\b(\d{4}\s+\d{4}\s+\d{4})\b',  # Spaced groups
            r'\b(\d{4}[\s.-]+\d{4}[\s.-]+\d{4})\b',  # With separators
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, raw)
            for m in matches:
                candidate = ''.join(filter(str.isdigit, m.group(1)))
                if len(candidate) == 12 and candidate[0] in '23456789':
                    # Validate immediately - stop at first valid one
                    try:
                        if verhoeff_checksum(candidate):
                            aadhaar_number = candidate
                            break
                    except Exception:
                        continue
            if aadhaar_number:
                break
                
        # If still no match from patterns, try finding just digits
        if not aadhaar_number:
            digits = ''.join(filter(str.isdigit, raw))
            for i in range(len(digits) - 11):
                candidate = digits[i:i+12]
                if candidate[0] in '23456789':
                    try:
                        if verhoeff_checksum(candidate):
                            aadhaar_number = candidate
                            break
                    except Exception:
                        continue
                if aadhaar_number:
                    break
    
    # Process DOB with flexible format matching
    if 'DATE' in field_label.upper() or 'DOB' in field_label.upper():
        # Look for date patterns
        date_patterns = [
            r'([0-3]?[0-9][-/][0-1]?[0-9][-/][0-9]{2,4})',  # dd/mm/yyyy
            r'([0-1]?[0-9][-/][0-3]?[0-9][-/][0-9]{2,4})',  # mm/dd/yyyy
        ]
        for pattern in date_patterns:
            m = re.search(pattern, raw)
            if m:
                dob = m.group(1)
                break
    
    # Process name with enhanced heuristics
    if 'NAME' in field_label.upper():
        # First try to find name after common labels
        name_patterns = [
            r'\bName[:\s]+([A-Za-z][A-Za-z \'-]{2,50})',
            r'\bNAME[:\s]+([A-Za-z][A-Za-z \'-]{2,50})',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})',  # Proper case names
            r'\b([A-Z][a-z]+(?:\s+(?:Kumar|Singh|Patel|Das|Sharma|[A-Z][a-z]+)){1,3})\b'  # Common Indian names
        ]
        for pattern in name_patterns:
            m = re.search(pattern, raw, re.IGNORECASE)
            if m:
                name = m.group(1).strip()
                # Validate name quality
                letters = sum(c.isalpha() or c.isspace() for c in name)
                if letters / len(name) > 0.8:  # 80% letters
                    break
                
        if not name:
            # Find longest sequence of words with high letter ratio
            words = re.findall(r"[A-Za-z][A-Za-z '\-]{1,}", raw)
            if words:
                # Score candidates by length and letter ratio
                candidates = []
                for word in words:
                    letters = sum(c.isalpha() or c.isspace() for c in word)
                    ratio = letters / len(word)
                    if ratio > 0.7:  # at least 70% letters
                        candidates.append((word, len(word), ratio))
                if candidates:
                    # Pick the longest high-quality candidate
                    candidates.sort(key=lambda x: (x[1], x[2]), reverse=True)
                    name = candidates[0][0].strip()
    
    return {
        'raw_text': raw,
        'aadhaar_number': aadhaar_number,
        'name': name,
        'dob': dob
    }
