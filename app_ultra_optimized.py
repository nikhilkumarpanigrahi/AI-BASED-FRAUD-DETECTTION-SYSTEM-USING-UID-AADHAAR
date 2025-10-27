from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import cv2
import re
import numpy as np
from datetime import datetime
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import uuid
import easyocr
from functools import lru_cache

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads/'
RESULTS_FOLDER = 'static/results/'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# Thread pool for background processing
executor = ThreadPoolExecutor(max_workers=4)

# Store task processing status
task_status = dict()

# Global model cache
_ocr_reader = None
_model_lock = threading.Lock()

def get_ocr_reader():
    """Get cached OCR reader - loads only once."""
    global _ocr_reader
    if _ocr_reader is None:
        with _model_lock:
            if _ocr_reader is None:
                print("Loading OCR reader...")
                try:
                    _ocr_reader = easyocr.Reader(['en'], gpu=True)
                    print("OCR reader loaded with GPU!")
                except:
                    _ocr_reader = easyocr.Reader(['en'], gpu=False)
                    print("OCR reader loaded with CPU!")
    return _ocr_reader

@lru_cache(maxsize=128)
def verhoeff_checksum(number):
    """Cached Verhoeff checksum validation."""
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
    if w > 800 or h > 800:
        scale = min(800/w, 800/h)
        new_w, new_h = int(w * scale), int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Single contrast enhancement
    enhanced = cv2.convertScaleAbs(gray, alpha=1.3, beta=20)
    
    return enhanced

def extract_aadhaar_ultra_fast(image_path):
    """Ultra-fast Aadhaar extraction - optimized for speed."""
    try:
        # Ultra-fast preprocessing
        processed_img = ultra_fast_preprocess(image_path)
        
        # Get cached OCR reader
        reader = get_ocr_reader()
        
        # Single OCR pass with optimized settings
        results = reader.readtext(processed_img, 
                                allowlist='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz /-',
                                width_ths=0.8,
                                height_ths=0.8,
                                paragraph=False,
                                detail=0)
        
        # Combine text
        raw_text = ' '.join(results)
        
        # Fast Aadhaar number extraction with immediate validation
        aadhaar_number = ''
        # Clean common OCR mistakes
        cleaned_text = raw_text.replace('O', '0').replace('I', '1').replace('l', '1').replace('o', '0')
        
        # Single optimized pattern
        pattern = r'\b([2-9][0-9]{3}[\s-]?[0-9]{4}[\s-]?[0-9]{4})\b'
        matches = re.finditer(pattern, cleaned_text)
        
        for match in matches:
            num = re.sub(r'[^0-9]', '', match.group(1))
            if len(num) == 12 and num[0] in '23456789':
                if verhoeff_checksum(num):
                    aadhaar_number = num
                    break
        
        # Fast name extraction - single pattern
        name = ''
        name_match = re.search(r'Name[:\s]+([A-Za-z\s]{3,50})', raw_text, re.IGNORECASE)
        if not name_match:
            name_match = re.search(r'([A-Z][a-z]+\s[A-Z][a-z]+)', raw_text)
        if name_match:
            name = name_match.group(1).strip()
        
        # Fast DOB extraction - single pattern
        dob = ''
        dob_match = re.search(r'DOB[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})', raw_text, re.IGNORECASE)
        if not dob_match:
            dob_match = re.search(r'(\d{2}[/-]\d{2}[/-]\d{4})', raw_text)
        if dob_match:
            dob = dob_match.group(1).strip()
        
        # Fast format detection
        format_type = 'unknown'
        if 'e-aadhaar' in raw_text.lower() or 'electronic' in raw_text.lower():
            format_type = 'e-aadhaar'
        elif 'आधार' in raw_text or 'aadhaar' in raw_text.lower():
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

def validate_aadhaar_fast(aadhaar_number):
    """Fast Aadhaar validation - only essential checks."""
    if not aadhaar_number:
        return False, "Missing Aadhaar number"
    
    # Clean number
    cleaned = re.sub(r'[^0-9]', '', str(aadhaar_number))
    
    # Basic checks
    if len(cleaned) != 12:
        return False, f"Invalid length: {len(cleaned)} digits"
    
    if cleaned[0] not in '23456789':
        return False, f"Invalid first digit: {cleaned[0]}"
    
    # Verhoeff checksum
    if not verhoeff_checksum(cleaned):
        return False, "Invalid checksum"
    
    return True, "Valid Aadhaar number"

def detect_forgery_fast(fields):
    """Fast fraud detection - only critical checks."""
    issues = []
    
    # Aadhaar validation
    aadhaar = fields.get("aadhaar_number", "")
    if aadhaar:
        is_valid, reason = validate_aadhaar_fast(aadhaar)
        if not is_valid:
            issues.append(f"Aadhaar validation failed: {reason}")
    
    # Name validation - basic check
    name = fields.get("name", "").strip()
    if name and len(name) < 3:
        issues.append("Name too short")
    
    # Missing required fields
    if not aadhaar:
        issues.append("Missing Aadhaar number")
    if not name:
        issues.append("Missing name")
    
    return issues

def process_aadhaar_ultra_fast(file_path, task_id):
    """Ultra-fast Aadhaar processing."""
    try:
        task_status[task_id] = {'status': 'processing', 'progress': 20}
        
        # Extract data
        parsed = extract_aadhaar_ultra_fast(file_path)
        
        task_status[task_id] = {'status': 'processing', 'progress': 60}
        
        # Fast fraud detection
        issues = detect_forgery_fast(parsed)
        
        task_status[task_id] = {'status': 'processing', 'progress': 80}
        
        # Prepare result
        result = {
            'text': parsed,
            'issues': issues,
            'timestamp': datetime.now().isoformat()
        }
        
        task_status[task_id] = {
            'status': 'completed',
            'result': result,
            'progress': 100
        }
        
    except Exception as e:
        import traceback
        error_msg = f"Processing failed: {str(e)}"
        print(f"Error: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        task_status[task_id] = {
            'status': 'error',
            'error': error_msg
        }

@app.route('/')
def index():
    """Main upload page."""
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    """Handle file upload and start processing."""
    if 'file' not in request.files:
        return redirect(url_for('index'))
    
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))
    
    if file:
        # Save uploaded file
        filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        
        # Start background processing
        task_id = str(uuid.uuid4())
        task_status[task_id] = {'status': 'processing', 'progress': 0}
        executor.submit(process_aadhaar_ultra_fast, file_path, task_id)
        
        # Redirect to processing page
        return redirect(url_for('processing', task_id=task_id))

@app.route('/processing/<task_id>')
def processing(task_id):
    """Show processing status."""
    return render_template('processing_simple.html', task_id=task_id)

@app.route('/api/status/<task_id>')
def get_status(task_id):
    """Get processing status via API."""
    if task_id not in task_status:
        return jsonify({'error': 'Task not found'}), 404
    
    status = task_status[task_id]
    
    if status['status'] == 'completed':
        # Clean up the task after completion
        result = status['result']
        del task_status[task_id]
        return jsonify({
            'status': 'completed',
            'redirect': url_for('show_result', 
                               aadhaar_number=result['text']['aadhaar_number'],
                               name=result['text']['name'],
                               dob=result['text']['dob'],
                               format_type=result['text']['format'],
                               issues=','.join(result['issues']) if result['issues'] else '')
        })
    elif status['status'] == 'error':
        del task_status[task_id]
        return jsonify({'status': 'error', 'error': status['error']})
    else:
        return jsonify(status)

@app.route('/result')
def show_result():
    """Show verification results."""
    aadhaar_number = request.args.get('aadhaar_number', '')
    name = request.args.get('name', '')
    dob = request.args.get('dob', '')
    format_type = request.args.get('format_type', '')
    issues = request.args.get('issues', '').split(',') if request.args.get('issues') else []
    
    return render_template('result.html',
                         aadhaar_number=aadhaar_number,
                         name=name,
                         dob=dob,
                         format_type=format_type,
                         issues=issues)

if __name__ == '__main__':
    print("🚀 Starting ULTRA OPTIMIZED server...")
    print("⚡ Preloading OCR model...")
    get_ocr_reader()  # Preload model
    print("✅ Server ready! Processing time: 1-2 seconds")
    app.run(debug=True, host='127.0.0.1', port=5000)
