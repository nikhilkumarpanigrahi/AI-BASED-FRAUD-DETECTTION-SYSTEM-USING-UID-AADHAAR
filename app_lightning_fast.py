from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import uuid
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import threading

# Import ultra-fast modules
from utils.ocr_ultra_fast import extract_aadhaar_ultra_fast, detect_forgery_ultra_fast

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads/'
RESULTS_FOLDER = 'static/results/'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# Thread pool for background processing
executor = ThreadPoolExecutor(max_workers=6)  # More workers for parallel processing

# Store task processing status
task_status = dict()

def process_aadhaar_lightning_fast(file_path, task_id):
    """Lightning-fast Aadhaar processing - optimized for maximum speed."""
    try:
        task_status[task_id] = {'status': 'processing', 'progress': 30}
        
        # Extract data using ultra-fast OCR
        parsed = extract_aadhaar_ultra_fast(file_path)
        
        task_status[task_id] = {'status': 'processing', 'progress': 70}
        
        # Ultra-fast fraud detection
        issues = detect_forgery_ultra_fast(parsed)
        
        task_status[task_id] = {'status': 'processing', 'progress': 90}
        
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

@app.route('/debug')
def debug():
    """Debug upload page."""
    with open('debug_upload.html', 'r') as f:
        return f.read()

@app.route('/process', methods=['POST'])
def process():
    """Handle file upload and start processing."""
    if 'aadhaar_file' not in request.files:
        return redirect(url_for('index'))
    
    file = request.files['aadhaar_file']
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
        executor.submit(process_aadhaar_lightning_fast, file_path, task_id)
        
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
    
    # Create text object to match template structure
    text = {
        'aadhaar_number': aadhaar_number,
        'name': name,
        'dob': dob,
        'format': format_type
    }
    
    return render_template('result.html',
                         text=text,
                         issues=issues,
                         now=datetime.now())

if __name__ == '__main__':
    print("⚡ Starting LIGHTNING FAST server...")
    print("🚀 Optimized for 1-2 second processing!")
    print("✅ Server ready! Upload an Aadhaar image to test...")
    app.run(debug=True, host='127.0.0.1', port=5000)
