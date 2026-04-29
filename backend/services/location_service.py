"""
Location & time utilities for scenario-based recommendation filtering.
"""

import math
import os
from datetime import datetime

CURRENCY = os.getenv("CURRENCY", "SAR")

CATEGORY_AVG_SPEND = {
    "grocery":     500,
    "electronics": 2500,
    "clothing":    600,
    "pharmacy":    200,
    "cafe":        120,
    "food":        300,
    "cinema":      200,
    "salon":       400,
    "hotel":       1500,
    "fuel":        300,
    "dental":      800,
    "dermatology": 700,
    "general":     400,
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
    Returns estimated saving in SAR for a given offer.
    Uses provided spend amount, or falls back to category average.
    """
    effective_spend = spend or CATEGORY_AVG_SPEND.get(category, 300)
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
