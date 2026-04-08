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
| GET | `/magic/cards` | Listar todas las cartas Magic |
| GET | `/magic/cards/{id}` | Ver carta Magic por ID |
| POST | `/magic/cards` | Agregar carta Magic (consulta Scryfall) |
| PUT | `/magic/cards/{id}` | Actualizar cantidad/nombre |
| DELETE | `/magic/cards/{id}` | Eliminar carta Magic |

## Endpoints Pokemon

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/pokemon/cards` | Listar todas las cartas Pokemon |
| GET | `/pokemon/cards/{id}` | Ver carta Pokemon por ID |
| POST | `/pokemon/cards` | Agregar carta Pokemon |
| PUT | `/pokemon/cards/{id}` | Actualizar cantidad/nombre/set/number |
| DELETE | `/pokemon/cards/{id}` | Eliminar carta Pokemon |

## Base de Datos

- **PostgreSQL** (Neon) - Persistente en la nube

## Modelos

### MagicCard

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK auto-increment |
| name | String | Nombre de la carta |
| quantity | Integer | Cantidad poseída |
| scryfall_id | String | ID de Scryfall |
| is_legal_in_pauper | Boolean | Legalidad en Pauper |
| created_at | DateTime | Fecha de creación |

### PokemonCard

| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | PK auto-increment |
| name | String | Nombre de la carta |
| quantity | Integer | Cantidad poseída |
| set | String | Código del set (ej: "xy1", "TWM") |
| number | String | Número en el set |
| ptcgio_id | String | ID de Pokemon TCG API |
| created_at | DateTime | Fecha de creación |

## Ejemplos de uso

### Agregar carta Magic

```bash
curl -X POST "http://localhost:8000/magic/cards" \
  -H "Content-Type: application/json" \
  -d '{"name": "Lightning Bolt", "quantity": 3}'
```

### Agregar carta Pokemon

```bash
curl -X POST "http://localhost:8000/pokemon/cards" \
  -H "Content-Type: application/json" \
  -d '{"name": "Pikachu", "quantity": 1, "set": "xy1", "number": "11"}'
```

### Listar colección Magic

```bash
curl "http://localhost:8000/magic/cards"
```

### Listar colección Pokemon

```bash
curl "http://localhost:8000/pokemon/cards"
```

### Actualizar cantidad

```bash
curl -X PUT "http://localhost:8000/magic/cards/1" \
  -H "Content-Type: application/json" \
  -d '{"quantity": 5}'
```

### Eliminar carta

```bash
curl -X DELETE "http://localhost:8000/magic/cards/1"
```

## Health check

```bash
curl "http://localhost:8000/health"
```

## Futuro

- [ ] Autenticación
- [ ] Historial de cambios
- [ ] Importar/Exportar colección