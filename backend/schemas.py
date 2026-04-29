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
    # --- Scenario additions ---
    user_lat: Optional[float] = None          # GPS latitude from browser
    user_lng: Optional[float] = None          # GPS longitude from browser
    user_area: Optional[str] = None           # manual fallback e.g. "Olaya, Riyadh"
    estimated_spend: Optional[float] = None   # user's expected spend in SAR
    max_distance_km: Optional[float] = None   # e.g. 5.0 for "within 5 km"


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
    # --- Scenario additions ---
    distance_km: Optional[float] = None
    is_open: Optional[bool] = None
    estimated_saving_pkr: Optional[float] = None   # kept as _pkr for field name compat
    is_fallback: bool = False
    fallback_note: Optional[str] = None
    backup_store_name: Optional[str] = None
    backup_store_logo: Optional[str] = None
    backup_store_distance_km: Optional[float] = None
    backup_card_name: Optional[str] = None
    backup_card_color: Optional[str] = None
    backup_offer_description: Optional[str] = None


# ─── User Card ────────────────────────────────────────────────────────────────

class UserCardOut(BaseModel):
    id: int
    user_id: int
    card_id: int
    card: CardOut

    model_config = {"from_attributes": True}
