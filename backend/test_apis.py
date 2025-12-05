"""Test script to verify all API keys are working"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 50)
print("API KEY VERIFICATION")
print("=" * 50)

# 1. Check AssemblyAI
print("\n1. ASSEMBLYAI API KEY:")
assemblyai_key = os.getenv("ASSEMBLYAI_API_KEY")
if assemblyai_key:
    print(f"   ✅ Found: {assemblyai_key[:10]}...{assemblyai_key[-4:]}")
else:
    print("   ❌ NOT FOUND")

# 2. Check Google API
print("\n2. GOOGLE API KEY:")
google_key = os.getenv("GOOGLE_API_KEY")
if google_key:
    print(f"   ✅ Found: {google_key[:10]}...{google_key[-4:]}")
else:
    print("   ❌ NOT FOUND")

# 3. Check Murf API
print("\n3. MURF API KEY:")
murf_key = os.getenv("MURF_API_KEY")
if murf_key:
    print(f"   ✅ Found: {murf_key[:10]}...{murf_key[-4:]}")
else:
    print("   ⚠️ NOT FOUND (will use gTTS fallback)")

print("\n" + "=" * 50)
print("TESTING API CONNECTIONS...")
print("=" * 50)

# Test Google Gemini
print("\n4. TESTING GOOGLE GEMINI...")
try:
    import google.generativeai as genai
    if google_key:
        genai.configure(api_key=google_key)
        model = genai.GenerativeModel("gemini-2.0-flash-exp")
        response = model.generate_content("Say 'Hello, I am working!' in exactly those words.")
        print(f"   ✅ Gemini Response: {response.text[:50]}...")
    else:
        print("   ❌ Cannot test - no API key")
except Exception as e:
    print(f"   ❌ Gemini Error: {e}")

# Test AssemblyAI (just verify key format)
print("\n5. TESTING ASSEMBLYAI KEY FORMAT...")
try:
    if assemblyai_key:
        if len(assemblyai_key) == 32:
            print(f"   ✅ Key format looks valid (32 characters)")
        else:
            print(f"   ⚠️ Key length: {len(assemblyai_key)} (expected 32)")
    else:
        print("   ❌ Cannot test - no API key")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 50)
print("VERIFICATION COMPLETE")
print("=" * 50)

