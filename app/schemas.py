from pydantic import BaseModel, ConfigDict
from datetime import datetime


# ==================== MAGIC CARDS ====================
class MagicCardBase(BaseModel):
    name: str
    quantity: int = 1


class MagicCardCreate(MagicCardBase):
    pass


class MagicCardUpdate(BaseModel):
    quantity: int | None = None
    name: str | None = None


class MagicCardResponse(MagicCardBase):
    id: int
    scryfall_id: str | None
    is_legal_in_pauper: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== POKEMON CARDS ====================
class PokemonCardBase(BaseModel):
    name: str
    quantity: int = 1
    card_set: str
    number: str


class PokemonCardCreate(PokemonCardBase):
    pass


class PokemonCardUpdate(BaseModel):
    quantity: int | None = None
    name: str | None = None
    card_set: str | None = None
    number: str | None = None


class PokemonCardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    quantity: int = 1
    card_set: str
    number: str
    ptcgio_id: str | None
    created_at: datetime