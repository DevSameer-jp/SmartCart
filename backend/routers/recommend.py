"""
POST /recommend — Main recommendation endpoint with intent-based dispatch.
"""

import os
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Store
from services.recommendation import (
    get_recommendations, get_best_card_for_store,
    get_fallback_card, get_nearby_alternative, score_offer
)
from services.ai_service import parse_intent, generate_explanation
from services.location_service import attach_distance, estimate_saving
from schemas import RecommendRequest, RecommendResponse

CURRENCY = os.getenv("CURRENCY", "SAR")

router = APIRouter()


# ─── Helpers ──────────────────────────────────────────────────────────────────

def clarification_response(note: str = 'Please tell me what you want to shop for.'):
    """Return a response asking user to clarify their query."""
    return RecommendResponse(
        store_name='', store_logo='', store_location='',
        offer_description=note,
        offer_type='none', offer_value=0, min_spend=0,
        card_name='', card_color='', score=0,
        explanation='What kind of shopping? Grocery, Fashion, Electronics, Beauty, Pharmacy, Food, or something else?',
        is_fallback=True,
        fallback_note='clarification_needed'
    )


def build_response_list(top: dict, backup: dict, explanation: str) -> list:
    """Shared response builder to reduce repetition across handlers."""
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


# ─── Handlers ─────────────────────────────────────────────────────────────────

def handle_merchant_finding(req: RecommendRequest, intent: dict, db: Session):
    """Standard ranked merchant-finding flow with all filters."""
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

    # If user prefers convenience, backup = nearest store
    if intent.get('prefer_convenience') and len(ranked) > 1:
        backup = min(ranked[1:], key=lambda r: r.get('distance_km') or 999)

    explanation = generate_explanation('merchant-finding', top, backup, intent, CURRENCY)
    return build_response_list(top, backup, explanation)


def handle_in_store(req: RecommendRequest, intent: dict, db: Session):
    """User is physically at a store — find best card or fallback."""
    store_name = intent.get('store_name', '')
    store = db.query(Store).filter(Store.name.ilike(f'%{store_name}%')).first()

    if not store:
        return [clarification_response(note=f"'{store_name}' is not in our database yet.")]

    best_offer, best_card = get_best_card_for_store(db, store.id, req.user_id)

    if not best_offer:
        # No offer — fallback card + nearby alternative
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

    # Offer found — return best card
    saving = estimate_saving(best_offer, intent['category'],
                             req.estimated_spend or intent.get('budget'))
    explanation = generate_explanation(
        'card-usage',
        {'store': store, 'best_offer': best_offer, 'card': best_card,
         'estimated_saving_pkr': saving, 'score': score_offer(best_offer)},
        intent=intent, currency=CURRENCY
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


def handle_comparison(req: RecommendRequest, intent: dict, db: Session):
    """Head-to-head comparison of named stores."""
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

    explanation = generate_explanation('comparison', winner, runner_up, intent, CURRENCY)
    return build_response_list(winner, runner_up, explanation)


def handle_no_match_fallback(req: RecommendRequest, intent: dict, db: Session):
    """Progressive relaxation: drop min_discount, then drop distance/time."""
    # Step 1: relax min_discount_pct
    relaxed = get_recommendations(
        db, intent['category'], req.user_id,
        user_lat=req.user_lat, user_lng=req.user_lng,
        max_distance_km=intent.get('max_distance_km'),
        open_now=intent.get('open_now', False)
    )

    if relaxed:
        top = relaxed[0]
        note = f"No {intent.get('min_discount_pct', '')}%+ match found. Best available option:"
        explanation = generate_explanation('merchant-finding', top, intent=intent, currency=CURRENCY)
        response = build_response_list(top, relaxed[1] if len(relaxed) > 1 else None, explanation)
        response[0].is_fallback = True
        response[0].fallback_note = note
        return response

    # Step 2: relax everything
    fully_relaxed = get_recommendations(db, intent['category'], req.user_id)
    if fully_relaxed:
        explanation = generate_explanation('merchant-finding', fully_relaxed[0], intent=intent, currency=CURRENCY)
        response = build_response_list(fully_relaxed[0], None, explanation)
        response[0].is_fallback = True
        response[0].fallback_note = 'Nothing matched your filters. Best option overall:'
        return response

    return []


# ─── Main Endpoint ────────────────────────────────────────────────────────────

@router.post("/recommend", response_model=list[RecommendResponse])
def recommend(req: RecommendRequest, db: Session = Depends(get_db)):
    # 1. Parse intent with LLM
    intent = parse_intent(req.query)

    # 2. Dispatch to appropriate handler
    if intent.get('needs_clarification'):
        return [clarification_response()]

    elif intent.get('in_store') and intent.get('store_name'):
        return handle_in_store(req, intent, db)

    elif intent.get('mode') == 'comparison' and intent.get('comparison_stores'):
        return handle_comparison(req, intent, db)

    else:
        return handle_merchant_finding(req, intent, db)
