"""
Simple working version with direct WebSocket handling
"""
from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'cooking-assistant-secret'
CORS(app)

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', logger=True)

# Ensure directories
Path("static/audio").mkdir(parents=True, exist_ok=True)

# Initialize agents as None
llm_agent = None
tts_agent = None

def init_agents():
    """Initialize agents with proper error handling"""
    global llm_agent, tts_agent
    
    # Initialize Gemini
    try:
        import google.generativeai as genai
        api_key = os.getenv("GOOGLE_API_KEY")
        genai.configure(api_key=api_key)
        
        class SimpleLLM:
            def __init__(self):
                self.model = genai.GenerativeModel(
                    'gemini-2.0-flash-exp',
                    system_instruction="You are a helpful cooking assistant. Give brief, clear cooking advice in 2-3 sentences."
                )
            
            def ask(self, question):
                try:
                    response = self.model.generate_content(question)
                    return response.text.strip()
                except Exception as e:
                    logger.error(f"Gemini error: {e}")
                    return f"Sorry, I had an error: {str(e)}"
        
        llm_agent = SimpleLLM()
        logger.info("✓ LLM initialized")
    except Exception as e:
        logger.warning(f"LLM init failed: {e}")
    
    # Initialize TTS
    try:
        from gtts import gTTS
        
        class SimpleTTS:
            def speak(self, text, filename):
                try:
                    tts = gTTS(text=text, lang='en', slow=False)
                    tts.save(filename)
                    logger.info(f"TTS saved: {filename}")
                    return filename
                except Exception as e:
                    logger.error(f"TTS error: {e}")
                    return None
        
        tts_agent = SimpleTTS()
        logger.info("✓ TTS initialized")
    except Exception as e:
        logger.warning(f"TTS init failed: {e}")

# Initialize on startup
init_agents()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/audio/<filename>')
def serve_audio(filename):
    return send_from_directory('static/audio', filename)

@app.route('/health')
def health():
    return {'status': 'ok', 'llm': llm_agent is not None, 'tts': tts_agent is not None}

# SocketIO Events
@socketio.on('connect')
def handle_connect():
    logger.info("Client connected")
    emit('status', {'message': 'Connected'})

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Client disconnected")

@socketio.on('user_message')
def handle_message(data):
    """Handle text message from quick buttons"""
    text = data.get('text', '')
    logger.info(f"User asked: {text}")
    
    # Show user message
    emit('transcript', {'text': text, 'formatted': True})
    
    # Get LLM response
    if llm_agent:
        logger.info("Calling Gemini...")
        response = llm_agent.ask(text)
        logger.info(f"Got response: {response[:100]}")
        
        emit('assistant_reply', {'text': response})
        
        # Generate TTS
        if tts_agent:
            import time
            audio_file = f"static/audio/response_{int(time.time())}.mp3"
            tts_agent.speak(response, audio_file)
            emit('tts_audio', {'url': f'/audio/response_{int(time.time())}.mp3'})
    else:
        emit('assistant_reply', {'text': 'LLM not available. Check API key.'})

if __name__ == '__main__':
    logger.info("Starting Cooking Assistant...")
    logger.info("LLM Ready:" + str(llm_agent is not None))
    logger.info("TTS Ready: " + str(tts_agent is not None))
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
