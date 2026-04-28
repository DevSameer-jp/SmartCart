"""
POST /recommend — Main recommendation endpoint.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from services.recommendation import get_recommendations
from services.ai_service import parse_intent, generate_explanation
from schemas import RecommendRequest, RecommendResponse

router = APIRouter()


@router.post("/recommend", response_model=list[RecommendResponse])
def recommend(req: RecommendRequest, db: Session = Depends(get_db)):
    # 1. Parse intent with LLM
    intent = parse_intent(req.query)
    category = intent.get("category", "grocery")

    # 2. Get ranked recommendations from DB
    ranked = get_recommendations(db, category, user_id=req.user_id)

    if not ranked:
        return []

    # 3. Generate AI explanation for the top result only
    top = ranked[0]
    explanation = generate_explanation(
        top["store"].name,
        {
            "description": top["best_offer"].description,
            "value": top["best_offer"].value,
            "offer_type": top["best_offer"].offer_type,
        },
        top["card"].name,
        req.query,
    )

    # 4. Build response list
    response = []
    for i, r in enumerate(ranked):
        response.append(
            RecommendResponse(
                store_name=r["store"].name,
                store_logo=r["store"].logo_emoji or "🏪",
                store_location=r["store"].location,
                offer_description=r["best_offer"].description,
                offer_type=r["best_offer"].offer_type,
                offer_value=r["best_offer"].value,
                min_spend=r["best_offer"].min_spend or 0,
                card_name=r["card"].name,
                card_color=r["card"].color_hex,
                score=r["score"],
                explanation=explanation if i == 0 else None,
            )
        )
    return response
