"""
base_agent.py
-------------
Shared LLM utility used by all AI agents.
Uses Ollama format="json" for reliable structured output.
"""

import json
import logging
import re
import uuid

import ollama

from app.config import settings

logger = logging.getLogger(__name__)


def call_llm_json(prompt: str, system: str = "") -> dict:
    """
    Call Ollama with JSON mode and return a parsed dict.
    Falls back to regex extraction if the JSON is wrapped in markdown.
    Raises RuntimeError on Ollama connectivity failure.
    """
    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    try:
        resp = ollama.chat(
            model=settings.ollama_model,
            messages=messages,
            format="json",
            options={"temperature": 0.3},
        )
        content: str = resp["message"]["content"]
    except Exception as exc:
        logger.error("Ollama call failed: %s", exc)
        raise RuntimeError(f"Ollama LLM call failed: {exc}") from exc

    # Try direct JSON parse (format="json" should give clean output)
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Strip markdown fences and retry
    content = re.sub(r"```(?:json)?\s*", "", content, flags=re.IGNORECASE)
    content = content.replace("```", "")
    match = re.search(r"\{[\s\S]*\}", content)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    logger.warning("Could not parse JSON from LLM — returning raw_response")
    return {"raw_response": content.strip()}


def new_job_id() -> str:
    return str(uuid.uuid4())[:8]
