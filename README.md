# API TCG FastAPI

API REST para gestionar colección de cartas Magic: The Gathering y Pokemon TCG.

## Stack

- **FastAPI** - Framework web
- **SQLAlchemy** - ORM
- **PostgreSQL** (Neon) - Base de datos
- **httpx** - Cliente HTTP para APIs externas
- **Pydantic** - Validación de datos

## Requisitos

```bash
pip install -r requirements.txt
```

Crear archivo `.env` con la connection string de PostgreSQL:

```bash
DATABASE_URL=postgresql://user:password@host:5432/dbname?sslmode=require
```

## Ejecutar

```bash
uvicorn app.main:app --reload --port 8000
```

## Documentación

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints Magic

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/cards/magic` | Buscar cartas Magic (query param: `?name=`) |
| POST | `/cards/magic` | Agregar carta Magic — verifica en Scryfall |
| PATCH | `/cards/magic/{id}` | Actualizar cantidad |
| DELETE | `/cards/magic/{id}` | Eliminar carta Magic |
| POST | `/cards/magic/import` | Importar lista de cartas (sin verificación externa) |
| GET | `/cards/magic/export` | Exportar toda la colección Magic |

## Endpoints Pokemon

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/cards/pokemon` | Buscar cartas Pokemon (query params: `?name=`, `?card_set=`, `?card_number=`) |
| POST | `/cards/pokemon` | Agregar carta Pokemon — verifica en Pokemon TCG API |
| PATCH | `/cards/pokemon/{id}` | Actualizar cantidad |
| DELETE | `/cards/pokemon/{id}` | Eliminar carta Pokemon |
| POST | `/cards/pokemon/import` | Importar lista de cartas (sin verificación externa) |
| GET | `/cards/pokemon/export` | Exportar toda la colección Pokemon |

## Modelos

### MagicCard

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK auto-increment |
| name | String | Nombre de la carta |
| quantity | Integer | Cantidad poseída |

### PokemonCard

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK auto-increment |
| name | String | Nombre de la carta |
| quantity | Integer | Cantidad poseída |
| card_set | String | Código del set (ej: `xy1`, `TWM`) |
| card_number | String | Número en el set |

## Ejemplos de uso

### Agregar carta Magic

```http
POST http://localhost:8000/cards/magic
Content-Type: application/json

{
  "name": "Lightning Bolt",
  "quantity": 3
}
```

### Agregar carta Pokemon

```http
POST http://localhost:8000/cards/pokemon
Content-Type: application/json

{
  "name": "Pikachu",
  "quantity": 1,
  "card_set": "xy1",
  "card_number": "11"
}
```

### Buscar cartas Magic por nombre

```http
GET http://localhost:8000/cards/magic?name=lightning
```

### Buscar cartas Pokemon por set

```http
GET http://localhost:8000/cards/pokemon?card_set=xy1
```

### Actualizar cantidad

```http
PATCH http://localhost:8000/cards/magic/1
Content-Type: application/json

{
  "quantity": 5
}
```

### Eliminar carta

```http
DELETE http://localhost:8000/cards/magic/1
```

### Importar colección Magic

```http
POST http://localhost:8000/cards/magic/import
Content-Type: application/json

[
  {"name": "Lightning Bolt", "quantity": 4},
  {"name": "Counterspell", "quantity": 2}
]
```

Respuesta:
```json
{
  "inserted": 2,
  "skipped": 0,
  "cards": [...]
}
```

### Importar colección Pokemon

```http
POST http://localhost:8000/cards/pokemon/import
Content-Type: application/json

[
  {"name": "Pikachu", "quantity": 1, "card_set": "xy1", "card_number": "11"}
]
```

### Exportar colección

```http
GET http://localhost:8000/cards/magic/export
```

```http
GET http://localhost:8000/cards/pokemon/export
```

## Health check

```http
GET http://localhost:8000/health
```
