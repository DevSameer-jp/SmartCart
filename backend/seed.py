"""
Seed script — creates and populates smartcart.db with KSA-specific dummy data.
Run once:  python seed.py
"""

from database import engine, SessionLocal
from models import Base, Store, Card, Offer, UserCard

# Drop and recreate all tables
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
db = SessionLocal()

# ─── Stores ───────────────────────────────────────────────────────────────────

stores = [
    Store(name="Panda Supermarket",  category="grocery,supermarket",           location="Multiple branches, Riyadh",   logo_emoji="🛒",
          latitude=24.7136, longitude=46.6753, opening_hour=8, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Tamimi Markets",     category="grocery,supermarket",           location="Multiple branches, KSA",      logo_emoji="🏪",
          latitude=24.7255, longitude=46.6890, opening_hour=7, closing_hour=23, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Extra",              category="electronics,appliances",        location="Riyadh, Jeddah",              logo_emoji="💻",
          latitude=24.7400, longitude=46.6500, opening_hour=9, closing_hour=23, open_days="0,1,2,3,4,5,6", sub_category="phones,laptops,tablets"),
    Store(name="Jarir Bookstore",    category="electronics,books,stationery",  location="Multiple branches, KSA",      logo_emoji="📚",
          latitude=24.6900, longitude=46.7100, opening_hour=9, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category="phones,tablets,laptops"),
    Store(name="H&M",               category="clothing,fashion",              location="Mall of Arabia, Jeddah",      logo_emoji="👗",
          latitude=24.7680, longitude=46.6350, opening_hour=10, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Max Fashion",        category="clothing,fashion",              location="Multiple malls, KSA",         logo_emoji="👕",
          latitude=24.7100, longitude=46.6740, opening_hour=10, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Al Nahdi Pharmacy",  category="pharmacy,health",              location="Multiple branches, KSA",      logo_emoji="💊",
          latitude=24.7050, longitude=46.6800, opening_hour=8, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="IKEA",               category="home,furniture",               location="Riyadh, Jeddah",              logo_emoji="🛋️",
          latitude=24.7750, longitude=46.6950, opening_hour=10, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Lulu Hypermarket",   category="grocery,supermarket,household", location="Riyadh, Dammam",             logo_emoji="🛍️",
          latitude=24.7300, longitude=46.7000, opening_hour=8, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Saco Hardware",      category="home,hardware,tools",          location="Multiple branches, KSA",      logo_emoji="🔧",
          latitude=24.7500, longitude=46.7200, opening_hour=9, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category=""),
    # Additional stores for scenario coverage
    Store(name="Starbucks",          category="cafe,food",                    location="Olaya Street, Riyadh",        logo_emoji="☕",
          latitude=24.7000, longitude=46.6850, opening_hour=6, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category="coffee"),
    Store(name="Tim Hortons",        category="cafe,food",                    location="King Fahd Road, Riyadh",      logo_emoji="🍩",
          latitude=24.7120, longitude=46.6700, opening_hour=6, closing_hour=23, open_days="0,1,2,3,4,5,6", sub_category="coffee"),
    Store(name="Al Baik",            category="food,restaurant",              location="Multiple branches, KSA",      logo_emoji="🍗",
          latitude=24.6950, longitude=46.6600, opening_hour=11, closing_hour=1, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="The Butcher Shop",   category="food,restaurant",              location="Olaya, Riyadh",               logo_emoji="🥩",
          latitude=24.7020, longitude=46.6920, opening_hour=12, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category="steakhouse"),
    Store(name="VOX Cinemas",        category="cinema,entertainment",         location="Riyadh Park Mall",            logo_emoji="🎬",
          latitude=24.7600, longitude=46.6400, opening_hour=11, closing_hour=1, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Muvi Cinemas",       category="cinema,entertainment",         location="U Walk, Riyadh",              logo_emoji="🎥",
          latitude=24.7450, longitude=46.6550, opening_hour=11, closing_hour=1, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Nayomi Salon",       category="salon,beauty",                 location="Panorama Mall, Riyadh",       logo_emoji="💇",
          latitude=24.6980, longitude=46.7050, opening_hour=10, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category="salon,spa"),
    Store(name="Tips & Toes",        category="salon,beauty",                 location="Granada Mall, Riyadh",        logo_emoji="💅",
          latitude=24.7550, longitude=46.6800, opening_hour=10, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category="salon,spa"),
    Store(name="Dallah Dental Clinic", category="health,clinic",              location="Near Dallah Hospital, Riyadh", logo_emoji="🦷",
          latitude=24.7350, longitude=46.6650, opening_hour=9, closing_hour=21, open_days="0,1,2,3,4,5", sub_category="dental"),
    Store(name="Derma Care Clinic",  category="health,clinic",                location="Olaya District, Riyadh",      logo_emoji="🏥",
          latitude=24.7080, longitude=46.6880, opening_hour=9, closing_hour=21, open_days="0,1,2,3,4,5", sub_category="dermatology"),
    Store(name="Shell Station",      category="fuel,automotive",              location="King Fahd Road, Riyadh",      logo_emoji="⛽",
          latitude=24.7200, longitude=46.6750, opening_hour=0, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Hilton Hotel",       category="hotel,hospitality",            location="King Fahd Road, Riyadh",      logo_emoji="🏨",
          latitude=24.6900, longitude=46.6850, opening_hour=0, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Adidas",             category="clothing,fashion,sportswear",  location="Kingdom Centre, Riyadh",      logo_emoji="👟",
          latitude=24.7115, longitude=46.6745, opening_hour=10, closing_hour=22, open_days="0,1,2,3,4,5,6", sub_category="sportswear"),
    Store(name="Danube Supermarket", category="grocery,supermarket",          location="Multiple branches, KSA",      logo_emoji="🧺",
          latitude=24.7180, longitude=46.6620, opening_hour=7, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
    Store(name="Carrefour",          category="grocery,supermarket",          location="Riyadh Gallery Mall",         logo_emoji="🛒",
          latitude=24.7320, longitude=46.6530, opening_hour=8, closing_hour=24, open_days="0,1,2,3,4,5,6", sub_category=""),
]
db.add_all(stores)
db.flush()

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

offers = [
    # Panda (1)
    Offer(store_id=1, card_id=1, offer_type="cashback",  value=15, min_spend=200,  description="15% cashback on groceries",            valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=1, card_id=2, offer_type="discount",  value=10, min_spend=150,  description="10% flat discount on weekends",        valid_until="2026-12-31",
          excluded_items="", valid_days="4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=1, card_id=3, offer_type="cashback",  value=8,  min_spend=100,  description="8% cashback on all purchases",         valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Tamimi (2)
    Offer(store_id=2, card_id=1, offer_type="discount",  value=12, min_spend=300,  description="12% off monthly grocery haul",         valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=2, card_id=4, offer_type="cashback",  value=5,  min_spend=100,  description="5% cashback on debit purchases",       valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Extra (3)
    Offer(store_id=3, card_id=2, offer_type="cashback",  value=20, min_spend=500,  description="20% cashback on electronics",          valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=3, card_id=5, offer_type="discount",  value=15, min_spend=1000, description="15% off on appliances",                valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Jarir (4)
    Offer(store_id=4, card_id=1, offer_type="points",    value=3,  min_spend=200,  description="3x reward points on books & gadgets",  valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=4, card_id=3, offer_type="cashback",  value=10, min_spend=300,  description="10% cashback on tech accessories",     valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # H&M (5)
    Offer(store_id=5, card_id=5, offer_type="discount",  value=25, min_spend=300,  description="25% off seasonal fashion",             valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=5, card_id=2, offer_type="cashback",  value=12, min_spend=400,  description="12% cashback on fashion",              valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Max Fashion (6)
    Offer(store_id=6, card_id=4, offer_type="discount",  value=20, min_spend=200,  description="20% off with Mada debit",              valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=6, card_id=3, offer_type="cashback",  value=10, min_spend=150,  description="10% cashback on clothing",             valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Al Nahdi (7)
    Offer(store_id=7, card_id=3, offer_type="cashback",  value=10, min_spend=100,  description="10% cashback on health products",      valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=7, card_id=1, offer_type="discount",  value=8,  min_spend=50,   description="8% discount on pharmacy",              valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # IKEA (8)
    Offer(store_id=8, card_id=2, offer_type="cashback",  value=18, min_spend=1000, description="18% cashback on furniture",            valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=8, card_id=5, offer_type="discount",  value=12, min_spend=800,  description="12% off on home decor",                valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Lulu (9)
    Offer(store_id=9, card_id=1, offer_type="cashback",  value=7,  min_spend=200,  description="7% cashback on daily essentials",      valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=9, card_id=4, offer_type="discount",  value=10, min_spend=150,  description="10% off with Mada debit card",         valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Saco (10)
    Offer(store_id=10, card_id=5, offer_type="cashback", value=15, min_spend=500,  description="15% cashback on tools & hardware",     valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=10, card_id=2, offer_type="discount", value=10, min_spend=400,  description="10% off on home improvement",          valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Starbucks (11)
    Offer(store_id=11, card_id=1, offer_type="cashback", value=10, min_spend=50,   description="10% cashback at Starbucks",            valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=11, card_id=3, offer_type="discount", value=8,  min_spend=30,   description="8% off on beverages",                  valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Tim Hortons (12)
    Offer(store_id=12, card_id=2, offer_type="cashback", value=12, min_spend=40,   description="12% cashback at Tim Hortons",          valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Al Baik (13)
    Offer(store_id=13, card_id=4, offer_type="discount", value=10, min_spend=80,   description="10% off at Al Baik",                   valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=13, card_id=1, offer_type="cashback", value=8,  min_spend=60,   description="8% cashback on meals",                 valid_until="2026-12-31",
          excluded_items="buffet,set_menu", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # The Butcher Shop (14)
    Offer(store_id=14, card_id=5, offer_type="discount", value=15, min_spend=200,  description="15% off dinner",                       valid_until="2026-12-31",
          excluded_items="buffet", valid_days="0,1,2,3,4,5,6", valid_time_start=18, valid_time_end=24),
    Offer(store_id=14, card_id=2, offer_type="cashback", value=10, min_spend=150,  description="10% cashback on dining",               valid_until="2026-12-31",
          excluded_items="", valid_days="3,4,5,6", valid_time_start=None, valid_time_end=None),

    # VOX Cinemas (15)
    Offer(store_id=15, card_id=1, offer_type="discount", value=20, min_spend=100,  description="20% off movie tickets",                valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=15, card_id=3, offer_type="cashback", value=15, min_spend=80,   description="15% cashback at VOX",                  valid_until="2026-12-31",
          excluded_items="", valid_days="4,5,6", valid_time_start=None, valid_time_end=None),

    # Muvi Cinemas (16)
    Offer(store_id=16, card_id=5, offer_type="discount", value=18, min_spend=80,   description="18% off at Muvi Cinemas",              valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Nayomi Salon (17)
    Offer(store_id=17, card_id=2, offer_type="cashback", value=15, min_spend=200,  description="15% cashback on salon services",       valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Tips & Toes (18)
    Offer(store_id=18, card_id=1, offer_type="discount", value=20, min_spend=150,  description="20% off beauty treatments",            valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Dallah Dental (19)
    Offer(store_id=19, card_id=3, offer_type="cashback", value=12, min_spend=500,  description="12% cashback on dental services",      valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5", valid_time_start=None, valid_time_end=None),

    # Derma Care (20)
    Offer(store_id=20, card_id=5, offer_type="discount", value=10, min_spend=400,  description="10% off dermatology treatments",       valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5", valid_time_start=None, valid_time_end=None),

    # Shell (21)
    Offer(store_id=21, card_id=4, offer_type="cashback", value=5,  min_spend=100,  description="5% cashback on fuel",                  valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Hilton (22)
    Offer(store_id=22, card_id=1, offer_type="cashback", value=12, min_spend=1000, description="12% cashback on hotel stays",          valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Carrefour (25)
    Offer(store_id=25, card_id=2, offer_type="cashback", value=10, min_spend=200,  description="10% cashback at Carrefour",            valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=25, card_id=4, offer_type="discount", value=7,  min_spend=100,  description="7% off with Mada at Carrefour",        valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),

    # Danube (24)
    Offer(store_id=24, card_id=1, offer_type="cashback", value=9,  min_spend=150,  description="9% cashback at Danube",                valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
    Offer(store_id=24, card_id=3, offer_type="discount", value=6,  min_spend=100,  description="6% off groceries at Danube",           valid_until="2026-12-31",
          excluded_items="", valid_days="0,1,2,3,4,5,6", valid_time_start=None, valid_time_end=None),
]
db.add_all(offers)

# ─── Assign all cards to User 1 ──────────────────────────────────────────────

for card_id in range(1, 6):
    db.add(UserCard(user_id=1, card_id=card_id))

db.commit()
db.close()
print("[OK] Database seeded successfully with KSA data!")
print(f"   -> {len(stores)} stores, {len(cards)} cards, {len(offers)} offers, 1 user with 5 cards")
