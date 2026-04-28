"""
Full CRUD for Cards + User-Card wallet management.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Card, UserCard
from schemas import CardCreate, CardUpdate, CardOut, UserCardOut

router = APIRouter()


# ─── Card CRUD ────────────────────────────────────────────────────────────────

@router.get("/cards", response_model=list[CardOut])
def list_cards(db: Session = Depends(get_db)):
    return db.query(Card).all()


@router.get("/cards/{card_id}", response_model=CardOut)
def get_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    return card


@router.post("/cards", response_model=CardOut, status_code=201)
def create_card(payload: CardCreate, db: Session = Depends(get_db)):
    card = Card(**payload.model_dump())
    db.add(card)
    db.commit()
    db.refresh(card)
    return card


@router.put("/cards/{card_id}", response_model=CardOut)
def update_card(card_id: int, payload: CardUpdate, db: Session = Depends(get_db)):
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(card, key, value)
    db.commit()
    db.refresh(card)
    return card


@router.delete("/cards/{card_id}", status_code=204)
def delete_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    db.delete(card)
    db.commit()


# ─── User Card Wallet ────────────────────────────────────────────────────────

@router.get("/user-cards", response_model=list[UserCardOut])
def list_user_cards(user_id: int = 1, db: Session = Depends(get_db)):
    return (
        db.query(UserCard)
        .filter(UserCard.user_id == user_id)
        .all()
    )


@router.post("/user-cards/{card_id}", response_model=UserCardOut, status_code=201)
def add_card_to_wallet(card_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    # Check card exists
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    # Check not already in wallet
    existing = (
        db.query(UserCard)
        .filter(UserCard.user_id == user_id, UserCard.card_id == card_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Card already in wallet")
    uc = UserCard(user_id=user_id, card_id=card_id)
    db.add(uc)
    db.commit()
    db.refresh(uc)
    return uc


@router.delete("/user-cards/{card_id}", status_code=204)
def remove_card_from_wallet(card_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    uc = (
        db.query(UserCard)
        .filter(UserCard.user_id == user_id, UserCard.card_id == card_id)
        .first()
    )
    if not uc:
        raise HTTPException(status_code=404, detail="Card not in wallet")
    db.delete(uc)
    db.commit()
