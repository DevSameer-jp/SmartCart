from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Store(Base):
    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)       # comma-separated
    location = Column(String)
    logo_emoji = Column(String)

    offers = relationship("Offer", back_populates="store", cascade="all, delete-orphan")


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    bank = Column(String, nullable=False)
    network = Column(String, nullable=False)        # Visa / Mastercard / Mada
    card_type = Column(String, nullable=False)      # credit / debit
    color_hex = Column(String)

    offers = relationship("Offer", back_populates="card", cascade="all, delete-orphan")
    user_cards = relationship("UserCard", back_populates="card", cascade="all, delete-orphan")


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"), nullable=False)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    offer_type = Column(String, nullable=False)     # cashback / discount / points
    value = Column(Float, nullable=False)
    min_spend = Column(Float, default=0)
    description = Column(String)
    valid_until = Column(String)

    store = relationship("Store", back_populates="offers")
    card = relationship("Card", back_populates="offers")


class UserCard(Base):
    __tablename__ = "user_cards"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, default=1)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)

    card = relationship("Card", back_populates="user_cards")
