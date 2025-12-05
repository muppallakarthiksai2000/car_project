# src/llm/llm_client.py
"""
Simple wrapper to call OpenAI ChatCompletion and return parsed JSON.
Requires environment variable OPENAI_API_KEY to be set.
Uses low temperature for conservative outputs and validates JSON with jsonschema.
"""

import os
import json
import openai
from typing import Any, Dict

# Optional: install jsonschema with pip if you want strict validation
try:
    import jsonschema
    JSONSCHEMA_AVAILABLE = True
except Exception:
    JSONSCHEMA_AVAILABLE = False

# small JSON schema we expect from the LLM (keeps it strict but permissive)
LLM_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "risks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "title": {"type": "string"},
                    "rationale": {"type": "string"}
                },
                "required": ["id", "title", "rationale"]
            }
        },
        "negotiation_bullets": {
            "type": "array",
            "items": {"type": "string"}
        },
        "email_template": {"type": "string"}
    },
    "required": ["summary", "risks", "negotiation_bullets", "email_template"]
}


def _get_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY not set. Export it in your environment before running.")
    return key


def call_openai_chat(prompt: str, model: str = "gpt-4o-mini", max_tokens: int = 600) -> Dict[str, Any]:
    """
    Send the prompt to OpenAI and return parsed JSON (or a safe fallback).
    - model: change to your available model (gpt-4o-mini, gpt-4, gpt-4o, etc.)
    - Returns a dict (parsed JSON) or {"raw_text": "..."} if parsing failed.
    """
    openai.api_key = _get_api_key()

    # build messages
    messages = [
        {"role": "system", "content": "You are a legal-assistant AI that writes concise, practical negotiation points for car loan/lease contracts. Output must be valid JSON according to the schema provided."},
        {"role": "user", "content": prompt}
    ]

    resp = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.2,
        n=1
    )

    # extract text
    text = resp.choices[0].message.get("content", "").strip()
    # try parse JSON
    try:
        parsed = json.loads(text)
    except Exception:
        # sometimes assistant includes stray text; attempt to find first JSON block
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                parsed = json.loads(text[start:end+1])
            except Exception:
                parsed = {"raw_text": text}
        else:
            parsed = {"raw_text": text}

    # optional: schema validation
    if JSONSCHEMA_AVAILABLE and isinstance(parsed, dict):
        try:
            jsonschema.validate(instance=parsed, schema=LLM_OUTPUT_SCHEMA)
        except Exception as e:
            # if validation fails, attach validation error but still return
            parsed["_validation_error"] = str(e)

    return parsed
