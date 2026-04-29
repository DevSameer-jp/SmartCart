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
CURRENCY = os.getenv("CURRENCY", "SAR")

# ─── Intent Parsing ──────────────────────────────────────────────────────────

INTENT_SYSTEM_PROMPT = """
Extract shopping intent from the user message. Respond ONLY with a JSON object — no preamble, no markdown.

Required fields:
{
  "category": "grocery|electronics|clothing|pharmacy|health|food|cafe|cinema|salon|fuel|hotel|dental|dermatology|general",
  "mode": "merchant-finding|card-usage|benefit-finding|comparison|distance",
  "in_store": false,
  "store_name": null,
  "max_distance_km": null,
  "open_now": false,
  "open_after_hour": null,
  "open_on_day": null,
  "min_discount_pct": null,
  "exclude_items": [],
  "comparison_stores": [],
  "prefer_cashback": false,
  "prefer_convenience": false,
  "budget": null,
  "needs_clarification": false
}

Rules:
- mode = "card-usage" when user says they are at/inside a store right now
- mode = "comparison" when user names 2+ specific stores to compare
- in_store = true when user is physically present at a store
- open_after_hour = integer (24h) e.g. "after 9 pm" = 21
- open_on_day = integer 0-6 (0=Monday) e.g. "Saturday" = 5
- min_discount_pct = number e.g. "25% or more" = 25
- exclude_items = list e.g. "not buffet" = ["buffet"]
- needs_clarification = true ONLY when category cannot be determined at all (e.g. "I want to go shopping")
"""

DEFAULT_INTENT = {
    'category': 'grocery', 'mode': 'merchant-finding',
    'in_store': False, 'store_name': None,
    'needs_clarification': False, 'comparison_stores': [],
    'exclude_items': [], 'prefer_cashback': False,
    'prefer_convenience': False, 'open_now': False,
    'max_distance_km': None, 'open_after_hour': None,
    'open_on_day': None, 'min_discount_pct': None, 'budget': None
}


def parse_intent(user_input: str) -> dict:
    """Extract structured shopping intent from free-text using the configured LLM."""
    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": INTENT_SYSTEM_PROMPT},
            {"role": "user", "content": user_input},
        ],
        vertex_project=PROJECT_ID,
        vertex_location=LOCATION,
        max_tokens=300,
    )
    try:
        text = response.choices[0].message.content.strip()
        # Handle possible markdown code fences
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
            text = text.strip()
        parsed = json.loads(text)
        # Merge with defaults so missing keys are filled
        result = {**DEFAULT_INTENT, **parsed}
        return result
    except Exception:
        return dict(DEFAULT_INTENT)


# ─── Explanation Generation ──────────────────────────────────────────────────

def generate_explanation(mode: str, top: dict, backup: dict = None,
                          intent: dict = None, currency: str = None) -> str:
    """Generate a concise explanation for the top recommendation."""
    currency = currency or CURRENCY

    context_parts = [
        f"Mode: {mode}",
        f"Best store: {top['store'].name}",
        f"Offer: {top['best_offer'].description} ({top['best_offer'].value}% {top['best_offer'].offer_type})",
        f"Card: {top['card'].name}",
        f"Distance: {top.get('distance_km', 'unknown')} km",
        f"Estimated saving: {currency} {top.get('estimated_saving_pkr', 'N/A')}",
    ]

    if backup:
        context_parts.append(
            f"Backup option: {backup['store'].name} — {backup.get('distance_km', '?')} km away"
        )
    if intent:
        if intent.get('prefer_convenience'):
            context_parts.append("User prefers convenience over maximum savings.")
        if intent.get('prefer_cashback'):
            context_parts.append("User specifically wants cashback.")
        if top.get('is_fallback'):
            context_parts.append("Note: exact match not found; this is the best available alternative.")

    system = (
        f"You are a concise shopping assistant. Currency is {currency}. In exactly 2 sentences: "
        "1. Explain why the top option is best for this user right now — be specific about the saving. "
        "2. Mention the backup option only if provided, and explain when to pick it instead. "
        "Do not start with 'I'. Do not use filler phrases."
    )

    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": '\n'.join(context_parts)},
        ],
        vertex_project=PROJECT_ID,
        vertex_location=LOCATION,
        max_tokens=150,
    )
    return response.choices[0].message.content
