from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import httpx

from app.database import engine, get_db, Base
from app.models import MagicCard, PokemonCard
from app.schemas import (
    MagicCardCreate, MagicCardQuantityUpdate, MagicCardResponse, MagicImportResult,
    PokemonCardCreate, PokemonCardQuantityUpdate, PokemonCardResponse, PokemonImportResult,
)

app = FastAPI(title="TCG API", description="API para gestionar colección de cartas TCG")

Base.metadata.create_all(bind=engine)


# ==================== SCRYFALL API (Magic) ====================
SCRYFALL_BASE = "https://api.scryfall.com/cards/search"


async def get_card_info_from_scryfall(card_name: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            SCRYFALL_BASE,
            params={"q": card_name, "unique": "cards", "pageSize": 15}
        )

        if response.status_code == 404:
            return {"name": None}

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Error al conectar con Scryfall"
            )

        data = response.json()

        if not data.get("data"):
            return {"name": None}

        for card in data["data"]:
            if card.get("name", "").lower() == card_name.lower():
                return {"name": card.get("name")}

        return {"name": None}


# ==================== POKEMON TCG API ====================
POKEMON_TCG_BASE = "https://api.pokemontcg.io/v2"


async def get_card_info_from_pokemon_tcg(card_name: str, set_code: str, number: str) -> dict:
    async with httpx.AsyncClient() as client:
        # Step 1: resolve ptcgoCode → set.id (same approach as webapp)
        set_id = None
        set_response = await client.get(
            f"{POKEMON_TCG_BASE}/sets",
            params={"q": f"ptcgoCode:{set_code}", "pageSize": 1}
        )
        if set_response.status_code == 200:
            set_data = set_response.json()
            if set_data.get("data") and len(set_data["data"]) > 0:
                set_id = set_data["data"][0]["id"]

        # Step 2: search card using set.id (set.ptcgoCode is not supported in /cards)
        if set_id:
            query = f'name:"{card_name}" set.id:{set_id} number:{number}'
        else:
            query = f'name:"{card_name}" number:{number}'

        response = await client.get(
            f"{POKEMON_TCG_BASE}/cards",
            params={"q": query, "pageSize": 1}
        )

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Error al conectar con Pokemon TCG API"
            )

        data = response.json()

        if not data.get("data") or len(data["data"]) == 0:
            return {"name": None, "set": None, "number": None}

        card = data["data"][0]
        return {
            "name": card.get("name"),
            "set": card.get("set", {}).get("ptcgoCode"),
            "number": card.get("number")
        }


# ==================== MAGIC CARDS ====================

@app.get("/cards/magic", response_model=list[MagicCardResponse])
def get_magic_cards(name: str | None = None, db: Session = Depends(get_db)):
    query = db.query(MagicCard)
    if name:
        query = query.filter(MagicCard.name.ilike(f"%{name}%"))
    return query.all()


@app.post("/cards/magic", response_model=MagicCardResponse, status_code=status.HTTP_201_CREATED)
async def create_magic_card(card: MagicCardCreate, db: Session = Depends(get_db)):
    saved_name = card.name
    card_info = await get_card_info_from_scryfall(card.name)

    if card_info.get("name"):
        saved_name = card_info["name"]

    existing = db.query(MagicCard).filter(MagicCard.name == saved_name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"La carta '{saved_name}' ya existe en la colección"
        )

    db_card = MagicCard(name=saved_name, quantity=card.quantity)
    db.add(db_card)
    db.commit()
    db.refresh(db_card)
    return db_card


@app.post("/cards/magic/import", response_model=MagicImportResult, status_code=status.HTTP_201_CREATED)
def import_magic_cards(cards: list[MagicCardCreate], db: Session = Depends(get_db)):
    inserted = []
    skipped = 0

    for card in cards:
        existing = db.query(MagicCard).filter(MagicCard.name == card.name).first()
        if existing:
            skipped += 1
            continue
        db_card = MagicCard(name=card.name, quantity=card.quantity)
        db.add(db_card)
        inserted.append(db_card)

    db.commit()
    for card in inserted:
        db.refresh(card)

    return MagicImportResult(inserted=len(inserted), skipped=skipped, cards=inserted)


@app.get("/cards/magic/export", response_model=list[MagicCardResponse])
def export_magic_cards(db: Session = Depends(get_db)):
    return db.query(MagicCard).all()


@app.patch("/cards/magic/{card_id}", response_model=MagicCardResponse)
def update_magic_card_quantity(card_id: int, body: MagicCardQuantityUpdate, db: Session = Depends(get_db)):
    card = db.query(MagicCard).filter(MagicCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Magic no encontrada")
    card.quantity = body.quantity
    db.commit()
    db.refresh(card)
    return card


@app.delete("/cards/magic/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_magic_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(MagicCard).filter(MagicCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Magic no encontrada")
    db.delete(card)
    db.commit()
    return None


# ==================== POKEMON CARDS ====================

@app.get("/cards/pokemon", response_model=list[PokemonCardResponse])
def get_pokemon_cards(
    name: str | None = None,
    card_set: str | None = None,
    card_number: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(PokemonCard)
    if name:
        query = query.filter(PokemonCard.name.ilike(f"%{name}%"))
    if card_set:
        query = query.filter(PokemonCard.card_set == card_set)
    if card_number:
        query = query.filter(PokemonCard.card_number == card_number)
    return query.all()


@app.post("/cards/pokemon", response_model=PokemonCardResponse, status_code=status.HTTP_201_CREATED)
async def create_pokemon_card(card: PokemonCardCreate, db: Session = Depends(get_db)):
    card_info = await get_card_info_from_pokemon_tcg(card.name, card.card_set, card.card_number)

    if not card_info["name"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Carta '{card.name}' ({card.card_set} {card.card_number}) no encontrada en Pokemon TCG API"
        )

    saved_name = card_info["name"]
    saved_set = card_info["set"] or card.card_set
    saved_number = card_info["number"] or card.card_number

    existing = db.query(PokemonCard).filter(
        PokemonCard.name == saved_name,
        PokemonCard.card_set == saved_set,
        PokemonCard.card_number == saved_number
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"La carta '{saved_name}' ({saved_set} {saved_number}) ya existe en la colección"
        )

    db_card = PokemonCard(
        name=saved_name,
        quantity=card.quantity,
        card_set=saved_set,
        card_number=saved_number,
    )
    db.add(db_card)
    db.commit()
    db.refresh(db_card)
    return db_card


@app.post("/cards/pokemon/import", response_model=PokemonImportResult, status_code=status.HTTP_201_CREATED)
def import_pokemon_cards(cards: list[PokemonCardCreate], db: Session = Depends(get_db)):
    inserted = []
    skipped = 0

    for card in cards:
        existing = db.query(PokemonCard).filter(
            PokemonCard.name == card.name,
            PokemonCard.card_set == card.card_set,
            PokemonCard.card_number == card.card_number
        ).first()
        if existing:
            skipped += 1
            continue
        db_card = PokemonCard(
            name=card.name,
            quantity=card.quantity,
            card_set=card.card_set,
            card_number=card.card_number,
        )
        db.add(db_card)
        inserted.append(db_card)

    db.commit()
    for card in inserted:
        db.refresh(card)

    return PokemonImportResult(inserted=len(inserted), skipped=skipped, cards=inserted)


@app.get("/cards/pokemon/export", response_model=list[PokemonCardResponse])
def export_pokemon_cards(db: Session = Depends(get_db)):
    return db.query(PokemonCard).all()


@app.patch("/cards/pokemon/{card_id}", response_model=PokemonCardResponse)
def update_pokemon_card_quantity(card_id: int, body: PokemonCardQuantityUpdate, db: Session = Depends(get_db)):
    card = db.query(PokemonCard).filter(PokemonCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Pokemon no encontrada")
    card.quantity = body.quantity
    db.commit()
    db.refresh(card)
    return card


@app.delete("/cards/pokemon/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pokemon_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(PokemonCard).filter(PokemonCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Pokemon no encontrada")
    db.delete(card)
    db.commit()
    return None


# ==================== HEALTH ====================

@app.get("/health")
def health_check():
    return {"status": "ok"}
