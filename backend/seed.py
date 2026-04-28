"""
Seed script — creates and populates smartcart.db with KSA-specific dummy data.
Run once:  python seed.py
"""

from database import engine, SessionLocal
from models import Base, Store, Card, Offer, UserCard

# Create all tables
Base.metadata.create_all(bind=engine)
db = SessionLocal()

# ─── Stores ───────────────────────────────────────────────────────────────────

stores = [
    Store(name="Panda Supermarket",  category="grocery,supermarket",           location="Multiple branches, Riyadh",   logo_emoji="🛒"),
    Store(name="Tamimi Markets",     category="grocery,supermarket",           location="Multiple branches, KSA",      logo_emoji="🏪"),
    Store(name="Extra",              category="electronics,appliances",        location="Riyadh, Jeddah",              logo_emoji="💻"),
    Store(name="Jarir Bookstore",    category="electronics,books,stationery",  location="Multiple branches, KSA",      logo_emoji="📚"),
    Store(name="H&M",               category="clothing,fashion",              location="Mall of Arabia, Jeddah",      logo_emoji="👗"),
    Store(name="Max Fashion",        category="clothing,fashion",              location="Multiple malls, KSA",         logo_emoji="👕"),
    Store(name="Al Nahdi Pharmacy",  category="pharmacy,health",              location="Multiple branches, KSA",      logo_emoji="💊"),
    Store(name="IKEA",               category="home,furniture",               location="Riyadh, Jeddah",              logo_emoji="🛋️"),
    Store(name="Lulu Hypermarket",   category="grocery,supermarket,household", location="Riyadh, Dammam",             logo_emoji="🛍️"),
    Store(name="Saco Hardware",      category="home,hardware,tools",          location="Multiple branches, KSA",      logo_emoji="🔧"),
]
db.add_all(stores)
db.flush()   # so IDs are assigned

# ─── Cards ────────────────────────────────────────────────────────────────────

cards = [
    Card(name="Al Rajhi Visa Signature",    bank="Al Rajhi Bank",        network="Visa",       card_type="credit",  color_hex="1a3a5c"),
    Card(name="SNB Titanium Mastercard",    bank="Saudi National Bank",  network="Mastercard",  card_type="credit",  color_hex="0d1b2a"),
    Card(name="Riyad Bank Cashback Visa",   bank="Riyad Bank",           network="Visa",       card_type="credit",  color_hex="2d6a4f"),
    Card(name="Al Rajhi Mada Debit",        bank="Al Rajhi Bank",        network="Mada",       card_type="debit",   color_hex="4a1942"),
    Card(name="BSF Rewards Mastercard",     bank="Banque Saudi Fransi",  network="Mastercard",  card_type="credit",  color_hex="6b2737"),
]
db.add_all(cards)
db.flush()

# ─── Offers ───────────────────────────────────────────────────────────────────
# store_id / card_id reference insertion order (1-based after flush)

offers = [
    # Panda (1) offers
    Offer(store_id=1, card_id=1, offer_type="cashback",  value=15, min_spend=200,  description="15% cashback on groceries",            valid_until="2026-12-31"),
    Offer(store_id=1, card_id=2, offer_type="discount",  value=10, min_spend=150,  description="10% flat discount on weekends",        valid_until="2026-12-31"),
    Offer(store_id=1, card_id=3, offer_type="cashback",  value=8,  min_spend=100,  description="8% cashback on all purchases",         valid_until="2026-12-31"),

    # Tamimi (2) offers
    Offer(store_id=2, card_id=1, offer_type="discount",  value=12, min_spend=300,  description="12% off monthly grocery haul",         valid_until="2026-12-31"),
    Offer(store_id=2, card_id=4, offer_type="cashback",  value=5,  min_spend=100,  description="5% cashback on debit purchases",       valid_until="2026-12-31"),

    # Extra (3) offers
    Offer(store_id=3, card_id=2, offer_type="cashback",  value=20, min_spend=500,  description="20% cashback on electronics",          valid_until="2026-12-31"),
    Offer(store_id=3, card_id=5, offer_type="discount",  value=15, min_spend=1000, description="15% off on appliances",                valid_until="2026-12-31"),

    # Jarir (4) offers
    Offer(store_id=4, card_id=1, offer_type="points",    value=3,  min_spend=200,  description="3x reward points on books & gadgets",  valid_until="2026-12-31"),
    Offer(store_id=4, card_id=3, offer_type="cashback",  value=10, min_spend=300,  description="10% cashback on tech accessories",     valid_until="2026-12-31"),

    # H&M (5) offers
    Offer(store_id=5, card_id=5, offer_type="discount",  value=25, min_spend=300,  description="25% off seasonal fashion",             valid_until="2026-12-31"),
    Offer(store_id=5, card_id=2, offer_type="cashback",  value=12, min_spend=400,  description="12% cashback on fashion",              valid_until="2026-12-31"),

    # Max Fashion (6) offers
    Offer(store_id=6, card_id=4, offer_type="discount",  value=20, min_spend=200,  description="20% off with Mada debit",              valid_until="2026-12-31"),
    Offer(store_id=6, card_id=3, offer_type="cashback",  value=10, min_spend=150,  description="10% cashback on clothing",             valid_until="2026-12-31"),

    # Al Nahdi (7) offers
    Offer(store_id=7, card_id=3, offer_type="cashback",  value=10, min_spend=100,  description="10% cashback on health products",      valid_until="2026-12-31"),
    Offer(store_id=7, card_id=1, offer_type="discount",  value=8,  min_spend=50,   description="8% discount on pharmacy",              valid_until="2026-12-31"),

    # IKEA (8) offers
    Offer(store_id=8, card_id=2, offer_type="cashback",  value=18, min_spend=1000, description="18% cashback on furniture",            valid_until="2026-12-31"),
    Offer(store_id=8, card_id=5, offer_type="discount",  value=12, min_spend=800,  description="12% off on home decor",                valid_until="2026-12-31"),

    # Lulu (9) offers
    Offer(store_id=9, card_id=1, offer_type="cashback",  value=7,  min_spend=200,  description="7% cashback on daily essentials",      valid_until="2026-12-31"),
    Offer(store_id=9, card_id=4, offer_type="discount",  value=10, min_spend=150,  description="10% off with Mada debit card",         valid_until="2026-12-31"),

    # Saco (10) offers
    Offer(store_id=10, card_id=5, offer_type="cashback", value=15, min_spend=500,  description="15% cashback on tools & hardware",     valid_until="2026-12-31"),
    Offer(store_id=10, card_id=2, offer_type="discount", value=10, min_spend=400,  description="10% off on home improvement",          valid_until="2026-12-31"),
]
db.add_all(offers)

# ─── Assign all cards to User 1 ──────────────────────────────────────────────

for card_id in range(1, 6):
    db.add(UserCard(user_id=1, card_id=card_id))

db.commit()
db.close()
print("[OK] Database seeded successfully with KSA data!")
print("   -> 10 stores, 5 cards, 22 offers, 1 user with 5 cards")
