from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.database import Base


class MagicCard(Base):
    __tablename__ = "magic_cards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    scryfall_id = Column(String, nullable=True)
    is_legal_in_pauper = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class PokemonCard(Base):
    __tablename__ = "pokemon_cards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    card_set = Column("set", String, nullable=False)
    number = Column(String, nullable=False)
    ptcgio_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)