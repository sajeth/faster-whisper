from flask import Flask, request, render_template_string, jsonify
from faster_whisper import WhisperModel
import os

app = Flask(__name__)
model = WhisperModel("tiny", device="cpu", compute_type="int8")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Faster Whisper Web UI</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .upload-area { border: 2px dashed #ccc; padding: 40px; text-align: center; margin: 20px 0; }
        .result { background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 5px; }
        button { background: #007cba; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #005a87; }
    </style>
</head>
<body>
    <h1>Faster Whisper Transcription</h1>
    <form id="uploadForm" enctype="multipart/form-data">
        <div class="upload-area">
            <input type="file" name="audio" accept="audio/*" required>
            <p>Select an audio file to transcribe</p>
        </div>
        <button type="submit">Transcribe</button>
    </form>
    <div id="result"></div>

    <script>
        document.getElementById('uploadForm').onsubmit = async function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            const result = document.getElementById('result');
            result.innerHTML = '<p>Transcribing...</p>';
            
            try {
                const response = await fetch('/transcribe', {
                    method: 'POST',
                    body: formData
                });
                const data = await response.json();
                
                if (data.error) {
                    result.innerHTML = `<div class="result"><strong>Error:</strong> ${data.error}</div>`;
                } else {
                    let html = `<div class="result">
                        <h3>Transcription Result</h3>
                        <p><strong>Language:</strong> ${data.language}</p>
                        <h4>Text:</h4>`;
                    data.segments.forEach(segment => {
                        html += `<p>[${segment.start}s -> ${segment.end}s] ${segment.text}</p>`;
                    });
                    html += '</div>';
                    result.innerHTML = html;
                }
            } catch (error) {
                result.innerHTML = `<div class="result"><strong>Error:</strong> ${error.message}</div>`;
            }
        };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/transcribe', methods=['POST'])
def transcribe():
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'})
        
        file = request.files['audio']
        if file.filename == '':
            return jsonify({'error': 'No file selected'})
        
        # Save uploaded file
        filepath = f"/tmp/{file.filename}"
        file.save(filepath)
        
        # Transcribe
        segments, info = model.transcribe(filepath)
        
        # Format results
        result_segments = []
        for segment in segments:
            result_segments.append({
                'start': f"{segment.start:.2f}",
                'end': f"{segment.end:.2f}",
                'text': segment.text.strip()
            })
        
        # Clean up
        os.remove(filepath)
        
        return jsonify({
            'language': info.language,
            'segments': result_segments
        })
        
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    debug_mode = os.getenv('DEBUG', 'false').lower() == 'true'
    app.run(host='0.0.0.0', port=10300, debug=debug_mode)