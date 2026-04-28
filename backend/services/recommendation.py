"""
Recommendation engine — ranks stores by best available offer for the user's cards.
"""

from sqlalchemy.orm import Session
from models import Store, Card, Offer, UserCard

POINTS_MULTIPLIER = 0.5  # 1x points ≈ 0.5% equivalent value


def score_offer(offer: Offer) -> float:
    """Convert any offer type to a comparable numeric score."""
    if offer.offer_type in ("cashback", "discount"):
        return offer.value
    return offer.value * POINTS_MULTIPLIER


def get_recommendations(db: Session, category: str, user_id: int = 1) -> list[dict]:
    """
    Find stores matching `category`, filter offers by the user's saved cards,
    and return results ranked by best offer score (descending).
    """
    # 1. Get user's card IDs
    user_card_ids = [
        uc.card_id
        for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()
    ]

    if not user_card_ids:
        return []

    # 2. Find stores whose category field contains the search term
    all_stores = db.query(Store).all()
    matching = [s for s in all_stores if category.lower() in s.category.lower()]

    # 3. For each matching store, find the best offer available to the user
    results = []
    for store in matching:
        available = (
            db.query(Offer)
            .filter(
                Offer.store_id == store.id,
                Offer.card_id.in_(user_card_ids),
            )
            .all()
        )

        if not available:
            continue

        best = max(available, key=score_offer)
        card = db.query(Card).filter(Card.id == best.card_id).first()

        results.append(
            {
                "store": store,
                "best_offer": best,
                "card": card,
                "score": score_offer(best),
            }
        )

    # 4. Rank by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
