from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
import os
import json
from pathlib import Path
import threading
from datetime import datetime
import sys

# Import the meeting summarizer
from main import MeetingSummarizer

app = Flask(__name__)
CORS(app)

# Store processing jobs
jobs = {}
job_counter = 0
job_lock = threading.Lock()

def process_video_background(job_id, url):
    """Background task to process video"""
    import sys
    from io import StringIO
    
    try:
        jobs[job_id]['status'] = 'processing'
        jobs[job_id]['stage'] = 'Initializing...'
        
        # Capture stdout to detect stage changes
        class StageCapture:
            def __init__(self, job_id):
                self.job_id = job_id
                self.terminal = sys.stdout
                
            def write(self, message):
                self.terminal.write(message)
                
                # Check for progress messages first
                if '[PROGRESS]' in message:
                    # Parse: [PROGRESS] Step 1: 50% - Message
                    import re
                    match = re.search(r'\[PROGRESS\] Step (\d+): (\d+)% - (.+)', message)
                    if match:
                        step = int(match.group(1))
                        percentage = int(match.group(2))
                        msg = match.group(3).strip()
                        jobs[self.job_id]['step'] = step
                        jobs[self.job_id]['progress'] = percentage
                        jobs[self.job_id]['stage'] = msg
                    return
                
                # Update stage based on stdout messages (fallback)
                msg_lower = message.lower()
                if 'step 1:' in msg_lower or 'downloading audio' in msg_lower:
                    jobs[self.job_id]['stage'] = 'Downloading audio from YouTube...'
                elif 'step 2:' in msg_lower or 'language detection' in msg_lower:
                    jobs[self.job_id]['stage'] = 'Detecting language...'
                elif 'step 3:' in msg_lower or 'speaker diarization' in msg_lower:
                    jobs[self.job_id]['stage'] = 'Identifying speakers...'
                elif 'step 4:' in msg_lower or 'transcription' in msg_lower:
                    jobs[self.job_id]['stage'] = 'Transcribing audio...'
                elif 'step 5:' in msg_lower or 'sentiment analysis' in msg_lower:
                    jobs[self.job_id]['stage'] = 'Analyzing sentiment...'
                elif 'step 6:' in msg_lower or 'summarization' in msg_lower:
                    jobs[self.job_id]['stage'] = 'Generating summary...'
                    
            def flush(self):
                self.terminal.flush()
        
        # Progress callback function
        def progress_callback(step, percentage, message):
            jobs[job_id]['stage'] = message
            jobs[job_id]['step'] = step
            jobs[job_id]['progress'] = percentage
        
        # Redirect stdout
        old_stdout = sys.stdout
        sys.stdout = StageCapture(job_id)
        
        try:
            # Initialize summarizer
            summarizer = MeetingSummarizer()
            
            # Process the video with progress callback
            results = summarizer.process_meeting(url, progress_callback=progress_callback)
            
            # Save the results to get file paths
            output_files = summarizer.save_results(results, output_formats=['txt', 'json'])
            
        finally:
            # Restore stdout
            sys.stdout = old_stdout
        
        # Extract data from results
        metadata = results.get('metadata', {})
        segments = results.get('segments', [])
        content_summary = results.get('content_summary', {})
        speaker_summary = results.get('speaker_summary', {})
        
        # Extract speaker summaries from content_summary
        speaker_summaries = content_summary.get('speaker_summaries', {})
        overall_summary = content_summary.get('overall_summary', content_summary.get('comprehensive_summary', 'No summary available'))
        
        # Build response data
        response_data = {
            'video_title': metadata.get('source_title', 'Unknown'),
            'duration': metadata.get('duration', 0),
            'duration_formatted': f"{int(metadata.get('duration', 0) // 60)}:{int(metadata.get('duration', 0) % 60):02d}",
            'language': metadata.get('source_language', 'N/A'),
            'num_speakers': metadata.get('num_speakers', 0),
            'num_segments': len(segments),
            'comprehensive_summary': overall_summary,
            'speaker_summaries': speaker_summaries,
            'text_file': output_files.get('txt', '').split('\\')[-1] if output_files.get('txt') else None,
            'json_file': output_files.get('json', '').split('\\')[-1] if output_files.get('json') else None,
        }
        
        jobs[job_id]['status'] = 'completed'
        jobs[job_id]['results'] = response_data
        jobs[job_id]['completed_at'] = datetime.now().isoformat()
        
    except Exception as e:
        jobs[job_id]['status'] = 'failed'
        jobs[job_id]['error'] = str(e)
        jobs[job_id]['completed_at'] = datetime.now().isoformat()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/process', methods=['POST'])
def process_video():
    """Start processing a YouTube video"""
    global job_counter
    
    data = request.get_json()
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    # Create new job
    with job_lock:
        job_counter += 1
        job_id = f"job_{job_counter}"
        
        jobs[job_id] = {
            'id': job_id,
            'url': url,
            'status': 'queued',
            'stage': 'Queued',
            'step': 0,
            'progress': 0,
            'created_at': datetime.now().isoformat()
        }
    
    # Start background processing
    thread = threading.Thread(target=process_video_background, args=(job_id, url))
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'job_id': job_id,
        'status': 'queued',
        'message': 'Processing started'
    })

@app.route('/api/status/<job_id>', methods=['GET'])
def get_status(job_id):
    """Get the status of a processing job"""
    if job_id not in jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = jobs[job_id]
    response = {
        'id': job['id'],
        'url': job['url'],
        'status': job['status'],
        'stage': job.get('stage', ''),
        'step': job.get('step', 0),
        'progress': job.get('progress', 0),
        'created_at': job['created_at']
    }
    
    if job['status'] == 'completed':
        response['completed_at'] = job.get('completed_at')
        response['results'] = job.get('results')
    elif job['status'] == 'failed':
        response['error'] = job.get('error')
        response['completed_at'] = job.get('completed_at')
    
    return jsonify(response)

@app.route('/api/outputs/<filename>')
def get_output(filename):
    """Serve output files"""
    outputs_dir = Path('outputs')
    return send_from_directory(outputs_dir, filename)

@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all processing jobs"""
    job_list = []
    for job_id, job in jobs.items():
        job_list.append({
            'id': job['id'],
            'url': job['url'],
            'status': job['status'],
            'created_at': job['created_at']
        })
    
    return jsonify({'jobs': job_list})

if __name__ == '__main__':
    # Create outputs directory if it doesn't exist
    Path('outputs').mkdir(exist_ok=True)
    
    print("=" * 80)
    print("VIDEO SUMMARIZER WEB APP")
    print("=" * 80)
    print("\nServer starting on http://localhost:5000")
    print("\nEndpoints:")
    print("  - POST   /api/process     - Start processing a video")
    print("  - GET    /api/status/:id  - Check job status")
    print("  - GET    /api/jobs        - List all jobs")
    print("  - GET    /api/outputs/:f  - Download output files")
    print("\n" + "=" * 80)
    
    # Disable debug mode to avoid reloader import issues
    # Use use_reloader=False as extra safety
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False, threaded=True)
