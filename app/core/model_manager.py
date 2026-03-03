"""
model_manager.py
----------------
Centralized LLM orchestration. Supports Primary (Reasoning) and 
Lightweight (Classification) models. Built for swap-ability.
"""

import json
import logging
import re
from typing import Any, Dict, List, Optional
import ollama
from app.config import settings

logger = logging.getLogger(__name__)

class ModelManager:
    """
    Manages LLM calls across the platform. 
    Encapsulates Ollama calls and JSON parsing logic.
    """

    @staticmethod
    def call_primary(system: str, messages: List[Dict[str, str]], temperature: float = 0.4) -> Dict[str, Any]:
        """Call the primary reasoning model (e.g., qwen2.5)"""
        return ModelManager._call_ollama(
            model=settings.ollama_model, 
            system=system, 
            messages=messages, 
            temperature=temperature
        )

    @staticmethod
    def call_classifier(system: str, text: str) -> Dict[str, Any]:
        """Call a potentially smaller/faster model for classification tasks."""
        # For now using primary, but architected to swap to a 'qwen2.5:1.5b' or similar
        messages = [{"role": "user", "content": text}]
        return ModelManager._call_ollama(
            model=settings.ollama_model, 
            system=system, 
            messages=messages, 
            temperature=0.1 # Low temp for classification
        )

    @staticmethod
    def _call_ollama(model: str, system: str, messages: List[Dict[str, str]], temperature: float) -> Dict[str, Any]:
        full_messages = [{"role": "system", "content": system}] + messages
        try:
            resp = ollama.chat(
                model=model,
                messages=full_messages,
                format="json",
                options={"temperature": temperature},
            )
            content = resp["message"]["content"]
            
            # Robust JSON parsing
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Fallback for LLMs that occasionally wrap JSON in markdown
                content = re.sub(r"```(?:json)?", "", content, flags=re.IGNORECASE).replace("```", "")
                match = re.search(r"\{[\s\S]*\}", content)
                if match:
                    return json.loads(match.group())
                raise ValueError(f"LLM returned invalid JSON: {content[:100]}...")

        except Exception as exc:
            logger.error("LLM Call failed: %s", exc)
            return {"error": str(exc), "action": "respond", "response": "I encountered an error connecting to my brain."}

MODEL_MANAGER = ModelManager()
