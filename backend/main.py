"""
main.py
Flask-based Interactive Voice Storyteller
Serves HTML templates and handles WebSocket for real-time audio streaming
"""

from flask import Flask, render_template, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import logging
import os
import asyncio
import base64
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from agents.asr_agent import ASRAgent
from agents.llm_agent import LLMAgent
from agents.tts_agent import TTSAgent
from agents.state import ConversationState

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
CORS(app)

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize agents
asr_agent = None
llm_agent = None
tts_agent = None
conversation_state = ConversationState()
current_voice_id = "en-US-natalie"  # Default voice

# Ensure directories exist
Path("static/audio").mkdir(parents=True, exist_ok=True)


def init_agents():
    """Initialize AI agents on first connection"""
    global asr_agent, llm_agent, tts_agent
    
    if not asr_agent:
        logger.info("Initializing agents...")
        try:
            asr_agent = ASRAgent()
            logger.info("ASR Agent initialized")
        except Exception as e:
            logger.warning(f"ASR Agent initialization failed: {e}")
            asr_agent = None
        
        try:
            llm_agent = LLMAgent()
            logger.info("LLM Agent initialized")
        except Exception as e:
            logger.warning(f"LLM Agent initialization failed: {e}")
            llm_agent = None
        
        try:
            tts_agent = TTSAgent()
            logger.info("TTS Agent initialized")
        except Exception as e:
            logger.warning(f"TTS Agent initialization failed: {e}")
            tts_agent = None
        
        # Register ASR transcript callback if ASR agent exists
        if asr_agent:
            asr_agent.register_on_transcript(on_transcript_received)
        
        logger.info("Agent initialization complete")


def on_transcript_received(transcript: str, formatted: bool, metadata: dict):
    """Callback when ASR produces a transcript"""
    logger.info(f"Transcript (formatted={formatted}): {transcript}")

    # Only process and display fully formatted transcripts (complete sentences)
    if not formatted:
        logger.debug("Skipping partial transcript, waiting for formatted version")
        return

    # Send transcript to client for display
    socketio.emit('transcript', {
        'text': transcript,
        'formatted': True
    })

    # Add to conversation state
    conversation_state.append_user(transcript)

    # Generate LLM response
    try:
        logger.info("=" * 50)
        logger.info(f"Processing user input: {transcript}")
        logger.info("=" * 50)

        if not llm_agent:
            logger.error("LLM agent is None!")
            socketio.emit('assistant_reply', {'text': "Sorry, the AI is not initialized. Please check the logs."})
            return

        logger.info("Calling Gemini LLM...")
        context = conversation_state.as_messages()
        logger.info(f"Context has {len(context)} messages")

        response = llm_agent.generate_response(transcript, context=context)
        logger.info(f"LLM Response received: {response}")

        if not response or len(response.strip()) == 0:
            logger.error("Empty response from LLM!")
            response = "Hmm, I lost my train of thought there. Could you tell me what kind of story you'd like to hear?"

        conversation_state.append_assistant(response)

        # Send response to client
        logger.info("Sending response to client...")
        socketio.emit('assistant_reply', {'text': response})

        # Generate TTS
        if not tts_agent:
            logger.warning("TTS agent is None - skipping audio generation")
            return

        logger.info("Starting TTS generation...")
        import time
        audio_filename = f"response_{int(time.time())}.mp3"
        audio_path = f"static/audio/{audio_filename}"

        logger.info(f"TTS output path: {audio_path}")
        # Increase TTS speed by passing a faster rate (see tts_agent.py patch)
        # Use the globally selected voice ID
        tts_agent.synthesize_to_file(response, audio_path, voice_id=current_voice_id, speed=1.4)

        # Send audio URL to client
        audio_url = f'/audio/{audio_filename}'
        logger.info(f"Sending audio URL to client: {audio_url}")
        socketio.emit('tts_audio', {'url': audio_url})
        logger.info("TTS audio sent successfully")

    except Exception as e:
        logger.exception("=" * 50)
        logger.exception(f"CRITICAL ERROR processing transcript: {e}")
        logger.exception("=" * 50)
        error_msg = "Oh dear, I stumbled over my words! Let's try that again - what would you like to hear?"
        socketio.emit('assistant_reply', {'text': error_msg})


# ==================== Flask Routes ====================

@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/audio/<filename>')
def serve_audio(filename):
    """Serve generated audio files"""
    return send_from_directory('static/audio', filename)


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'StoryWeaver Voice Storyteller is running'})


# ==================== SocketIO Events ====================

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info("Client connected")
    init_agents()
    
    # Start ASR agent if available
    if asr_agent:
        try:
            asr_agent.start(use_microphone=False)
            emit('status', {'message': 'Connected successfully'})
        except Exception as e:
            logger.exception("Error starting ASR")
            emit('error', {'message': f'Failed to start ASR: {str(e)}'})
    else:
        emit('status', {'message': 'Connected (ASR unavailable - check API keys)'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info("Client disconnected")
    
    # Stop ASR agent
    if asr_agent:
        try:
            asr_agent.stop()
        except Exception as e:
            logger.exception("Error stopping ASR")

    # Clear audio folder
    try:
        audio_dir = Path("static/audio")
        if audio_dir.exists():
            for file in audio_dir.glob("*"):
                if file.is_file():
                    file.unlink()
            logger.info("Cleared static/audio folder")
    except Exception as e:
        logger.exception("Error clearing audio folder")


@socketio.on('audio_data')
def handle_audio_data(data):
    """Handle incoming audio data from client"""
    try:
        # Data is base64 encoded PCM16 audio
        audio_bytes = base64.b64decode(data['audio'])
        
        # Push to ASR agent
        if asr_agent:
            asr_agent.push_audio_bytes(audio_bytes)
    except Exception as e:
        logger.exception("Error handling audio data")
        emit('error', {'message': str(e)})


@socketio.on('user_message')
def handle_user_message(data):
    """Handle text message from user (for testing)"""
    text = data.get('text', '')
    logger.info(f"User message: {text}")
    
    # Trigger the same flow as transcript
    on_transcript_received(text, True, {})


@socketio.on('set_voice')
def handle_set_voice(data):
    """Handle voice selection change"""
    global current_voice_id
    voice_id = data.get('voice_id')
    if voice_id:
        current_voice_id = voice_id
        logger.info(f"Voice changed to: {current_voice_id}")
        emit('status', {'message': f'Voice changed to {voice_id}'})


# ==================== Main ====================

if __name__ == '__main__':
    logger.info("Starting StoryWeaver - Interactive Voice Storyteller...")
    logger.info("Server will be available at http://localhost:5000")
    
    socketio.run(
        app,
        host='0.0.0.0',
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )
