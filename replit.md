# Document Agent - Voice & Text Assistant

## Overview
A powerful document-processing agent that can read various document types (PDF, DOCX, TXT, MD) and perform specialized functionalities like sales calls and support through both voice and text interfaces.

## Features
- **Document Parsing**: Supports PDF, DOCX, TXT, and Markdown files
- **Multi-Modal Interaction**: Voice (speech-to-text, text-to-speech) and text chat
- **AI-Powered Agent**: Uses OpenAI GPT-4o-mini via Replit AI Integrations
- **Specialized Modes**: 
  - Sales Call mode
  - Support mode
  - General assistance mode

## Tech Stack
- **Backend**: Flask (Python 3.11)
- **Document Parsing**: PyMuPDF (PDF), python-docx (DOCX)
- **Voice Processing**: SpeechRecognition, pyttsx3
- **AI**: OpenAI API via Replit AI Integrations
- **Frontend**: HTML5, JavaScript, CSS3

## Project Structure
```
.
├── app.py                  # Flask application with API endpoints
├── agent.py               # Document agent logic with OpenAI integration
├── document_parser.py     # Document parsing module
├── voice_processor.py     # Voice processing (STT/TTS)
├── templates/
│   └── index.html        # Frontend UI
├── uploads/              # Uploaded documents storage
└── static/               # Generated audio files
```

## API Endpoints
- `POST /api/upload` - Upload documents
- `POST /api/set-functionality` - Set agent mode (sales/support/general)
- `POST /api/chat` - Send text messages
- `POST /api/voice-to-text` - Convert speech to text
- `POST /api/text-to-voice` - Convert text to speech
- `POST /api/clear` - Clear conversation history

## Recent Changes (October 12, 2025)
- Initial project setup with complete document agent system
- Implemented document parsing for PDF, DOCX, TXT, MD formats using PyMuPDF and python-docx
- Created voice processing with full STT and TTS capabilities:
  - MediaRecorder API for browser-based voice recording
  - Pydub + ffmpeg for WebM to WAV conversion
  - Google Speech Recognition for transcription
  - pyttsx3 for text-to-speech (with graceful fallback)
- Built AI agent with contextual document understanding and smart truncation (8K char limit)
- Developed modern web interface with:
  - Drag-and-drop file upload
  - Three functionality modes (Sales, Support, General)
  - Text and voice chat capabilities
  - Real-time status updates
- Integrated Replit AI Integrations for OpenAI GPT-4o-mini access
- Added robust error handling and automatic cleanup of temporary files

## Environment Variables
- `AI_INTEGRATIONS_OPENAI_API_KEY` - Managed by Replit AI Integrations
- `AI_INTEGRATIONS_OPENAI_BASE_URL` - Managed by Replit AI Integrations

## Usage
1. Upload documents using the file upload interface
2. Select functionality type (Sales, Support, or General)
3. Interact via text or voice
4. The agent will use uploaded documents as context for responses
