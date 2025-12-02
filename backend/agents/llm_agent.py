"""
llm_agent.py
Simple LLM agent using Google Gemini 2.0 Pro for cooking assistance.

Usage:
    from agents.llm_agent import LLMAgent
    agent = LLMAgent()
    reply = agent.generate_response("How do I make pancakes?", context=[...])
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
                "You are a helpful cooking assistant. Provide clear, concise, and practical "
                "cooking advice. Focus on step-by-step instructions, cooking times, temperatures, "
                "and helpful tips. Keep responses conversational and easy to follow."
            )
        )
        
        logger.info(f"LLMAgent initialized with Google {self.model_name}")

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
