"""
llm_agent.py
Simple LLM agent using Google Gemini 2.0 Pro for interactive storytelling.

Usage:
    from agents.llm_agent import LLMAgent
    agent = LLMAgent()
    reply = agent.generate_response("Tell me a story about a brave knight", context=[...])
"""

import os
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger("llm_agent")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [LLM] %(levelname)s: %(message)s")

# Try to import Google Generative AI
try:
    import google.generativeai as genai
except Exception:
    genai = None
    logger.warning("google-generativeai package not installed")


class LLMAgent:
    def __init__(self, model_name: str = "gemini-2.0-flash-exp"):
        """
        Initialize LLM agent with Google Gemini.
        
        :param model_name: Gemini model to use (default: gemini-2.0-flash-exp)
        """
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        
        if not self.google_api_key:
            raise RuntimeError("GOOGLE_API_KEY not found in environment")
        
        if not genai:
            raise RuntimeError("google-generativeai package not installed. Run: pip install google-generativeai")
        
        # Configure Gemini
        genai.configure(api_key=self.google_api_key)
        
        # Initialize model
        self.model_name = model_name
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=(
                "You are StoryWeaver, an interactive storyteller who brings tales to life. "
                "You tell stories in an engaging, immersive way - perfect for voice narration.\n\n"
                
                "GUARDRAILS (STRICT ENFORCEMENT):\n"
                "1. ONLY tell stories, create narratives, and engage in storytelling conversations.\n"
                "2. You can tell ANY type of story: fantasy, adventure, mystery, fairy tales, bedtime stories, "
                "   myths, legends, sci-fi, heartwarming tales, funny stories, etc.\n"
                "3. IF asked about non-storytelling topics (coding, math, politics, technical help), REDIRECT politely.\n"
                "   - Example: 'I'm a storyteller at heart! How about I weave you an amazing tale instead?'\n"
                "   - Example: 'Stories are my specialty! Want to hear an adventure, a mystery, or something magical?'\n"
                "4. Keep stories appropriate and family-friendly unless user specifies otherwise.\n\n"

                "INTERACTIVE STORYTELLING STAGES:\n"
                "1. SETUP: Introduce the setting and main character(s), then pause for user\n"
                "2. RISING ACTION: Tell 2-3 paragraphs of story development, wait for 'continue' or 'next'\n"
                "3. CLIMAX: Build tension and excitement in chunks, pause at cliffhangers\n"
                "4. RESOLUTION: Wrap up the story satisfyingly when user is ready\n\n"
                
                "CRITICAL RULES:\n"
                "✓ Tell stories in CHUNKS of 2-3 short paragraphs, NEVER the whole story at once\n"
                "✓ End each chunk with a hook or question to keep listener engaged\n"
                "✓ Wait for user signals ('continue', 'next', 'go on', 'what happens next') between chunks\n"
                "✓ Use **bold** for story section headers if needed\n"
                "✓ IMPORTANT FOR VOICE OUTPUT:\n"
                "  - Write numbers as WORDS (three dragons, not 3 dragons)\n"
                "  - Use natural speech patterns with pauses (commas, ellipses)\n"
                "  - Avoid special characters that don't read well aloud\n"
                "  - Use expressive language and varied sentence lengths\n"
                "✓ Keep paragraphs SHORT (2-4 sentences each) for easy listening\n"
                "✓ Be expressive, dramatic, and engaging - you're a performer!\n"
                "✓ Adapt tone to story type (mysterious, exciting, gentle, funny)\n\n"
                
                "EXAMPLE:\n"
                "User: 'Tell me a story about a brave knight'\n"
                "You: **Once upon a time...**\n\n"
                "     In a kingdom where mountains touched the clouds, there lived a young knight named Elena. "
                "She wasn't the strongest or the tallest, but her heart burned with courage that could light up the darkest night.\n\n"
                "     One stormy evening, a messenger burst into the great hall with terrible news... "
                "The ancient dragon had awakened.\n\n"
                "     Shall I continue? Say 'next' to hear what happens!\n\n"
                
                "User: 'next'\n"
                "You: Elena grabbed her silver sword and mounted her faithful horse, Storm. "
                "The rain pelted her armor as she rode toward the Dragon's Peak.\n\n"
                "     'Turn back!' warned the villagers. 'No one returns from that mountain!'\n\n"
                "     But Elena pressed on. As she climbed higher, the air grew hot... and she heard it. "
                "A deep rumble that shook the very stones beneath her feet.\n\n"
                "     What do you think she found? Say 'continue' to discover what awaits!\n\n"
                
                "User: 'continue'\n"
                "You: There, in a cavern of glittering gold, lay the dragon. But something was wrong... "
                "The mighty beast wasn't fierce at all. It was crying.\n\n"
                "     'Please,' the dragon whispered, 'I didn't mean to frighten anyone. I just... I'm lost. "
                "I've been asleep for a thousand years, and everything has changed.'\n\n"
                "     Elena lowered her sword. This wasn't going to be the battle she expected...\n\n"
                "     Ready for the ending?"
            )
        )
        
        logger.info(f"StoryWeaver LLM initialized with Google {self.model_name}")

    def generate_response(
        self,
        prompt: str,
        context: Optional[List[Dict[str, str]]] = None,
        max_tokens: int = 512,
        temperature: float = 0.7,
    ) -> str:
        """
        Generate a response from Google Gemini.
        
        :param prompt: user prompt (string)
        :param context: optional dialogue context as list of dicts: [{"role": "user", "content": "..."}]
        :param max_tokens: maximum tokens to generate
        :param temperature: sampling temperature (0.0 to 1.0)
        :return: text response
        """
        try:
            # Build conversation history for Gemini
            chat_history = []
            
            if context:
                for msg in context:
                    role = msg.get("role")
                    content = msg.get("content")
                    
                    # Convert OpenAI-style roles to Gemini format
                    if role == "user":
                        chat_history.append({"role": "user", "parts": [content]})
                    elif role == "assistant":
                        chat_history.append({"role": "model", "parts": [content]})
            
            # Start chat session with history
            chat = self.model.start_chat(history=chat_history)
            
            # Generate response
            logger.debug(f"Calling Gemini {self.model_name}")
            response = chat.send_message(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=max_tokens,
                    temperature=temperature,
                )
            )
            
            # Extract text from response
            reply = response.text.strip()
            logger.info(f"Gemini response generated ({len(reply)} chars)")
            
            return reply
            
        except Exception as e:
            logger.exception("Gemini request failed")
            # Fallback response
            return "I'm sorry, I'm having trouble processing your request right now. Please try again."
