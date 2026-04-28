# SmartCart
## AI-Powered Discount Shopping Assistant
### Complete Step-by-Step Project Plan

**Tech Stack:** Python | SQLite | React | Claude AI  
**Version:** 1.0 | 2025

---

> **Project Overview**
>
> SmartCart helps users get the maximum discount, cashback, or reward points when shopping by analyzing their saved bank cards and recommending the best store to visit. Users interact via text or voice. The backend is a Python (FastAPI) server with a SQLite database, and the frontend is a React web application.

---

## Table of Contents

1. [System Architecture](#1-system-architecture)
2. [Project Folder Structure](#2-project-folder-structure)
3. [Database Design (SQLite)](#3-database-design-sqlite)
4. [Backend Implementation (Python + FastAPI)](#4-backend-implementation-python--fastapi)
5. [Frontend Implementation (React + Vite)](#5-frontend-implementation-react--vite)
6. [API Reference](#6-api-reference)
7. [Development Phases](#7-development-phases)
8. [Running the Application](#8-running-the-application)
9. [Future Enhancements](#9-future-enhancements)
10. [Complete Dependencies Summary](#10-complete-dependencies-summary)

---

## 1. System Architecture

SmartCart is divided into three tiers that communicate over HTTP REST APIs:

| Layer | Technology | Responsibility |
|-------|------------|----------------|
| Frontend | React 18 + Vite + Axios | User interface, voice input, display recommendations |
| Backend | Python 3.11 + FastAPI + Uvicorn | REST API, AI intent parsing, recommendation logic |
| Database | SQLite 3 (via SQLAlchemy ORM) | Stores, cards, offers, users — local file-based DB |
| AI Layer | Anthropic Claude API (claude-sonnet) | Parse intent from free text / voice, explain results |

### 1.1 Data Flow

1. User speaks or types a shopping request in React
2. React sends `POST /recommend` to the Python FastAPI backend
3. FastAPI calls Claude API to extract the shopping category from the raw text
4. The recommendation engine queries SQLite: find stores matching category, filter offers by user's cards, rank by discount value
5. Top results + AI-generated explanation are returned as JSON
6. React renders ranked store cards to the user

---

## 2. Project Folder Structure

```
smartcart/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── database.py              # SQLAlchemy engine + session
│   ├── models.py                # ORM models (Store, Card, Offer, User)
│   ├── schemas.py               # Pydantic request/response schemas
│   ├── seed.py                  # Seed script to populate SQLite
│   ├── routers/
│   │   ├── recommend.py         # POST /recommend endpoint
│   │   ├── cards.py             # GET/POST /cards endpoints
│   │   └── stores.py            # GET /stores endpoint
│   ├── services/
│   │   ├── ai_service.py        # Claude API calls
│   │   └── recommendation.py   # Core ranking algorithm
│   ├── smartcart.db             # SQLite database file (auto-created)
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── SearchBar.jsx    # Text input + voice button
    │   │   ├── CardWallet.jsx   # Shows user's saved cards
    │   │   ├── StoreCard.jsx    # Single result card
    │   │   └── ResultsList.jsx  # Ranked list of results
    │   ├── hooks/
    │   │   └── useVoice.js      # Web Speech API hook
    │   ├── services/
    │   │   └── api.js           # Axios calls to backend
    │   ├── App.jsx
    │   └── main.jsx
    ├── package.json
    └── vite.config.js
```

---

## 3. Database Design (SQLite)

Four core tables store all application data. SQLAlchemy ORM maps Python classes to these tables automatically.

### 3.1 Table: `stores`

| Column | Type | Constraint | Description |
|--------|------|------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-increment store ID |
| name | TEXT | NOT NULL | Store display name |
| category | TEXT | NOT NULL | Comma-separated categories e.g. `grocery,food` |
| location | TEXT | | Branch/area description |
| logo_emoji | TEXT | | Emoji icon for UI display |

### 3.2 Table: `cards`

| Column | Type | Constraint | Description |
|--------|------|------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-increment card ID |
| name | TEXT | NOT NULL | Full card name e.g. HBL Platinum Visa |
| bank | TEXT | NOT NULL | Issuing bank name |
| network | TEXT | NOT NULL | Visa / Mastercard / UnionPay |
| card_type | TEXT | NOT NULL | `credit` or `debit` |
| color_hex | TEXT | | Card background color for UI |

### 3.3 Table: `offers`

This is the most important table — it links a card to a store with a specific discount deal.

| Column | Type | Constraint | Description |
|--------|------|------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-increment offer ID |
| store_id | INTEGER | FOREIGN KEY stores.id | Which store the offer is at |
| card_id | INTEGER | FOREIGN KEY cards.id | Which card activates the offer |
| offer_type | TEXT | NOT NULL | `cashback` / `discount` / `points` |
| value | REAL | NOT NULL | Percentage value e.g. `10.0` = 10% |
| min_spend | REAL | | Minimum transaction amount (PKR) |
| description | TEXT | | Human-readable offer description |
| valid_until | TEXT | | Expiry date as ISO string `YYYY-MM-DD` |

### 3.4 Table: `user_cards`

Maps which cards belong to the logged-in user (simple many-to-many for now).

| Column | Type | Constraint | Description |
|--------|------|------------|-------------|
| id | INTEGER | PRIMARY KEY | Auto-increment |
| user_id | INTEGER | NOT NULL | User identifier (1 for now, expandable) |
| card_id | INTEGER | FOREIGN KEY cards.id | Card owned by the user |

---

## 4. Backend Implementation (Python + FastAPI)

### 4.1 Environment Setup

1. Install Python 3.11+ from [python.org](https://python.org)

2. Create and activate a virtual environment:
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate      # macOS / Linux
```

3. Install dependencies:
```bash
pip install fastapi uvicorn sqlalchemy anthropic python-dotenv pydantic
```

4. Create a `.env` file in the `backend/` folder:
```env
ANTHROPIC_API_KEY=your_api_key_here
DATABASE_URL=sqlite:///./smartcart.db
```

---

### 4.2 `requirements.txt`

```
fastapi==0.111.0
uvicorn==0.30.0
sqlalchemy==2.0.30
anthropic==0.28.0
python-dotenv==1.0.1
pydantic==2.7.1
```

---

### 4.3 `database.py` — SQLAlchemy Setup

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import os

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./smartcart.db')

engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

### 4.4 `models.py` — ORM Models

```python
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class Store(Base):
    __tablename__ = 'stores'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # comma-separated
    location = Column(String)
    logo_emoji = Column(String)

class Card(Base):
    __tablename__ = 'cards'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    bank = Column(String, nullable=False)
    network = Column(String, nullable=False)
    card_type = Column(String, nullable=False)
    color_hex = Column(String)

class Offer(Base):
    __tablename__ = 'offers'
    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey('stores.id'), nullable=False)
    card_id = Column(Integer, ForeignKey('cards.id'), nullable=False)
    offer_type = Column(String, nullable=False)  # cashback/discount/points
    value = Column(Float, nullable=False)
    min_spend = Column(Float, default=0)
    description = Column(String)
    valid_until = Column(String)

class UserCard(Base):
    __tablename__ = 'user_cards'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    card_id = Column(Integer, ForeignKey('cards.id'), nullable=False)
```

---

### 4.5 `seed.py` — Populate the Database

```python
from database import engine, SessionLocal
from models import Base, Store, Card, Offer, UserCard

Base.metadata.create_all(bind=engine)   # create all tables
db = SessionLocal()

# Add stores
stores = [
    Store(name='FreshMart', category='grocery,supermarket', location='Multiple branches', logo_emoji='🛒'),
    Store(name='HyperSave', category='grocery,electronics,clothing', location='City center', logo_emoji='🏬'),
    Store(name='TechZone', category='electronics,gadgets', location='Tech district', logo_emoji='💻'),
    Store(name='FashionHub', category='clothing,fashion', location='Mall', logo_emoji='👗'),
    Store(name='PharmaCare', category='pharmacy,health', location='Multiple branches', logo_emoji='💊'),
]
db.add_all(stores)

# Add cards
cards = [
    Card(name='HBL Platinum Visa', bank='HBL', network='Visa', card_type='credit', color_hex='1a1a2e'),
    Card(name='MCB Titanium Mastercard', bank='MCB', network='Mastercard', card_type='credit', color_hex='1b263b'),
    Card(name='Meezan Debit Card', bank='Meezan', network='Visa', card_type='debit', color_hex='2d6a4f'),
]
db.add_all(cards)
db.commit()

# Add offers (store_id and card_id match the insertion order above, starting from 1)
offers = [
    Offer(store_id=1, card_id=1, offer_type='cashback', value=10, min_spend=2000, description='10% cashback on groceries', valid_until='2025-12-31'),
    Offer(store_id=1, card_id=2, offer_type='discount', value=15, min_spend=1500, description='15% flat discount every weekend', valid_until='2025-12-31'),
    Offer(store_id=2, card_id=1, offer_type='discount', value=20, min_spend=3000, description='20% off on monthly grocery haul', valid_until='2025-12-31'),
    Offer(store_id=3, card_id=2, offer_type='cashback', value=12, min_spend=8000, description='12% cashback on electronics', valid_until='2025-12-31'),
    Offer(store_id=4, card_id=3, offer_type='discount', value=25, min_spend=5000, description='25% off seasonal fashion', valid_until='2025-12-31'),
    Offer(store_id=5, card_id=3, offer_type='cashback', value=6, min_spend=1000, description='6% cashback on health products', valid_until='2025-12-31'),
]
db.add_all(offers)

# Assign all cards to user 1
for i in range(1, 4):
    db.add(UserCard(user_id=1, card_id=i))

db.commit()
db.close()
print('Database seeded successfully!')
```

---

### 4.6 `services/ai_service.py` — Claude API

```python
import anthropic, os, json

client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

def parse_intent(user_input: str) -> dict:
    """Extract shopping category from free text using Claude."""
    response = client.messages.create(
        model='claude-sonnet-4-20250514',
        max_tokens=200,
        system='Extract shopping intent from user text. Respond ONLY with JSON: {"category": "grocery|electronics|clothing|pharmacy|home|pets", "confidence": 0.0-1.0}',
        messages=[{'role': 'user', 'content': user_input}]
    )
    try:
        return json.loads(response.content[0].text)
    except Exception:
        return {'category': 'grocery', 'confidence': 0.5}

def generate_explanation(store_name, offer, card_name, user_query) -> str:
    """Generate a friendly explanation for the top recommendation."""
    response = client.messages.create(
        model='claude-sonnet-4-20250514',
        max_tokens=150,
        system='You are a helpful shopping assistant. In 2 short sentences explain why this is the best deal. Be specific about savings.',
        messages=[{'role': 'user', 'content': f'User wants: {user_query}. Best store: {store_name}. Offer: {offer["description"]} ({offer["value"]}% {offer["offer_type"]}). Card: {card_name}.'}]
    )
    return response.content[0].text
```

---

### 4.7 `services/recommendation.py` — Ranking Engine

```python
from sqlalchemy.orm import Session
from models import Store, Card, Offer, UserCard

POINTS_MULTIPLIER = 0.5   # 1x points = 0.5% equivalent

def score_offer(offer: Offer) -> float:
    if offer.offer_type in ('cashback', 'discount'):
        return offer.value
    return offer.value * POINTS_MULTIPLIER

def get_recommendations(db: Session, category: str, user_id: int = 1):
    # Get user's card IDs
    user_card_ids = [uc.card_id for uc in db.query(UserCard).filter(UserCard.user_id == user_id).all()]

    # Find matching stores
    all_stores = db.query(Store).all()
    matching = [s for s in all_stores if category.lower() in s.category.lower()]

    results = []
    for store in matching:
        # Offers at this store that match the user's cards
        available = db.query(Offer).filter(
            Offer.store_id == store.id,
            Offer.card_id.in_(user_card_ids)
        ).all()

        if not available:
            continue

        best = max(available, key=score_offer)
        card = db.query(Card).filter(Card.id == best.card_id).first()

        results.append({
            'store': store,
            'best_offer': best,
            'card': card,
            'score': score_offer(best)
        })

    results.sort(key=lambda x: x['score'], reverse=True)
    return results
```

---

### 4.8 `routers/recommend.py` — Main API Endpoint

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.recommendation import get_recommendations
from services.ai_service import parse_intent, generate_explanation
from schemas import RecommendRequest, RecommendResponse

router = APIRouter()

@router.post('/recommend', response_model=list[RecommendResponse])
def recommend(req: RecommendRequest, db: Session = Depends(get_db)):
    # Step 1: Parse intent with Claude
    intent = parse_intent(req.query)
    category = intent.get('category', 'grocery')

    # Step 2: Get ranked recommendations from DB
    ranked = get_recommendations(db, category, user_id=1)

    if not ranked:
        return []

    # Step 3: Generate AI explanation for top result
    top = ranked[0]
    explanation = generate_explanation(
        top['store'].name,
        {'description': top['best_offer'].description, 'value': top['best_offer'].value, 'offer_type': top['best_offer'].offer_type},
        top['card'].name,
        req.query
    )

    # Step 4: Build response
    response = []
    for i, r in enumerate(ranked):
        response.append(RecommendResponse(
            store_name=r['store'].name,
            store_logo=r['store'].logo_emoji,
            store_location=r['store'].location,
            offer_description=r['best_offer'].description,
            offer_type=r['best_offer'].offer_type,
            offer_value=r['best_offer'].value,
            min_spend=r['best_offer'].min_spend,
            card_name=r['card'].name,
            card_color=r['card'].color_hex,
            score=r['score'],
            explanation=explanation if i == 0 else None
        ))
    return response
```

---

### 4.9 `schemas.py` — Pydantic Models

```python
from pydantic import BaseModel
from typing import Optional

class RecommendRequest(BaseModel):
    query: str                 # e.g. 'I want to buy groceries'
    user_id: int = 1

class RecommendResponse(BaseModel):
    store_name: str
    store_logo: str
    store_location: str
    offer_description: str
    offer_type: str
    offer_value: float
    min_spend: float
    card_name: str
    card_color: str
    score: float
    explanation: Optional[str] = None
```

---

### 4.10 `main.py` — FastAPI Entry Point

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import recommend, cards, stores
from database import engine
from models import Base
from dotenv import load_dotenv

load_dotenv()
Base.metadata.create_all(bind=engine)   # auto-create tables on startup

app = FastAPI(title='SmartCart API', version='1.0.0')

app.add_middleware(CORSMiddleware,
    allow_origins=['http://localhost:5173'],   # React dev server
    allow_methods=['*'],
    allow_headers=['*']
)

app.include_router(recommend.router, prefix='/api', tags=['Recommend'])
app.include_router(cards.router, prefix='/api', tags=['Cards'])
app.include_router(stores.router, prefix='/api', tags=['Stores'])
```

---

## 5. Frontend Implementation (React + Vite)

### 5.1 Setup

```bash
cd frontend
npm create vite@latest . -- --template react
npm install axios
npm run dev   # runs on http://localhost:5173
```

---

### 5.2 `services/api.js` — Axios API Client

```javascript
import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000/api' });

export const getRecommendations = (query) =>
    api.post('/recommend', { query }).then(r => r.data);

export const getUserCards = () =>
    api.get('/cards').then(r => r.data);
```

---

### 5.3 `hooks/useVoice.js` — Web Speech API

```javascript
import { useState, useRef } from 'react';

export function useVoice({ onResult }) {
    const [isListening, setIsListening] = useState(false);
    const recRef = useRef(null);

    const start = () => {
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR) return alert('Voice not supported in this browser');
        const rec = new SR();
        rec.lang = 'en-US';
        rec.onstart = () => setIsListening(true);
        rec.onend = () => setIsListening(false);
        rec.onresult = e => onResult(e.results[0][0].transcript);
        recRef.current = rec;
        rec.start();
    };

    const stop = () => { recRef.current?.stop(); setIsListening(false); };
    return { isListening, start, stop };
}
```

---

### 5.4 `components/SearchBar.jsx`

```jsx
import { useState } from 'react';
import { useVoice } from '../hooks/useVoice';

export default function SearchBar({ onSearch }) {
    const [text, setText] = useState('');
    const { isListening, start, stop } = useVoice({
        onResult: transcript => { setText(transcript); onSearch(transcript); }
    });

    const handleSubmit = e => {
        e.preventDefault();
        if (text.trim()) onSearch(text);
    };

    return (
        <form onSubmit={handleSubmit} className='search-bar'>
            <input value={text} onChange={e => setText(e.target.value)}
                placeholder='e.g. I want to do grocery shopping...' />
            <button type='button' onClick={isListening ? stop : start}
                className={isListening ? 'mic active' : 'mic'}>
                {isListening ? '🔴' : '🎙'}
            </button>
            <button type='submit'>Find Deals</button>
        </form>
    );
}
```

---

### 5.5 `components/StoreCard.jsx`

```jsx
export default function StoreCard({ result, isTop }) {
    return (
        <div className={`store-card ${isTop ? 'top-pick' : ''}`}>
            {isTop && <span className='badge'>Best Deal</span>}
            <div className='store-header'>
                <span className='logo'>{result.store_logo}</span>
                <div>
                    <h3>{result.store_name}</h3>
                    <small>{result.store_location}</small>
                </div>
                <div className='offer-value'>
                    {result.offer_value}%
                    <small>{result.offer_type}</small>
                </div>
            </div>
            <p className='offer-desc'>{result.offer_description}</p>
            <div className='card-info'>
                Use: <strong style={{ color: '#' + result.card_color }}>
                    {result.card_name}
                </strong>
                {' · '}Min spend PKR {result.min_spend.toLocaleString()}
            </div>
            {result.explanation && (
                <div className='explanation'>✨ {result.explanation}</div>
            )}
        </div>
    );
}
```

---

### 5.6 `App.jsx` — Root Component

```jsx
import { useState } from 'react';
import SearchBar from './components/SearchBar';
import StoreCard from './components/StoreCard';
import { getRecommendations } from './services/api';

export default function App() {
    const [results, setResults] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleSearch = async (query) => {
        setLoading(true); setError(null); setResults([]);
        try {
            const data = await getRecommendations(query);
            setResults(data);
        } catch (e) {
            setError('Could not fetch recommendations. Is the backend running?');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className='app'>
            <h1>SmartCart</h1>
            <p>Tell me what you want to buy — I'll find the best deal for your cards.</p>
            <SearchBar onSearch={handleSearch} />
            {loading && <p>Finding best deals...</p>}
            {error && <p className='error'>{error}</p>}
            <div className='results'>
                {results.map((r, i) => <StoreCard key={i} result={r} isTop={i === 0} />)}
            </div>
        </div>
    );
}
```

---

## 6. API Reference

| Method | Endpoint | Request Body | Description |
|--------|----------|--------------|-------------|
| POST | `/api/recommend` | `{ "query": "I want groceries" }` | Main endpoint — returns ranked stores |
| GET | `/api/cards` | — | List all cards in the database |
| GET | `/api/stores` | — | List all stores in the database |
| GET | `/docs` | — | Auto-generated FastAPI Swagger UI |

---

## 7. Development Phases

Follow these phases in order. Each phase produces a working deliverable before moving to the next.

| Phase | Tasks | Tech Used | Output |
|-------|-------|-----------|--------|
| Phase 1 | Project setup: folder structure, venv, npm init, .env | Python, Node.js, Git | Runnable empty app skeleton |
| Phase 2 | Database: models.py, database.py, seed.py, run seed | SQLAlchemy, SQLite | `smartcart.db` with sample data |
| Phase 3 | Backend core: recommendation engine, schemas, API endpoint | FastAPI, Pydantic | `POST /recommend` returns JSON |
| Phase 4 | AI integration: Claude API intent parsing + explanation | Anthropic SDK | Natural language input works |
| Phase 5 | React frontend: SearchBar, StoreCard, API integration | React, Vite, Axios | End-to-end working app |
| Phase 6 | Voice input: useVoice hook, mic button in SearchBar | Web Speech API | Voice queries work in Chrome |
| Phase 7 | Card wallet UI: show user's cards, manage via API | React components | Cards visible in sidebar |
| Phase 8 | Polish: error states, loading spinner, CSS styling | CSS / Tailwind | Production-ready UI |

---

## 8. Running the Application

### Step 1: Seed the database *(first time only)*

```bash
cd backend
source venv/bin/activate
python seed.py
```

### Step 2: Start the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
# API now running at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### Step 3: Start the frontend

```bash
cd frontend
npm run dev
# React app now running at http://localhost:5173
```

### Step 4: Test

- Open `http://localhost:5173` in Chrome
- Type: `I want to do grocery shopping` and click **Find Deals**
- Verify ranked store cards appear with offer details
- Click the mic button and speak your request

---

## 9. Future Enhancements

| Feature | Tech to Add | Priority |
|---------|-------------|----------|
| User authentication (login/signup) | FastAPI + JWT tokens | High |
| Real offer web scraping | Scrapy / BeautifulSoup | High |
| Card management UI (add/remove cards) | React form + PUT/DELETE APIs | Medium |
| GPS-based nearby store filter | Browser Geolocation API | Medium |
| Push notifications for new deals | Firebase Cloud Messaging | Low |
| Mobile app (React Native) | Expo + React Native | Low |
| Offer expiry reminders | Celery + Redis scheduler | Low |

---

## 10. Complete Dependencies Summary

### Backend (Python)

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | 0.111.0 | Web framework for the REST API |
| uvicorn | 0.30.0 | ASGI server to run FastAPI |
| sqlalchemy | 2.0.30 | ORM for SQLite database access |
| anthropic | 0.28.0 | Official Claude API Python SDK |
| pydantic | 2.7.1 | Request/response data validation |
| python-dotenv | 1.0.1 | Load `.env` environment variables |

### Frontend (Node.js)

| Package | Version | Purpose |
|---------|---------|---------|
| react | 18.2.0 | UI component library |
| react-dom | 18.2.0 | React DOM rendering |
| vite | 5.0.0 | Fast development server and build tool |
| axios | 1.7.0 | HTTP client for API calls to backend |
| Web Speech API | Browser built-in | Voice input (no install needed) |

---

*SmartCart Project Plan — v1.0 | 2025*
