"""
Recommendation engine — ranks stores by best available offer for the user's cards.
Supports distance, time, day, and offer filtering for 42 scenarios.
"""

from sqlalchemy.orm import Session
from models import Store, Card, Offer, UserCard
from services.location_service import (
    attach_distance, is_store_open, is_offer_active, estimate_saving
)

POINTS_MULTIPLIER = 0.5  # 1x points ≈ 0.5% equivalent value


def score_offer(offer: Offer) -> float:
    """Convert any offer type to a comparable numeric score."""
    if offer.offer_type in ("cashback", "discount"):
        return offer.value
    return offer.value * POINTS_MULTIPLIER


def get_recommendations(
    db: Session, category: str, user_id: int = 1,
    user_lat: float = None, user_lng: float = None,
    max_distance_km: float = None,
    open_now: bool = False,
    open_after_hour: int = None,
    open_on_day: int = None,
    min_discount_pct: float = None,
    exclude_items: list = None,
    estimated_spend: float = None
) -> list[dict]:
    """
    Find stores matching `category`, filter offers by the user's saved cards,
    apply distance/time/day/offer filters, and return results ranked by best
    offer score (descending).
    """
    # 1. Get user's card IDs
    user_card_ids = [
        uc.card_id
        for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()
    ]
    if not user_card_ids:
        return []

    # 2. Find stores whose category OR sub_category matches
    all_stores = db.query(Store).all()
    matching = [
        s for s in all_stores
        if category.lower() in s.category.lower()
        or category.lower() in (s.sub_category or '').lower()
    ]

    # 3. For each matching store, apply filters and find best offer
    results = []
    for store in matching:
        # Distance filter
        distance = attach_distance(store, user_lat, user_lng)
        if max_distance_km and distance is not None and distance > max_distance_km:
            continue

        # Open-now filter
        if open_now and not is_store_open(store):
            continue

        # Open-after-hour filter
        if open_after_hour is not None and store.closing_hour is not None:
            if store.closing_hour <= open_after_hour:
                continue

        # Open-on-day filter
        if open_on_day is not None and store.open_days:
            store_days = [int(d) for d in store.open_days.split(',') if d.strip()]
            if open_on_day not in store_days:
                continue

        # Find offers for this store matching user's cards
        available = (
            db.query(Offer)
            .filter(
                Offer.store_id == store.id,
                Offer.card_id.in_(user_card_ids),
            )
            .all()
        )

        # Filter offers: active now, min discount, excluded items
        filtered_offers = []
        for offer in available:
            if not is_offer_active(offer):
                continue
            if min_discount_pct is not None and offer.value < min_discount_pct:
                continue
            if exclude_items:
                offer_excluded = (offer.excluded_items or '').lower()
                if any(item.lower() in offer_excluded for item in exclude_items):
                    continue
            filtered_offers.append(offer)

        if not filtered_offers:
            continue

        best = max(filtered_offers, key=score_offer)
        card = db.query(Card).filter(Card.id == best.card_id).first()

        results.append({
            "store": store,
            "best_offer": best,
            "card": card,
            "score": score_offer(best),
            "distance_km": distance,
            "is_open": is_store_open(store),
        })

    # 4. Rank by score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    # 5. Attach estimated saving to top result only
    if results:
        results[0]['estimated_saving_pkr'] = estimate_saving(
            results[0]['best_offer'], category, estimated_spend
        )

    return results


def get_best_card_for_store(db: Session, store_id: int, user_id: int = 1):
    """
    Returns the best card + offer for a specific store.
    Used when user says they are physically at a store.
    Returns (best_offer, best_card) or (None, None) if no active offer found.
    """
    user_card_ids = [
        uc.card_id
        for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()
    ]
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


def get_fallback_card(db: Session, user_id: int = 1):
    """
    Returns the user's card with best general cashback rate.
    Used when there is no store-specific offer (USC-04, USC-05).
    """
    user_card_ids = [
        uc.card_id
        for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()
    ]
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


def get_nearby_alternative(db: Session, category: str, user_id: int,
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
    for r in ranked:
        if r['store'].id != exclude_store_id:
            return r
    return None
