from pydantic import BaseModel, ConfigDict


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

    model_config = ConfigDict(from_attributes=True)


# ==================== POKEMON CARDS ====================
class PokemonCardBase(BaseModel):
    name: str
    quantity: int = 1
    card_set: str
    card_number: str


class PokemonCardCreate(PokemonCardBase):
    pass


class PokemonCardUpdate(BaseModel):
    quantity: int | None = None
    name: str | None = None
    card_set: str | None = None
    card_number: str | None = None


class PokemonCardResponse(PokemonCardBase):
    id: int

    model_config = ConfigDict(from_attributes=True)