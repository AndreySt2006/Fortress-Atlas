# Fortress Atlas
![CI](https://github.com/AndreySt2006/Fortress-Atlas/actions/workflows/ci.yml/badge.svg)

An interactive map and historical reference of Russian kremlins (fortresses). Data is collected from Wikidata,
stored in PostgreSQL/PostGIS and served through a FastAPI backend to a React + MapLibre frontend.

## Features

- Map of fortresses with coordinates, descriptions, images and Wikipedia links
- Fortress detail pages
- User registration and login (JWT, PBKDF2-SHA256 password hashing)
- Comments with image uploads on each fortress
- Data pipeline from Wikidata SPARQL into PostGIS

## Tech stack

| Layer    | Technologies                                                                    |
|----------|---------------------------------------------------------------------------------|
| Backend  | Python, FastAPI, SQLAlchemy, GeoAlchemy2, Alembic, Pydantic, python-jose, passlib |
| Database | PostgreSQL 16 + PostGIS 3.4 (Docker)                                            |
| Data     | Wikidata SPARQL, requests                                                       |
| Frontend | React 18, TypeScript, Vite, TanStack Router & Query, Zustand, MapLibre GL, Tailwind CSS |

## Data pipeline

`load_kremlins_sql.py`:

1. Queries the Wikidata SPARQL endpoint for objects in Russia with coordinates whose Russian label contains "кремль".
2. Filters out irrelevant matches (churches, factories, palaces, etc.) and normalizes image and Wikipedia URLs.
3. Converts coordinates to PostGIS points (`ST_SetSRID(ST_MakePoint(lon, lat), 4326)`) and inserts them into the `fortresses` table.

## Project structure

```
backend/
  api/
    main.py          FastAPI app, CORS, static files
    database.py      engine and session, DATABASE_URL
    models.py        SQLAlchemy models: User, Fortress, Comment
    schemas.py       Pydantic schemas
    core/security.py password hashing and JWT
    routers/         auth and kremlins endpoints
  back/alembic/      database migrations
  alembic.ini
frontend/            React + TypeScript client
load_kremlins_sql.py Wikidata -> PostGIS loader
```

## Getting started

### 1. Database

```bash
docker run -d --name cremlins-postgis \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=kremls_db \
  -p 5433:5432 \
  postgis/postgis:16-3.4
```

The backend connects to `postgresql+psycopg2://postgres:postgres@localhost:5433/kremls_db` by default.
Override it with the `DATABASE_URL` environment variable. Set `SECRET_KEY` for JWT signing outside local development.

### 2. Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd backend
alembic upgrade head
uvicorn api.main:app --reload
```

API docs: http://localhost:8000/docs

### 3. Load data

From the repository root:

```bash
python load_kremlins_sql.py
```

Note: the loader drops and recreates the model tables, so existing users and comments are removed.

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

## API

| Method | Endpoint                        | Description                     |
|--------|---------------------------------|---------------------------------|
| POST   | `/api/auth/register`            | Register a user                 |
| POST   | `/api/auth/login`               | Log in, returns a JWT           |
| GET    | `/api/auth/me`                  | Current user                    |
| GET    | `/api/kremlins`                 | List of fortresses              |
| GET    | `/api/kremlins/{id}`            | Fortress details                |
| GET    | `/api/kremlins/{id}/comments`   | Comments for a fortress         |
| POST   | `/api/kremlins/{id}/comments`   | Add a comment (with images)     |

If the database is unavailable, the fortress endpoints fall back to built-in sample data.

## Roadmap

- [x] Automated tests (pytest, FastAPI TestClient, PostGIS)
- [x] CI with GitHub Actions
- [ ] Docker Compose for the full stack
