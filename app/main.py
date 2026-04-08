from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import httpx

from app.database import engine, get_db, Base
from app.models import MagicCard, PokemonCard
from app.schemas import (
    MagicCardCreate, MagicCardUpdate, MagicCardResponse,
    PokemonCardCreate, PokemonCardUpdate, PokemonCardResponse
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
            return {"id": None, "legalities": {}}
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Error al conectar con Scryfall"
            )
        
        data = response.json()
        
        if not data.get("data"):
            return {"id": None, "name": None, "legalities": {}}
        
        for card in data["data"]:
            if card.get("name", "").lower() == card_name.lower():
                return {
                    "id": card.get("id"),
                    "name": card.get("name"),
                    "legalities": card.get("legalities", {})
                }
        
        return {"id": None, "name": None, "legalities": {}}


# ==================== POKEMON TCG API ====================
POKEMON_TCG_BASE = "https://api.pokemontcg.io/v2"


async def get_card_info_from_pokemon_tcg(card_name: str, set_code: str, number: str) -> dict:
    async with httpx.AsyncClient() as client:
        query = f'name:"{card_name}" set.ptcgoCode:{set_code} number:{number}'
        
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
            return {"id": None, "name": None, "set": None, "number": None}
        
        card = data["data"][0]
        return {
            "id": card.get("id"),
            "name": card.get("name"),
            "set": card.get("set", {}).get("ptcgoCode"),
            "number": card.get("number")
        }


# ==================== MAGIC CARDS ====================

@app.get("/magic/cards", response_model=list[MagicCardResponse])
def get_magic_cards(db: Session = Depends(get_db)):
    cards = db.query(MagicCard).all()
    return cards


@app.get("/magic/cards/{card_id}", response_model=MagicCardResponse)
def get_magic_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(MagicCard).filter(MagicCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Magic no encontrada")
    return card


@app.post("/magic/cards", response_model=MagicCardResponse, status_code=status.HTTP_201_CREATED)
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
    
    is_legal = card_info["legalities"].get("pauper") == "legal"
    
    db_card = MagicCard(
        name=saved_name,
        quantity=card.quantity,
        scryfall_id=card_info["id"],
        is_legal_in_pauper=is_legal
    )
    
    db.add(db_card)
    db.commit()
    db.refresh(db_card)
    
    return db_card


@app.put("/magic/cards/{card_id}", response_model=MagicCardResponse)
def update_magic_card(card_id: int, card_update: MagicCardUpdate, db: Session = Depends(get_db)):
    card = db.query(MagicCard).filter(MagicCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Magic no encontrada")
    
    if card_update.quantity is not None:
        card.quantity = card_update.quantity
    if card_update.name is not None:
        card.name = card_update.name
    
    db.commit()
    db.refresh(card)
    
    return card


@app.delete("/magic/cards/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_magic_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(MagicCard).filter(MagicCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Magic no encontrada")
    
    db.delete(card)
    db.commit()
    
    return None


# ==================== POKEMON CARDS ====================

@app.get("/pokemon/cards", response_model=list[PokemonCardResponse])
def get_pokemon_cards(db: Session = Depends(get_db)):
    cards = db.query(PokemonCard).all()
    return cards


@app.get("/pokemon/cards/{card_id}", response_model=PokemonCardResponse)
def get_pokemon_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(PokemonCard).filter(PokemonCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Pokemon no encontrada")
    return card


@app.post("/pokemon/cards", response_model=PokemonCardResponse, status_code=status.HTTP_201_CREATED)
async def create_pokemon_card(card: PokemonCardCreate, db: Session = Depends(get_db)):
    card_info = await get_card_info_from_pokemon_tcg(card.name, card.card_set, card.number)
    
    if not card_info["id"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Carta '{card.name}' ({card.card_set} {card.number}) no encontrada en Pokemon TCG API"
        )
    
    saved_name = card_info["name"] or card.name
    saved_set = card_info["set"] or card.card_set
    saved_number = card_info["number"] or card.number
    
    existing = db.query(PokemonCard).filter(
        PokemonCard.name == saved_name,
        PokemonCard.card_set == saved_set,
        PokemonCard.number == saved_number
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
        number=saved_number,
        ptcgio_id=card_info["id"]
    )
    
    db.add(db_card)
    db.commit()
    db.refresh(db_card)
    
    return db_card


@app.put("/pokemon/cards/{card_id}", response_model=PokemonCardResponse)
def update_pokemon_card(card_id: int, card_update: PokemonCardUpdate, db: Session = Depends(get_db)):
    card = db.query(PokemonCard).filter(PokemonCard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta Pokemon no encontrada")
    
    if card_update.quantity is not None:
        card.quantity = card_update.quantity
    if card_update.name is not None:
        card.name = card_update.name
    if card_update.card_set is not None:
        card.card_set = card_update.card_set
    if card_update.number is not None:
        card.number = card_update.number
    
    db.commit()
    db.refresh(card)
    
    return card


@app.delete("/pokemon/cards/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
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