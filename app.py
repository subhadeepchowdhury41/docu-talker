from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from document_parser import DocumentParser
from voice_processor import VoiceProcessor
from agent import DocumentAgent

app = Flask(__name__)
CORS(app)

app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static', exist_ok=True)

doc_parser = DocumentParser()
voice_processor = VoiceProcessor()
agent = DocumentAgent()

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'md'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_document():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'Unsupported file type. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        parsed_doc = doc_parser.parse_document(filepath)
        agent.add_document_context(parsed_doc)
        
        return jsonify({
            'success': True,
            'filename': parsed_doc['filename'],
            'format': parsed_doc['format'],
            'preview': doc_parser.get_document_summary(parsed_doc['content'], 300)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/set-functionality', methods=['POST'])
def set_functionality():
    try:
        data = request.json
        func_type = data.get('functionality', 'general')
        agent.set_functionality(func_type)
        
        return jsonify({
            'success': True,
            'functionality': func_type
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        response = agent.chat(user_message)
        
        return jsonify({
            'success': True,
            'response': response,
            'history': agent.get_conversation_history()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/voice-to-text', methods=['POST'])
def voice_to_text():
    audio_path = None
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_audio.webm')
        audio_file.save(audio_path)
        
        text = voice_processor.speech_to_text(audio_path)
        
        return jsonify({
            'success': True,
            'text': text
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
    finally:
        if audio_path and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except:
                pass


@app.route('/api/text-to-voice', methods=['POST'])
def text_to_voice():
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        audio_path = voice_processor.text_to_speech(text)
        
        if audio_path:
            return jsonify({
                'success': True,
                'audio_url': f'/{audio_path}'
            })
        else:
            return jsonify({
                'success': True,
                'audio_url': None,
                'message': 'TTS not available on this system'
            })
    
    except Exception as e:
        return jsonify({
            'success': True,
            'audio_url': None,
            'message': 'TTS failed (non-critical)'
        })


@app.route('/api/clear', methods=['POST'])
def clear_context():
    try:
        agent.clear_context()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
