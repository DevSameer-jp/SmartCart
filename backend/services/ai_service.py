"""
AI Service — uses LiteLLM for model-agnostic LLM calls.
Currently configured for Google Vertex AI (Gemini models).
Change the model anytime via the SOLVER_MODEL env var.
"""

import os
import json
from litellm import completion

MODEL = os.getenv("SOLVER_MODEL", "vertex_ai/gemini-2.0-flash")
PROJECT_ID = os.getenv("PROJECT_ID", "chatbotrnd-480812")
LOCATION = os.getenv("LOCATION", "global")


def parse_intent(user_input: str) -> dict:
    """Extract shopping category from free-text using the configured LLM."""
    response = completion(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an intent parser for a shopping assistant in Saudi Arabia. "
                    "Extract the shopping category from the user's text. "
                    "Respond ONLY with valid JSON — no markdown, no explanation:\n"
                    '{"category": "<one of: grocery|electronics|clothing|fashion|pharmacy|health|home|furniture|books|stationery|hardware|tools|appliances|supermarket|household>", '
                    '"confidence": <0.0-1.0>}'
                ),
            },
            {"role": "user", "content": user_input},
        ],
        vertex_project=PROJECT_ID,
        vertex_location=LOCATION,
        max_tokens=200,
    )
    try:
        text = response.choices[0].message.content.strip()
        # Handle possible markdown code fences
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
            text = text.strip()
        return json.loads(text)
    except Exception:
        return {"category": "grocery", "confidence": 0.5}


def generate_explanation(
    store_name: str, offer: dict, card_name: str, user_query: str
) -> str:
    """Generate a friendly explanation for the top recommendation."""
    response = completion(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful shopping assistant in Saudi Arabia. "
                    "In 2 short sentences explain why this is the best deal. "
                    "Be specific about savings. Use SAR as currency."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"User wants: {user_query}. "
                    f"Best store: {store_name}. "
                    f"Offer: {offer['description']} ({offer['value']}% {offer['offer_type']}). "
                    f"Card: {card_name}."
                ),
            },
        ],
        vertex_project=PROJECT_ID,
        vertex_location=LOCATION,
        max_tokens=150,
    )
    return response.choices[0].message.content
