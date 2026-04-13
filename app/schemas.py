from pydantic import BaseModel, ConfigDict


# ==================== MAGIC CARDS ====================
class MagicCardBase(BaseModel):
    name: str
    quantity: int = 1


class MagicCardCreate(MagicCardBase):
    pass


class MagicCardQuantityUpdate(BaseModel):
    quantity: int


class MagicCardResponse(MagicCardBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class MagicImportResult(BaseModel):
    inserted: int
    skipped: int
    cards: list[MagicCardResponse]


# ==================== POKEMON CARDS ====================
class PokemonCardBase(BaseModel):
    name: str
    quantity: int = 1
    card_set: str
    card_number: str


class PokemonCardCreate(PokemonCardBase):
    pass


class PokemonCardQuantityUpdate(BaseModel):
    quantity: int


class PokemonCardResponse(PokemonCardBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class PokemonImportResult(BaseModel):
    inserted: int
    skipped: int
    cards: list[PokemonCardResponse]
