from sqlalchemy import Column, Integer, String
from app.database import Base


class MagicCard(Base):
    __tablename__ = "magic_cards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, default=1)


class PokemonCard(Base):
    __tablename__ = "pokemon_cards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    card_set = Column("set", String, nullable=False)
    card_number = Column("card_number", String, nullable=False)