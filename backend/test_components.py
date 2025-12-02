"""Quick test of all components"""
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 50)
print("Testing Voice Assistant Components")
print("=" * 50)

# Test 1: Google API Key
print("\n1. Testing Google API Key...")
google_key = os.getenv("GOOGLE_API_KEY")
if google_key:
    print(f"✓ GOOGLE_API_KEY found: {google_key[:20]}...")
else:
    print("✗ GOOGLE_API_KEY not found!")

# Test 2: Gemini API
print("\n2. Testing Gemini API...")
try:
    import google.generativeai as genai
    genai.configure(api_key=google_key)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    response = model.generate_content("Say 'Hello' in 3 words")
    print(f"✓ Gemini works: {response.text}")
except Exception as e:
    print(f"✗ Gemini failed: {e}")

# Test 3: gTTS
print("\n3. Testing gTTS...")
try:
    from gtts import gTTS
    tts = gTTS(text="Test", lang='en')
    test_file = "test_tts.mp3"
    tts.save(test_file)
    print(f"✓ gTTS works: saved to {test_file}")
    os.remove(test_file)
except Exception as e:
    print(f"✗ gTTS failed: {e}")

# Test 4: AssemblyAI
print("\n4. Testing AssemblyAI...")
assembly_key = os.getenv("ASSEMBLYAI_API_KEY")
if assembly_key:
    print(f"✓ ASSEMBLYAI_API_KEY found: {assembly_key[:20]}...")
else:
    print("✗ ASSEMBLYAI_API_KEY not found!")

print("\n" + "=" * 50)
print("Test Complete")
print("=" * 50)
