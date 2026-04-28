from pydantic import BaseModel
from typing import Optional


# ─── Store ────────────────────────────────────────────────────────────────────

class StoreCreate(BaseModel):
    name: str
    category: str
    location: Optional[str] = None
    logo_emoji: Optional[str] = None


class StoreUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    logo_emoji: Optional[str] = None


class StoreOut(BaseModel):
    id: int
    name: str
    category: str
    location: Optional[str] = None
    logo_emoji: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Card ─────────────────────────────────────────────────────────────────────

class CardCreate(BaseModel):
    name: str
    bank: str
    network: str
    card_type: str
    color_hex: Optional[str] = None


class CardUpdate(BaseModel):
    name: Optional[str] = None
    bank: Optional[str] = None
    network: Optional[str] = None
    card_type: Optional[str] = None
    color_hex: Optional[str] = None


class CardOut(BaseModel):
    id: int
    name: str
    bank: str
    network: str
    card_type: str
    color_hex: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Offer ────────────────────────────────────────────────────────────────────

class OfferCreate(BaseModel):
    store_id: int
    card_id: int
    offer_type: str
    value: float
    min_spend: Optional[float] = 0
    description: Optional[str] = None
    valid_until: Optional[str] = None


class OfferUpdate(BaseModel):
    store_id: Optional[int] = None
    card_id: Optional[int] = None
    offer_type: Optional[str] = None
    value: Optional[float] = None
    min_spend: Optional[float] = None
    description: Optional[str] = None
    valid_until: Optional[str] = None


class OfferOut(BaseModel):
    id: int
    store_id: int
    card_id: int
    offer_type: str
    value: float
    min_spend: float
    description: Optional[str] = None
    valid_until: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Recommendation ──────────────────────────────────────────────────────────

class RecommendRequest(BaseModel):
    query: str
    user_id: int = 1


class RecommendResponse(BaseModel):
    store_name: str
    store_logo: str
    store_location: Optional[str] = None
    offer_description: Optional[str] = None
    offer_type: str
    offer_value: float
    min_spend: float
    card_name: str
    card_color: Optional[str] = None
    score: float
    explanation: Optional[str] = None


# ─── User Card ────────────────────────────────────────────────────────────────

class UserCardOut(BaseModel):
    id: int
    user_id: int
    card_id: int
    card: CardOut

    model_config = {"from_attributes": True}
