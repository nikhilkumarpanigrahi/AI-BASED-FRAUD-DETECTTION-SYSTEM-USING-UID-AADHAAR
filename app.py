from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
from datetime import datetime
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import uuid

# Defer heavy imports (models, OCR) until processing time so the Flask
# server can start quickly without downloading model weights or importing
# large native libraries.
def _lazy_imports():
    # import locally to avoid startup cost
    from utils.detector import detect_aadhaar_regions
    from utils.ocr_extractor import extract_aadhaar_data
    from utils.fraud_check import detect_forgery
    from utils.model_cache import preload_all_models
    return detect_aadhaar_regions, extract_aadhaar_data, detect_forgery, preload_all_models

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads/'
RESULTS_FOLDER = 'static/results/'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# Thread pool for background processing
executor = ThreadPoolExecutor(max_workers=2)

# Store task processing status
task_status = dict()

def process_aadhaar_async(file_path, task_id):
    """Process Aadhaar card in background thread with timeout."""
    try:
        task_status[task_id] = {'status': 'processing', 'progress': 10}
        
        # Import heavy modules
        detect_aadhaar_regions, extract_aadhaar_data, detect_forgery, preload_all_models = _lazy_imports()
        
        task_status[task_id] = {'status': 'processing', 'progress': 30}
        
        # Run OCR extraction with both strict and lenient validation
        parsed_strict = extract_aadhaar_data(file_path, strict_validation=True)
        parsed_lenient = extract_aadhaar_data(file_path, strict_validation=False)
        
        task_status[task_id] = {'status': 'processing', 'progress': 60}
        
        # Use lenient results but add warnings for strict validation failures
        parsed = parsed_lenient
        issues = detect_forgery(parsed, strict_validation=False)
        
        # Add warning if strict validation failed but lenient found something
        if not parsed_strict.get('aadhaar_number') and parsed_lenient.get('aadhaar_number'):
            issues.append("Warning: Aadhaar number found but may not pass official UIDAI validation")
        
        task_status[task_id] = {'status': 'processing', 'progress': 80}
        
        # Filter only essential information
        essential_info = {
            'aadhaar_number': parsed.get('aadhaar_number', ''),
            'name': parsed.get('name', ''),
            'dob': parsed.get('dob', ''),
            'format': parsed.get('format', '')
        }
        
        task_status[task_id] = {'status': 'completed', 'progress': 100, 
                               'result': {'text': essential_info, 'issues': issues}}
        
    except TimeoutError:
        task_status[task_id] = {'status': 'error', 'progress': 0, 'error': 'Processing timed out. Please try with a clearer image.'}
    except Exception as e:
        import traceback
        error_msg = f"Processing failed: {str(e)}"
        print(f"Error in process_aadhaar_async: {error_msg}")
        print(f"Traceback: {traceback.format_exc()}")
        task_status[task_id] = {'status': 'error', 'progress': 0, 'error': error_msg}

@app.route('/')
def upload_page():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    """Process Aadhaar card."""
    file = request.files['aadhaar_file']
    if file:
        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)
        
        # Generate unique task ID
        task_id = str(uuid.uuid4())
        # Initialize task status immediately
        task_status[task_id] = {'status': 'processing', 'progress': 0}
        # Start background processing
        executor.submit(process_aadhaar_async, path, task_id)

        # Redirect to processing page
        return redirect(url_for('show_processing_page', task_id=task_id))
    
    return redirect(url_for('upload_page'))

@app.route('/processing/<task_id>')
def show_processing_page(task_id):
    """Show processing status page."""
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
    """Show final result."""
    aadhaar_number = request.args.get('aadhaar_number', '')
    name = request.args.get('name', '')
    dob = request.args.get('dob', '')
    format_type = request.args.get('format', '')
    issues_str = request.args.get('issues', '')
    
    issues = issues_str.split(',') if issues_str else []
    
    essential_info = {
        'aadhaar_number': aadhaar_number,
        'name': name,
        'dob': dob,
        'format': format_type
    }
    
    return render_template('result.html', 
                         text=essential_info,
                         issues=issues,
                         now=datetime.now())

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
