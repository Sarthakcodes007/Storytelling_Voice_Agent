"""
Cooking Assistant with Mock LLM (for when Gemini is rate-limited)
"""
from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import logging
import os
import time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cooking-assistant-secret'
CORS(app)

socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

Path("static/audio").mkdir(parents=True, exist_ok=True)

# Initialize ASR Agent
asr_agent = None
try:
    from agents.asr_agent import ASRAgent
    asr_agent = ASRAgent()
    logger.info("✓ ASR initialized (AssemblyAI)")
except Exception as e:
    logger.warning(f"ASR init failed: {e}")

# Mock cooking responses
COOKING_RESPONSES = {
    "scrambled eggs": "Heat a non-stick pan over medium heat with butter. Whisk 2-3 eggs with a splash of milk and salt. Pour into the pan and gently stir with a spatula, creating soft curds. Remove from heat while still slightly wet as they'll continue cooking. Serve immediately!",
    
    "perfect rice": "Use a 1:2 ratio of rice to water. Rinse rice until water runs clear. Bring water to boil, add rice and a pinch of salt. Cover, reduce to low heat and simmer for 18 minutes. Turn off heat and let steam for 5 minutes without lifting the lid. Fluff with a fork!",
    
    "chocolate cake": "Preheat oven to 350°F. Mix 1¾ cups flour, 2 cups sugar, ¾ cup cocoa, 1½ tsp baking soda. Add 2 eggs, 1 cup milk, ½ cup oil, 2 tsp vanilla, and 1 cup hot water. Pour into greased pan and bake 30-35 minutes. Cool before frosting!",
    
    "pasta carbonara": "Cook spaghetti until al dente. Meanwhile, fry diced bacon until crispy. Whisk 3 egg yolks with grated Parmesan. Drain pasta, toss with bacon and its fat. Remove from heat, quickly mix in egg mixture (residual heat cooks eggs). Season with black pepper. Serve immediately!",
    
    "pizza": "Mix 3 cups flour, 1 packet yeast, 1 tbsp sugar, 1 tsp salt. Add 1 cup warm water and 2 tbsp olive oil. Knead 5-7 minutes. Let rise 1 hour. Roll out, add sauce and toppings. Bake at 450°F for 12-15 minutes until golden and bubbly!",
}

def get_cooking_response(question):
    """Get mock cooking response"""
    question_lower = question.lower()
    
    # Check for keywords
    for key, response in COOKING_RESPONSES.items():
        if key in question_lower:
            return response
    
    # Generic response
    return "I'd love to help with that recipe! For best results, I recommend checking the specific measurements and cooking temperatures for your dish. What specific cooking technique would you like to know more about?"

# Initialize TTS
tts_agent = None
try:
    from gtts import gTTS
    class SimpleTTS:
        def speak(self, text, filename):
            try:
                tts = gTTS(text=text, lang='en', slow=False)
                tts.save(filename)
                logger.info(f"✓ TTS saved: {filename}")
                return filename
            except Exception as e:
                logger.error(f"TTS error: {e}")
                return None
    
    tts_agent = SimpleTTS()
    logger.info("✓ TTS initialized (gTTS)")
except Exception as e:
    logger.warning(f"TTS init failed: {e}")

# ASR Callback
def on_asr_transcript(transcript: str, formatted: bool, metadata: dict):
    """Called when ASR produces a transcript"""
    logger.info(f"🎤 ASR: {transcript} (formatted={formatted})")
    
    # Send transcript to client
    socketio.emit('transcript', {'text': transcript, 'formatted': formatted})
    
    # Only process formatted (final) transcripts
    if not formatted:
        return
    
    # Get mock response
    logger.info("🤖 Getting cooking response...")
    response = get_cooking_response(transcript)
    logger.info(f"💬 Response: {response[:50]}...")
    
    socketio.emit('assistant_reply', {'text': response})
    
    # Generate TTS
    if tts_agent:
        logger.info("🔊 Generating audio...")
        audio_filename = f"response_{int(time.time())}.mp3"
        audio_path = f"static/audio/{audio_filename}"
        
        if tts_agent.speak(response, audio_path):
            socketio.emit('tts_audio', {'url': f'/audio/{audio_filename}'})
            logger.info("✓ Audio sent to client")

# Register ASR callback
if asr_agent:
    asr_agent.register_on_transcript(on_asr_transcript)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/audio/<filename>')
def serve_audio(filename):
    return send_from_directory('static/audio', filename)

@app.route('/health')
def health():
    return {'status': 'ok', 'mode': 'mock_llm', 'tts': tts_agent is not None}

@socketio.on('connect')
def handle_connect():
    logger.info("✓ Client connected")
    
    # Start ASR agent
    if asr_agent:
        try:
            asr_agent.start(use_microphone=False)
            logger.info("✓ ASR started (streaming mode)")
        except Exception as e:
            logger.error(f"ASR start failed: {e}")
    
    emit('status', {'message': 'Connected'})

@socketio.on('disconnect')
def handle_disconnect():
    logger.info("Client disconnected")
    
    # Stop ASR agent
    if asr_agent:
        try:
            asr_agent.stop()
            logger.info("ASR stopped")
        except Exception as e:
            logger.error(f"ASR stop failed: {e}")

@socketio.on('audio_data')
def handle_audio_data(data):
    """Handle incoming audio data from microphone"""
    try:
        import base64
        # Data is base64 encoded PCM16 audio
        audio_bytes = base64.b64decode(data['audio'])
        
        # Push to ASR agent
        if asr_agent:
            asr_agent.push_audio_bytes(audio_bytes)
            # Log every 100 chunks to avoid spam
            if not hasattr(handle_audio_data, 'count'):
                handle_audio_data.count = 0
            handle_audio_data.count += 1
            if handle_audio_data.count % 100 == 0:
                logger.info(f"📡 Received {handle_audio_data.count} audio chunks from client")
        else:
            logger.warning("ASR agent not available!")
    except Exception as e:
        logger.error(f"Audio data error: {e}")

@socketio.on('user_message')
def handle_message(data):
    """Handle text message from quick buttons"""
    text = data.get('text', '')
    logger.info(f"📝 User asked: {text}")
    
    # Show user message
    emit('transcript', {'text': text, 'formatted': True})
    
    # Get response (mock)
    logger.info("🤖 Getting cooking response...")
    response = get_cooking_response(text)
    logger.info(f"💬 Response: {response[:50]}...")
    
    emit('assistant_reply', {'text': response})
    
    # Generate TTS
    if tts_agent:
        logger.info("🔊 Generating audio...")
        audio_filename = f"response_{int(time.time())}.mp3"
        audio_path = f"static/audio/{audio_filename}"
        
        if tts_agent.speak(response, audio_path):
            emit('tts_audio', {'url': f'/audio/{audio_filename}'})
            logger.info("✓ Audio sent to client")
    else:
        logger.warning("TTS not available")

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🍳 AI COOKING ASSISTANT")
    print("=" * 60)
    print(f"ASR: {'AssemblyAI ✓' if asr_agent else 'Not available ✗'}")
    print("LLM: Mock responses (Gemini rate-limited)")
    print(f"TTS: {'gTTS ✓' if tts_agent else 'Not available ✗'}")
    print("URL: http://localhost:5000")
    print("=" * 60 + "\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
