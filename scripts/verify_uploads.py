import os
import sys
import cv2
import tempfile

# Ensure local imports work
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.detector import detect_aadhaar_regions
from utils.ocr_extractor import extract_aadhaar_data, extract_field_from_crop
from utils.fraud_check import detect_forgery

UPLOADS_DIR = os.path.join(ROOT, 'static', 'uploads')

# Optional: if you have a folder of live face images to compare against (one per file name),
# place them in 'static/live_faces' with same basename. This script currently only runs
# OCR + fraud checks.

IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff'}


def process_image(path):
    report = {
        'file': path,
        'parsed': None,
        'fields': None,
        'issues': None,
        'detector': None,
    }

    try:
        # Run detector
        try:
            results = detect_aadhaar_regions(path)
            report['detector'] = results
        except Exception as e:
            report['issues'] = [f'Detector error: {e}']
            return report

        # Run full-image OCR
        parsed = extract_aadhaar_data(path)
        report['parsed'] = parsed

        # Try field-specific OCR on detector crops (if available)
        fields = {'aadhaar_number': parsed.get('aadhaar_number', ''), 'name': parsed.get('name', ''), 'dob': parsed.get('dob', '')}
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
                img = cv2.imread(path)
                for i, box in enumerate(boxes):
                    try:
                        x1, y1, x2, y2 = [int(v) for v in box[:4]]
                    except Exception:
                        vals = list(map(int, box))
                        x1, y1, x2, y2 = vals[0], vals[1], vals[2], vals[3]
                    cls_idx = int(classes[i]) if hasattr(classes, '__len__') else int(classes)
                    label = names_map.get(cls_idx, str(cls_idx)) if names_map else str(cls_idx)
                    crop = img[y1:y2, x1:x2]
                    if crop.size == 0:
                        continue
                    tmpf = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
                    cv2.imwrite(tmpf.name, crop)
                    if any(k in label.upper() for k in ('NAME', 'DATE', 'DOB')):
                        crop_parsed = extract_field_from_crop(tmpf.name, label)
                    else:
                        crop_parsed = extract_aadhaar_data(tmpf.name)
                    # Prefer field crops for aadhaar and name
                    if 'AADHAR' in label.upper() or 'AADHAR_NUMBER' in label.upper():
                        if crop_parsed.get('aadhaar_number'):
                            fields['aadhaar_number'] = crop_parsed['aadhaar_number']
                        else:
                            digits = ''.join(filter(str.isdigit, crop_parsed.get('raw_text', '')))
                            import re
                            m = re.search(r'([2-9][0-9]{11})', digits)
                            if m:
                                fields['aadhaar_number'] = m.group(1)
                    if 'NAME' in label.upper():
                        if crop_parsed.get('name'):
                            fields['name'] = crop_parsed['name']
                    if 'DATE' in label.upper() or 'DOB' in label.upper():
                        if crop_parsed.get('dob'):
                            fields['dob'] = crop_parsed['dob']

        except Exception:
            pass

        report['fields'] = fields

        issues = detect_forgery(fields)
        report['issues'] = issues

    except Exception as e:
        report['issues'] = [f'Unexpected error: {e}']

    return report


if __name__ == '__main__':
    files = [os.path.join(UPLOADS_DIR, f) for f in os.listdir(UPLOADS_DIR) if os.path.splitext(f)[1].lower() in IMAGE_EXTS]
    if not files:
        print('No images found in', UPLOADS_DIR)
        sys.exit(1)

    final = []
    for f in files:
        print('\nProcessing', os.path.basename(f))
        r = process_image(f)
        parsed = r.get('parsed') or {}
        fields = r.get('fields') or {}
        issues = r.get('issues') or []

        print('  Aadhaar OCR:', parsed.get('aadhaar_number') or fields.get('aadhaar_number'))
        print('  Name OCR:', parsed.get('name') or fields.get('name'))
        print('  DOB OCR:', parsed.get('dob') or fields.get('dob'))
        if issues:
            print('  Verdict: SUSPICIOUS')
            print('  Issues:')
            for it in issues:
                print('   -', it)
        else:
            print('  Verdict: VALID (no issues detected)')
        final.append((os.path.basename(f), issues))

    # Summary
    print('\nSummary:')
    for name, issues in final:
        status = 'VALID' if not issues else 'SUSPICIOUS'
        print(f' - {name}: {status}')
