# SmartCart — Scenarios Implementation Plan
### Based on: Personalized_Recommendation_System.xlsx (42 Scenarios)

> **Context:** Your base SmartCart project (FastAPI + SQLite + React + Claude) is already built.
> This document covers only what needs to be **added or changed** to support all 42 scenarios.
> Currency: **PKR** (configurable). DB: **unchanged SQLite + SQLAlchemy**.
> Code detail: **full code for new files, pseudocode for edits to existing files**.

---

## Confirmed Decisions

| Decision | Choice |
|----------|--------|
| Location | GPS preferred, manual area fallback |
| Estimated savings | Yes — calculate in PKR for top result only |
| Time/day filters | Yes — include in v1 |
| Backup card | Only when primary card has no active offer |
| Alternative store | Only when no offer at current store |
| Currency | PKR (configurable via `.env`) |
| DB setup | No changes to existing schema |

---

## What the 42 Scenarios Require — Summary

The scenarios span **6 question categories**, each needing specific logic:

| Category | Description | Example Scenarios |
|----------|-------------|-------------------|
| **Merchant-finding** | Recommend best store for a category + distance | PRSS-01, 02, 05–09 |
| **Benefit-finding** | Find highest cashback / discount / points | PRSS-04, 12, 13 |
| **Card-usage** | User is at a store — which card to use | PRSS-10, 11, USC-03–06 |
| **Comparison** | Compare 2–3 named stores or cards head-to-head | PRSS-14, 15, PRSC-06, 10 |
| **Distance** | Factor distance + convenience trade-off | PRSS-03, 16, 17, 18 |
| **Fallback** | No offer / no match — graceful degradation | USC-02, USC-04, USC-05 |

---

## Phase A — Database Additions

> These are **new columns only** — no existing columns are changed. Run `ALTER TABLE` statements or update `models.py` and re-run `Base.metadata.create_all()` after dropping old tables.

### A1. Add to `stores` table

```python
# In models.py — add these fields to the Store class

latitude     = Column(Float, nullable=True)
longitude    = Column(Float, nullable=True)
opening_hour = Column(Integer, nullable=True)   # 24h e.g. 9 = 9:00 AM
closing_hour = Column(Integer, nullable=True)   # 24h e.g. 23 = 11:00 PM
open_days    = Column(String, nullable=True)    # comma-separated e.g. "0,1,2,3,4,5,6"
sub_category = Column(String, nullable=True)    # e.g. "dental,dermatology,salon"
```

**Why each field is needed:**

- `latitude` / `longitude` → live GPS distance calculation (Haversine)
- `opening_hour` / `closing_hour` → "open after 9pm" and "open on Saturday" filters (PRSC-14, PRSC-16)
- `open_days` → day-of-week filtering (0=Monday … 6=Sunday)
- `sub_category` → fine-grained category matching ("dental clinic" vs generic "health")

### A2. Add to `offers` table

```python
# In models.py — add these fields to the Offer class

excluded_items   = Column(String, nullable=True)   # e.g. "buffet,set_menu"
valid_days       = Column(String, nullable=True)    # e.g. "5,6" = Friday + Saturday only
valid_time_start = Column(Integer, nullable=True)   # hour e.g. 18
valid_time_end   = Column(Integer, nullable=True)   # hour e.g. 23
```

**Why each field is needed:**

- `excluded_items` → PRSC-19: "only show offers where buffet is not excluded"
- `valid_days` / `valid_time_start` / `valid_time_end` → offers active only on specific days or times (PRSC-14, PRSC-16)

### A3. Update `seed.py`

Populate the new fields for all existing stores. Use realistic coordinates for your target city. Placeholders are fine for development.

```python
# Example additions to your existing seed stores

Store(
    name='FreshMart',
    category='grocery,supermarket',
    location='Multiple branches',
    logo_emoji='🛒',
    latitude=31.5204,        # add
    longitude=74.3587,       # add
    opening_hour=8,          # add
    closing_hour=24,         # add
    open_days='0,1,2,3,4,5,6',  # add
    sub_category=''          # add (empty if not applicable)
)

# Example additions to your existing seed offers

Offer(
    store_id=1, card_id=1,
    offer_type='cashback', value=10, min_spend=2000,
    description='10% cashback on groceries',
    valid_until='2025-12-31',
    excluded_items='',            # add
    valid_days='0,1,2,3,4,5,6',  # add (all days)
    valid_time_start=None,        # add
    valid_time_end=None           # add
)
```

### A4. Add `CURRENCY` to `.env`

```env
CURRENCY=PKR
```

Read it wherever you format money:

```python
CURRENCY = os.getenv('CURRENCY', 'PKR')
```

---

## Phase B — New File: `services/location_service.py`

> **Create this file from scratch.** No existing files are changed in this phase.

```python
import math
from datetime import datetime


CATEGORY_AVG_SPEND_PKR = {
    "grocery":     5000,
    "electronics": 25000,
    "clothing":    6000,
    "pharmacy":    2000,
    "cafe":        1200,
    "food":        3000,
    "cinema":      2000,
    "salon":       4000,
    "hotel":       15000,
    "fuel":        3000,
    "dental":      8000,
    "dermatology": 7000,
    "general":     4000,
}


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Returns straight-line distance in km between two GPS coordinates."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def is_store_open(store, at_time: datetime = None) -> bool:
    """Returns True if the store is currently open."""
    if not store.open_days or store.opening_hour is None or store.closing_hour is None:
        return True  # no data — assume open

    now = at_time or datetime.now()
    weekday = now.weekday()  # 0=Monday, 6=Sunday
    hour = now.hour

    open_days = [int(d) for d in store.open_days.split(',') if d.strip()]
    if weekday not in open_days:
        return False

    return store.opening_hour <= hour < store.closing_hour


def is_offer_active(offer, at_time: datetime = None) -> bool:
    """Returns True if the offer is active right now (day + time window)."""
    now = at_time or datetime.now()
    weekday = now.weekday()
    hour = now.hour

    if offer.valid_days:
        valid_days = [int(d) for d in offer.valid_days.split(',') if d.strip()]
        if weekday not in valid_days:
            return False

    if offer.valid_time_start is not None and offer.valid_time_end is not None:
        if not (offer.valid_time_start <= hour < offer.valid_time_end):
            return False

    return True


def estimate_saving(offer, category: str, spend: float = None) -> float:
    """
    Returns estimated saving in PKR for a given offer.
    Uses provided spend amount, or falls back to category average.
    """
    effective_spend = spend or CATEGORY_AVG_SPEND_PKR.get(category, 3000)
    effective_spend = max(effective_spend, offer.min_spend or 0)

    if offer.offer_type in ('cashback', 'discount'):
        return round((offer.value / 100) * effective_spend, 2)
    elif offer.offer_type == 'points':
        POINTS_MULTIPLIER = 0.5
        return round((offer.value * POINTS_MULTIPLIER / 100) * effective_spend, 2)
    return 0.0


def attach_distance(store, user_lat: float, user_lng: float):
    """Returns distance in km if both store and user coordinates are available."""
    if user_lat and user_lng and store.latitude and store.longitude:
        return haversine_distance(user_lat, user_lng, store.latitude, store.longitude)
    return None
```

---

## Phase C — Update `schemas.py`

> Edit existing file. Add new fields to both request and response models.

### C1. `RecommendRequest` — add location + filter fields

```python
# Add to existing RecommendRequest

user_lat:          float | None = None    # GPS latitude from browser
user_lng:          float | None = None    # GPS longitude from browser
user_area:         str | None   = None    # manual fallback e.g. "Gulberg, Lahore"
estimated_spend:   float | None = None    # user's expected spend in PKR
max_distance_km:   float | None = None    # e.g. 5.0 for "within 5 km"
```

### C2. `RecommendResponse` — add new output fields

```python
# Add to existing RecommendResponse

distance_km:              float | None = None
is_open:                  bool  | None = None
estimated_saving_pkr:     float | None = None   # top result only
is_fallback:              bool         = False
fallback_note:            str   | None = None
backup_store_name:        str   | None = None   # nearby alternative (only if no offer at current store)
backup_store_logo:        str   | None = None
backup_store_distance_km: float | None = None
backup_card_name:         str   | None = None   # backup card (only if no offer at current store)
backup_card_color:        str   | None = None
backup_offer_description: str   | None = None
```

---

## Phase D — Update `services/ai_service.py`

> Edit existing file. Replace `parse_intent()` with the expanded version below. Update `generate_explanation()` as shown.

### D1. Replace `parse_intent()`

```python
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

def parse_intent(user_input: str) -> dict:
    response = client.messages.create(
        model='claude-sonnet-4-20250514',
        max_tokens=300,
        system=INTENT_SYSTEM_PROMPT,
        messages=[{'role': 'user', 'content': user_input}]
    )
    try:
        return json.loads(response.content[0].text)
    except Exception:
        return {
            'category': 'grocery', 'mode': 'merchant-finding',
            'in_store': False, 'store_name': None,
            'needs_clarification': False, 'comparison_stores': [],
            'exclude_items': [], 'prefer_cashback': False,
            'prefer_convenience': False, 'open_now': False,
            'max_distance_km': None, 'open_after_hour': None,
            'open_on_day': None, 'min_discount_pct': None, 'budget': None
        }
```

### D2. Replace `generate_explanation()`

```python
def generate_explanation(mode: str, top: dict, backup: dict = None,
                          intent: dict = None, currency: str = 'PKR') -> str:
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
        "You are a concise shopping assistant. In exactly 2 sentences: "
        "1. Explain why the top option is best for this user right now — be specific about the saving. "
        "2. Mention the backup option only if provided, and explain when to pick it instead. "
        "Do not start with 'I'. Do not use filler phrases."
    )

    response = client.messages.create(
        model='claude-sonnet-4-20250514',
        max_tokens=150,
        system=system,
        messages=[{'role': 'user', 'content': '\n'.join(context_parts)}]
    )
    return response.content[0].text
```

---

## Phase E — Update `services/recommendation.py`

> Edit existing file. Upgrade `get_recommendations()` and add two new helper functions.

### E1. Upgrade `get_recommendations()`

```python
# Pseudocode — edit the existing function signature and body

def get_recommendations(
    db, category, user_id=1,
    user_lat=None, user_lng=None,
    max_distance_km=None,
    open_now=False,
    open_after_hour=None,
    open_on_day=None,
    min_discount_pct=None,
    exclude_items=None,
    estimated_spend=None
):
    # 1. Get user card IDs (unchanged)

    # 2. Match stores by category OR sub_category
    #    Change: also check store.sub_category field
    #    matching = [s for s in all_stores if
    #                category.lower() in s.category.lower() or
    #                category.lower() in (s.sub_category or '').lower()]

    # 3. For each matching store:
    #    a. Calculate distance via attach_distance(store, user_lat, user_lng)
    #    b. Skip if distance > max_distance_km (when provided)
    #    c. Skip if open_now=True and is_store_open(store) is False
    #    d. Skip if open_after_hour provided and store.closing_hour <= open_after_hour
    #    e. Skip if open_on_day provided and that day is not in store.open_days

    # 4. Filter offers for each store:
    #    a. Only user's cards (unchanged)
    #    b. Skip if is_offer_active(offer) is False
    #    c. Skip if offer.value < min_discount_pct (when provided)
    #    d. Skip if any item in exclude_items found in offer.excluded_items

    # 5. Score and pick best offer per store (unchanged logic)

    # 6. Attach to each result dict:
    #    - 'distance_km': result of attach_distance()
    #    - 'is_open': result of is_store_open()
    #    (estimated_saving_pkr is attached AFTER sort, to top result only — see step 8)

    # 7. Sort by score descending (unchanged)

    # 8. After sort: attach estimated_saving_pkr to results[0] only
    #    if results:
    #        results[0]['estimated_saving_pkr'] = estimate_saving(
    #            results[0]['best_offer'], category, estimated_spend
    #        )

    return results
```

### E2. Add `get_best_card_for_store()` — for in-store mode

```python
# New helper — add below get_recommendations()

def get_best_card_for_store(db, store_id: int, user_id: int = 1):
    """
    Returns the best card + offer for a specific store.
    Used when user says they are physically at a store.
    Returns (best_offer, best_card) or (None, None) if no active offer found.
    """
    user_card_ids = [uc.card_id for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()]
    offers = db.query(Offer).filter(
        Offer.store_id == store_id,
        Offer.card_id.in_(user_card_ids)
    ).all()
    active_offers = [o for o in offers if is_offer_active(o)]

    if not active_offers:
        return None, None

    best = max(active_offers, key=score_offer)
    card = db.query(Card).filter(Card.id == best.card_id).first()
    return best, card
```

### E3. Add `get_fallback_card()` — for no-offer in-store scenario

```python
# New helper — add below get_best_card_for_store()

def get_fallback_card(db, user_id: int = 1):
    """
    Returns the user's card with best general cashback rate.
    Used when there is no store-specific offer (USC-04, USC-05).
    Proxy: card with highest average cashback value across all stores.
    """
    user_card_ids = [uc.card_id for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()]
    best_card_id = None
    best_avg = -1
    for card_id in user_card_ids:
        offers = db.query(Offer).filter(
            Offer.card_id == card_id,
            Offer.offer_type == 'cashback'
        ).all()
        if offers:
            avg = sum(o.value for o in offers) / len(offers)
            if avg > best_avg:
                best_avg = avg
                best_card_id = card_id
    if best_card_id:
        return db.query(Card).filter(Card.id == best_card_id).first()
    return None
```

### E4. Add `get_nearby_alternative()` — for no-offer in-store scenario

```python
# New helper — add below get_fallback_card()

def get_nearby_alternative(db, category: str, user_id: int,
                            user_lat: float, user_lng: float,
                            exclude_store_id: int):
    """
    Finds a nearby alternative store with an actual offer.
    Used when the user is at a store with no offer (USC-04).
    """
    ranked = get_recommendations(
        db, category, user_id,
        user_lat=user_lat, user_lng=user_lng
    )
    # Return first result that is not the store the user is currently at
    for r in ranked:
        if r['store'].id != exclude_store_id:
            return r
    return None
```

---

## Phase F — Update `routers/recommend.py`

> Edit existing file. Replace the single `recommend()` function body with a dispatcher + four handlers. Keep the route decorator.

### F1. Intent dispatch — replace the body of `recommend()`

```python
# Pseudocode — replace existing function body

intent = parse_intent(req.query)

if intent.get('needs_clarification'):
    return [clarification_response()]

elif intent.get('in_store') and intent.get('store_name'):
    return handle_in_store(req, intent, db)

elif intent.get('mode') == 'comparison' and intent.get('comparison_stores'):
    return handle_comparison(req, intent, db)

else:
    return handle_merchant_finding(req, intent, db)
```

### F2. `handle_merchant_finding()` — standard flow

```python
# Pseudocode

def handle_merchant_finding(req, intent, db):
    ranked = get_recommendations(
        db, intent['category'], req.user_id,
        user_lat=req.user_lat, user_lng=req.user_lng,
        max_distance_km=intent.get('max_distance_km'),
        open_now=intent.get('open_now', False),
        open_after_hour=intent.get('open_after_hour'),
        open_on_day=intent.get('open_on_day'),
        min_discount_pct=intent.get('min_discount_pct'),
        exclude_items=intent.get('exclude_items', []),
        estimated_spend=req.estimated_spend or intent.get('budget')
    )

    if not ranked:
        return handle_no_match_fallback(req, intent, db)

    top = ranked[0]
    backup = ranked[1] if len(ranked) > 1 else None

    # If user prefers convenience, backup = nearest store (not second-highest score)
    if intent.get('prefer_convenience') and len(ranked) > 1:
        backup = min(ranked[1:], key=lambda r: r.get('distance_km') or 999)

    explanation = generate_explanation('merchant-finding', top, backup, intent)
    return build_response_list(top, backup, explanation)
```

### F3. `handle_in_store()` — user is physically at a store

```python
# Pseudocode — covers PRSS-10, PRSS-11, USC-03 to USC-06

def handle_in_store(req, intent, db):
    store_name = intent.get('store_name', '')
    store = db.query(Store).filter(Store.name.ilike(f'%{store_name}%')).first()

    if not store:
        return [clarification_response(note=f"'{store_name}' is not in our database yet.")]

    best_offer, best_card = get_best_card_for_store(db, store.id, req.user_id)

    if not best_offer:
        # No offer — USC-04 / USC-05
        fallback_card = get_fallback_card(db, req.user_id)
        nearby_alt = get_nearby_alternative(
            db, intent['category'], req.user_id,
            req.user_lat, req.user_lng, exclude_store_id=store.id
        )
        return [RecommendResponse(
            store_name=store.name,
            store_logo=store.logo_emoji or '',
            store_location=store.location or '',
            offer_description='No active offer found for your cards at this store.',
            offer_type='none', offer_value=0, min_spend=0,
            card_name=fallback_card.name if fallback_card else 'Use any card',
            card_color=fallback_card.color_hex if fallback_card else '888888',
            score=0,
            is_fallback=True,
            fallback_note='No store-specific offer. Using your best general cashback card.',
            backup_store_name=nearby_alt['store'].name if nearby_alt else None,
            backup_store_logo=nearby_alt['store'].logo_emoji if nearby_alt else None,
            backup_store_distance_km=nearby_alt.get('distance_km') if nearby_alt else None,
        )]

    # Offer found — USC-03 / USC-06 — best card only, no backup card
    saving = estimate_saving(best_offer, intent['category'],
                             req.estimated_spend or intent.get('budget'))
    explanation = generate_explanation(
        'card-usage',
        {'store': store, 'best_offer': best_offer, 'card': best_card, 'estimated_saving_pkr': saving},
        intent=intent
    )
    return [RecommendResponse(
        store_name=store.name, store_logo=store.logo_emoji or '',
        store_location=store.location or '',
        offer_description=best_offer.description,
        offer_type=best_offer.offer_type,
        offer_value=best_offer.value,
        min_spend=best_offer.min_spend or 0,
        card_name=best_card.name,
        card_color=best_card.color_hex or '1A56DB',
        score=score_offer(best_offer),
        estimated_saving_pkr=saving,
        explanation=explanation
    )]
```

### F4. `handle_comparison()` — named store head-to-head

```python
# Pseudocode — covers PRSS-14, PRSS-15, PRSC-04, PRSC-06, PRSC-10, PRSC-13

def handle_comparison(req, intent, db):
    store_names = intent.get('comparison_stores', [])
    results = []

    for name in store_names:
        store = db.query(Store).filter(Store.name.ilike(f'%{name}%')).first()
        if not store:
            continue
        best_offer, best_card = get_best_card_for_store(db, store.id, req.user_id)
        if not best_offer:
            continue
        distance = attach_distance(store, req.user_lat, req.user_lng)
        saving = estimate_saving(
            best_offer, intent['category'],
            req.estimated_spend or intent.get('budget')
        )
        results.append({
            'store': store, 'best_offer': best_offer, 'card': best_card,
            'score': score_offer(best_offer),
            'distance_km': distance, 'estimated_saving_pkr': saving
        })

    if not results:
        return handle_no_match_fallback(req, intent, db)

    results.sort(key=lambda x: x['score'], reverse=True)
    winner = results[0]
    runner_up = results[1] if len(results) > 1 else None

    explanation = generate_explanation('comparison', winner, runner_up, intent)
    return build_response_list(winner, runner_up, explanation)
```

### F5. `handle_no_match_fallback()` — graceful degradation

```python
# Pseudocode — covers USC-02

def handle_no_match_fallback(req, intent, db):
    # Step 1: relax min_discount_pct only — keep distance/time filters
    relaxed = get_recommendations(
        db, intent['category'], req.user_id,
        user_lat=req.user_lat, user_lng=req.user_lng,
        max_distance_km=intent.get('max_distance_km'),
        open_now=intent.get('open_now', False)
        # min_discount_pct intentionally omitted
    )

    if relaxed:
        top = relaxed[0]
        note = f"No {intent.get('min_discount_pct')}%+ match found. Best available option:"
        explanation = generate_explanation('merchant-finding', top, intent=intent)
        response = build_response_list(top, relaxed[1] if len(relaxed) > 1 else None, explanation)
        response[0].is_fallback = True
        response[0].fallback_note = note
        return response

    # Step 2: relax distance and time too
    fully_relaxed = get_recommendations(db, intent['category'], req.user_id)
    if fully_relaxed:
        explanation = generate_explanation('merchant-finding', fully_relaxed[0], intent=intent)
        response = build_response_list(fully_relaxed[0], None, explanation)
        response[0].is_fallback = True
        response[0].fallback_note = 'Nothing matched your filters. Best option overall:'
        return response

    return []
```

### F6. `clarification_response()` — ambiguous query

```python
# Pseudocode — covers PRSS-06 (vague "I want to go shopping")

def clarification_response(note: str = 'Please tell me what you want to shop for.'):
    return RecommendResponse(
        store_name='', store_logo='', store_location='',
        offer_description=note,
        offer_type='none', offer_value=0, min_spend=0,
        card_name='', card_color='', score=0,
        explanation='What kind of shopping? Grocery, Fashion, Electronics, Beauty, Pharmacy, Food, or something else?',
        is_fallback=True,
        fallback_note='clarification_needed'
    )
```

### F7. `build_response_list()` — shared response builder

```python
# Pseudocode — helper to reduce repetition across handlers

def build_response_list(top: dict, backup: dict, explanation: str) -> list:
    response = []

    response.append(RecommendResponse(
        store_name=top['store'].name,
        store_logo=top['store'].logo_emoji or '',
        store_location=top['store'].location or '',
        offer_description=top['best_offer'].description,
        offer_type=top['best_offer'].offer_type,
        offer_value=top['best_offer'].value,
        min_spend=top['best_offer'].min_spend or 0,
        card_name=top['card'].name,
        card_color=top['card'].color_hex or '1A56DB',
        score=top['score'],
        distance_km=top.get('distance_km'),
        is_open=top.get('is_open'),
        estimated_saving_pkr=top.get('estimated_saving_pkr'),
        explanation=explanation
    ))

    if backup:
        response.append(RecommendResponse(
            store_name=backup['store'].name,
            store_logo=backup['store'].logo_emoji or '',
            store_location=backup['store'].location or '',
            offer_description=backup['best_offer'].description,
            offer_type=backup['best_offer'].offer_type,
            offer_value=backup['best_offer'].value,
            min_spend=backup['best_offer'].min_spend or 0,
            card_name=backup['card'].name,
            card_color=backup['card'].color_hex or '1A56DB',
            score=backup['score'],
            distance_km=backup.get('distance_km'),
            is_open=backup.get('is_open'),
        ))

    return response
```

---

## Phase G — Frontend Updates (`src/`)

### G1. Send GPS + new fields — edit `services/api.js`

```javascript
// Pseudocode — edit existing getRecommendations()

export const getRecommendations = async (query, estimatedSpend = null) => {
    let user_lat = null, user_lng = null;

    try {
        const pos = await new Promise((res, rej) =>
            navigator.geolocation.getCurrentPosition(res, rej, { timeout: 4000 })
        );
        user_lat = pos.coords.latitude;
        user_lng = pos.coords.longitude;
    } catch {
        // GPS unavailable — backend skips distance sorting
    }

    return api.post('/recommend', {
        query, user_lat, user_lng,
        estimated_spend: estimatedSpend
    }).then(r => r.data);
};
```

### G2. Add new display elements — edit `StoreCard.jsx`

```jsx
{/* Distance badge */}
{result.distance_km && (
    <span className="distance">📍 {result.distance_km} km away</span>
)}

{/* Open now indicator */}
{result.is_open !== null && result.is_open !== undefined && (
    <span className={result.is_open ? 'badge-open' : 'badge-closed'}>
        {result.is_open ? '🟢 Open now' : '🔴 Closed'}
    </span>
)}

{/* Estimated saving — top card only */}
{result.estimated_saving_pkr > 0 && (
    <div className="saving-badge">
        💰 Estimated saving: PKR {result.estimated_saving_pkr.toLocaleString()}
    </div>
)}

{/* Fallback warning */}
{result.is_fallback && result.fallback_note !== 'clarification_needed' && (
    <div className="fallback-note">⚠️ {result.fallback_note}</div>
)}

{/* Clarification prompt — when query was too vague */}
{result.fallback_note === 'clarification_needed' && (
    <div className="clarification-prompt">
        🛍️ What kind of shopping?
        {['Grocery', 'Fashion', 'Electronics', 'Pharmacy', 'Food', 'Beauty'].map(cat => (
            <button key={cat} onClick={() => onSearch(cat)}>{cat}</button>
        ))}
    </div>
)}

{/* Nearby alternative — shown only when no offer at current store */}
{result.backup_store_name && (
    <div className="nearby-alt">
        <strong>Nearby alternative with offers:</strong>{' '}
        {result.backup_store_logo} {result.backup_store_name}
        {result.backup_store_distance_km && ` · ${result.backup_store_distance_km} km`}
    </div>
)}
```

### G3. Pass `onSearch` prop to `StoreCard` — edit `App.jsx`

```jsx
// Pseudocode — edit existing results.map()

{results.map((r, i) => (
    <StoreCard key={i} result={r} isTop={i === 0} onSearch={handleSearch} />
))}
```

---

## Scenario Coverage Checklist

| ID | Scenario | Handler | Phase |
|----|----------|---------|-------|
| PRSS-01 | Grocery today, not too far | `handle_merchant_finding` + distance | B, F2 |
| PRSS-02 | Monthly grocery run, best store | `handle_merchant_finding` | F2 |
| PRSS-03 | Best pharmacy nearby | `handle_merchant_finding` + distance | B, F2 |
| PRSS-04 | Best cashback today | `handle_merchant_finding` + `prefer_cashback` | C, F2 |
| PRSS-05 | Nearest useful grocery | `handle_merchant_finding` + `prefer_convenience` | C, F2 |
| PRSS-06 | Vague "I want to go shopping" | `clarification_response` | F6 |
| PRSS-07 | Best store for clothes | `handle_merchant_finding` | F2 |
| PRSS-08 | Best store for electronics | `handle_merchant_finding` | F2 |
| PRSS-09 | Best store for makeup | `handle_merchant_finding` | F2 |
| PRSS-10 | At Carrefour, which card | `handle_in_store` + offer found | F3 |
| PRSS-11 | At checkout, quick card | `handle_in_store` + offer found | F3 |
| PRSS-12 | Highest savings for groceries | `handle_merchant_finding` + estimated saving | E, F2 |
| PRSS-13 | Card benefit + loyalty points | `handle_merchant_finding` | F2 |
| PRSS-14 | Carrefour vs Panda | `handle_comparison` | F4 |
| PRSS-15 | What if I use another card | `handle_comparison` (card-level) | F4 |
| PRSS-16 | Save money + convenient | `handle_merchant_finding` + convenience backup | F2 |
| PRSS-17 | Worth going farther | `handle_merchant_finding` + distance backup | B, F2 |
| PRSS-18 | Best cafe nearby | `handle_merchant_finding` + distance | B, F2 |
| PRSC-01 | After-work grocery stop | `handle_merchant_finding` + distance | B, F2 |
| PRSC-02 | Big family grocery run | `handle_merchant_finding` + estimated spend | E, F2 |
| PRSC-03 | At Jarir buying tablet, card | `handle_in_store` | F3 |
| PRSC-04 | VOX vs muvi family movie | `handle_comparison` | F4 |
| PRSC-05 | Quick coffee/snack, best value | `handle_merchant_finding` + `prefer_convenience` | F2 |
| PRSC-06 | Carrefour vs Danube vs Tamimi | `handle_comparison` (3-way) | F4 |
| PRSC-07 | Best nearby + show better if close | `handle_merchant_finding` + 2-result display | F2 |
| PRSC-08 | Phone purchase, real offer | `handle_merchant_finding` | F2 |
| PRSC-09 | Tired, low-effort smart option | `handle_merchant_finding` + `prefer_convenience` | C, F2 |
| PRSC-10 | Samsung at Jarir or eXtra | `handle_comparison` | F4 |
| PRSC-11 | Near Dallah, pharmacy stop | `handle_merchant_finding` + distance | B, F2 |
| PRSC-12 | Restaurants ≥25% off near Olaya | `handle_merchant_finding` + `min_discount_pct` | A, E |
| PRSC-13 | Best card at coffee shops | `handle_comparison` (card-level) | F4 |
| PRSC-14 | Restaurants open after 9pm | `handle_merchant_finding` + `open_after_hour` | A, B, C |
| PRSC-15 | Dinner budget PKR 150 for 2 | `handle_merchant_finding` + `budget` | E, F2 |
| PRSC-16 | Dental/derma, open Saturday | `handle_merchant_finding` + `open_on_day` + `sub_category` | A, B, C |
| PRSC-17 | Route stops city A to city B | ⏳ **Deferred — requires Maps API route geometry** | Future |
| PRSC-18 | Ranked top salons/spas | `handle_merchant_finding` + ranked list display | F2 |
| PRSC-19 | Weekend discounts, no buffet | `handle_merchant_finding` + `exclude_items` | A, C |
| USC-01 | Exact match found | `handle_merchant_finding` standard path | F2 |
| USC-02 | Exact match not found, fallback | `handle_no_match_fallback` | F5 |
| USC-03 | At Adidas, offer found | `handle_in_store` + offer found | F3 |
| USC-04 | At Adidas, no offer, nearby alt | `handle_in_store` + no-offer path | F3 |
| USC-05 | At Adidas, weak fallback benefit | `handle_in_store` + `get_fallback_card` | F3, E3 |
| USC-06 | At Adidas, immediate-value card | `handle_in_store` + offer found | F3 |

---

## Build Order

| Step | What to do | Phase |
|------|-----------|-------|
| 1 | Add columns to `models.py`, update `seed.py`, re-seed DB | A |
| 2 | Create `services/location_service.py` from scratch | B |
| 3 | Add new fields to `schemas.py` | C |
| 4 | Replace `parse_intent()` and `generate_explanation()` in `ai_service.py` | D |
| 5 | Add 3 helpers to `recommendation.py`, upgrade `get_recommendations()` | E |
| 6 | Replace `recommend()` body in `routers/recommend.py` with dispatcher + 5 handlers | F |
| 7 | Update `api.js`, `StoreCard.jsx`, `App.jsx` | G |
| 8 | Test in order: merchant-finding → in-store → comparison → fallback → clarification | — |

---

*SmartCart Scenarios Plan — v1.0 | 2025*
