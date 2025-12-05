"""
tts_agent.py
Murf Falcon streaming TTS agent (class form) with gTTS fallback
"""

import os
import requests
from dotenv import load_dotenv
from typing import Optional, Callable
import logging
from pathlib import Path

load_dotenv()
logger = logging.getLogger("tts_agent")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [TTS] %(levelname)s: %(message)s")

# Default Murf endpoint
DEFAULT_TTS_URL = "https://global.api.murf.ai/v1/speech/stream"


class TTSAgent:
    def __init__(self, api_key: Optional[str] = None, tts_url: str = DEFAULT_TTS_URL):
        self.api_key = api_key or os.getenv("MURF_API_KEY")
        self.tts_url = tts_url
        
        # Check if Murf API key is valid
        self.use_murf = self._should_use_murf()
        
        if self.use_murf:
            logger.info("TTS Agent initialized with Murf AI")
        else:
            logger.info("TTS Agent will use gTTS fallback (no Murf key)")
    
    def _should_use_murf(self) -> bool:
        """Check if we have a valid Murf API key"""
        if not self.api_key:
            return False
        if self.api_key in ["your_murf_api_key_here", "placeholder"]:
            return False
        if not self.api_key.startswith("ap2_"):
            logger.warning(f"Murf API key doesn't look valid (should start with 'ap2_')")
            return False
        return True

    def synthesize_to_file(
        self,
        text: str,
        output_file: str = "audio.mp3",
        voice_id: str = "en-US-natalie",
        model: str = "FALCON",
        sample_rate: int = 24000,
        channel_type: str = "MONO",
        on_chunk: Optional[Callable[[bytes], None]] = None,
        speed: float = 1.4,
    ) -> Path:
        """
        Stream TTS from Murf (or use gTTS fallback) and write to output_file.
        """
        logger.info(f"TTS Request: text='{text[:50]}...', output={output_file}")
        
        # Try Murf first if we have a valid key
        if self.use_murf:
            logger.info("Attempting Murf TTS...")
            try:
                result = self._synthesize_murf(text, output_file, voice_id, model, sample_rate, channel_type, on_chunk, speed)
                logger.info(f"Murf TTS succeeded: {result}")
                return result
            except Exception as e:
                logger.error(f"Murf TTS failed: {e}")
                logger.info("Falling back to gTTS...")
        else:
            logger.info("Murf key not available, using gTTS...")

        # Fallback to gTTS - determine language from voice_id
        gtts_lang = 'hi' if voice_id.startswith("hi-IN") else 'en'
        result = self._synthesize_gtts(text, output_file, speed, lang=gtts_lang)
        logger.info(f"gTTS completed: {result}")
        return result
    
    def _synthesize_murf(
        self,
        text: str,
        output_file: str,
        voice_id: str,
        model: str,
        sample_rate: int,
        channel_type: str,
        on_chunk: Optional[Callable[[bytes], None]],
        speed: float = 1.0
    ) -> Path:
        """Synthesize using Murf AI Streaming"""
        # Determine locale based on voice_id
        if voice_id.startswith("hi-IN"):
            locale = "hi-IN"
        else:
            locale = "en-US"
        
        logger.info(f"Using locale: {locale} for voice: {voice_id}")
        
        headers = {"api-key": self.api_key, "Content-Type": "application/json"}
        payload = {
            "voice_id": voice_id,
            "text": text,
            "multi_native_locale": locale,
            "model": model,
            "format": "MP3",
            "sampleRate": sample_rate,
            "channelType": channel_type,
            "speed": speed,
        }

        logger.info("Sending TTS request to Murf...")
        response = requests.post(self.tts_url, headers=headers, json=payload, stream=True)

        if response.status_code != 200:
            error_text = response.text
            logger.error(f"Murf API Error {response.status_code}: {error_text}")
            raise RuntimeError(f"Murf TTS error {response.status_code}: {error_text}")

        output_path = Path(output_file)
        logger.info(f"Streaming Murf audio to {output_path}")
        
        with output_path.open("wb") as f:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    f.write(chunk)
                    if on_chunk:
                        try:
                            on_chunk(chunk)
                        except Exception:
                            logger.exception("on_chunk callback failed")
        
        logger.info(f"Murf TTS audio saved at {output_path.resolve()}")
        return output_path
    
    def _synthesize_gtts(self, text: str, output_file: str, speed: float = 1.0, lang: str = 'en') -> Path:
        """Fallback: synthesize using gTTS (Google Text-to-Speech)"""
        try:
            from gtts import gTTS
            import pydub

            logger.info(f"Synthesizing with gTTS: '{text[:50]}...' at speed {speed}, lang={lang}")

            tts = gTTS(text=text, lang=lang, slow=False)
            output_path = Path(output_file)
            tts.save(str(output_path))

            # Speed up audio using pydub if speed != 1.0
            if speed != 1.0:
                sound = pydub.AudioSegment.from_file(str(output_path))
                faster = sound.speedup(playback_speed=speed)
                faster.export(str(output_path), format="mp3")

            logger.info(f"gTTS audio saved at {output_path.resolve()}")
            return output_path

        except Exception as e:
            logger.exception("gTTS synthesis failed")
            raise RuntimeError(f"All TTS methods failed: {e}")
