"""
state.py
Shared conversation state between agents.
Simple dataclass-like implementation to hold chat history and metadata.
"""

from typing import List, Dict


class ConversationState:
    def __init__(self):
        self.history: List[Dict[str, str]] = []  # list of messages: {"role": "user"/"assistant", "content": "..."}
        self.session_id = None

    def append_user(self, text: str):
        self.history.append({"role": "user", "content": text})

    def append_assistant(self, text: str):
        self.history.append({"role": "assistant", "content": text})

    def as_messages(self):
        """
        Return history as messages consumable by LLM Chat APIs (role/content dicts).
        """
        return [dict(m) for m in self.history]

    def clear(self):
        self.history = []

    def turn_count(self) -> int:
        # consider 1 assistant reply per 2 messages
        return sum(1 for msg in self.history if msg["role"] == "assistant")
