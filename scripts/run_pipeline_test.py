import os
import sys
import cv2
import numpy as np
from utils.detector import detect_aadhaar_regions
from utils.ocr_extractor import extract_aadhaar_data, extract_field_from_crop
from utils.fraud_check import detect_forgery

# If you have a real Aadhaar image, set SAMPLE_IMAGE to its path via env var SAMPLE_IMAGE
default_sample = os.path.join('static', 'uploads', 'sample_aadhaar.jpg')
SAMPLE_IMAGE = os.environ.get('SAMPLE_IMAGE') or (sys.argv[1] if len(sys.argv) > 1 else default_sample)

if not os.path.exists(SAMPLE_IMAGE):
    # Create a synthetic placeholder image with text that looks like an Aadhaar.
    os.makedirs(os.path.dirname(SAMPLE_IMAGE), exist_ok=True)
    img = 255 * np.ones((400,600,3), dtype=np.uint8)
    # Place synthetic text
    cv2.putText(img, 'Name: TEST USER', (20,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
    cv2.putText(img, '1234 5678 9123', (20,120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
    cv2.imwrite(SAMPLE_IMAGE, img)

print('Running detection on', SAMPLE_IMAGE)

# Detect regions (this will download the model via hf_hub if needed)
try:
    results = detect_aadhaar_regions(SAMPLE_IMAGE)
    print('Detector returned:', results)
except Exception as e:
    print('Detector error:', e)
# Run OCR on full image first
parsed = extract_aadhaar_data(SAMPLE_IMAGE)
print('Parsed OCR result (full image):', parsed)

# Try cropping detector boxes for field-specific OCR to improve accuracy
fields = {'aadhaar_number': parsed.get('aadhaar_number', ''), 'name': parsed.get('name', '')}
try:
    res0 = results[0]
    names_map = res0.names if hasattr(res0, 'names') else None
    boxes = None
    try:
        boxes = res0.boxes.xyxy
    except Exception:
        try:
            boxes = res0.boxes.data[:, :4]
        except Exception:
            boxes = None

    classes = None
    try:
        classes = res0.boxes.cls
    except Exception:
        try:
            classes = res0.boxes.data[:, 5]
        except Exception:
            classes = None

    if boxes is not None and classes is not None:
        import tempfile
        img = cv2.imread(SAMPLE_IMAGE)
        for i, box in enumerate(boxes):
            try:
                x1, y1, x2, y2 = [int(v) for v in box[:4]]
            except Exception:
                # box may be a tensor-like; convert
                vals = list(map(int, box))
                x1, y1, x2, y2 = vals[0], vals[1], vals[2], vals[3]
            cls_idx = int(classes[i]) if hasattr(classes, '__len__') else int(classes)
            label = names_map.get(cls_idx, str(cls_idx)) if names_map else str(cls_idx)
            crop = img[y1:y2, x1:x2]
            if crop.size == 0:
                continue
            tmpf = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
            cv2.imwrite(tmpf.name, crop)
            # Use field-optimized OCR for NAME and DATE_OF_BIRTH when possible
            if any(k in label.upper() for k in ('NAME', 'DATE', 'DOB')):
                crop_parsed = extract_field_from_crop(tmpf.name, label)
            else:
                crop_parsed = extract_aadhaar_data(tmpf.name)
            print(f'OCR for box {label}:', crop_parsed)
            # If this box is AADHAR_NUMBER or NAME, prefer its OCR
            if 'AADHAR_NUMBER' in label or 'AADHAR' in label.upper():
                if crop_parsed.get('aadhaar_number'):
                    fields['aadhaar_number'] = crop_parsed['aadhaar_number']
                else:
                    # also check digits in raw_text
                    digits = ''.join(filter(str.isdigit, crop_parsed.get('raw_text', '')))
                    if len(digits) >= 12:
                        # take first 12-digit window starting with [2-9]
                        import re
                        m = re.search(r'([2-9][0-9]{11})', digits)
                        if m:
                            fields['aadhaar_number'] = m.group(1)
            if 'NAME' in label or 'NAME' in label.upper():
                if crop_parsed.get('name'):
                    fields['name'] = crop_parsed['name']
            if 'DATE' in label or 'DOB' in label.upper():
                if crop_parsed.get('dob'):
                    fields['dob'] = crop_parsed['dob']

except Exception as e:
    print('Error while cropping boxes for field OCR:', e)

print('Final extracted fields before fraud check:', fields)

# Fraud check
issues = detect_forgery(fields)
print('Fraud check issues:', issues)
