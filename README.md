# Video Recommendation Engine

## Overview
A minimal video recommendation backend that ingests data from the Socialverse API, stores it in SQLite via SQLAlchemy/Alembic, and serves top-N recommendations through a FastAPI endpoint. It includes collectors for posts, users, and interactions (with a synthetic fallback), plus a simple hybrid scoring method.

## Tech Stack
- Python 3.10+
- FastAPI
- SQLAlchemy + Alembic
- SQLite
- Requests, python-dotenv

## Project Structure
app/
 ├── __init__.py
 ├── main.py                # FastAPI app & routes
 ├── database.py            # DB connection & Base
 ├── models.py              # SQLAlchemy models
 ├── collect_data.py        # Posts collector
 ├── collect_users.py       # Users collector
 ├── collect_interactions.py# Interactions collector (real+synthetic)
 ├── recommend.py           # Recommendation logic
alembic/                    # Alembic migration files
alembic.ini                 # Alembic config
postman/video_recommendation_api.postman_collection.json
.env.example
requirements.txt
app.db                      # created after migration (local dev)

## Setup

1) Clone
git clone <your-repo-url>
cd video-recommendation-assignment

2) Virtual environment (Windows)
python -m venv venv
.\venv\Scripts\activate

3) Install dependencies
pip install -r requirements.txt

4) Environment
Copy .env.example to .env and fill your values:
FLIC_TOKEN=your_real_token_here
API_BASE_URL=https://api.socialverseapp.com
DATABASE_URL=sqlite:///./app.db

5) Database migration
python -m alembic upgrade head

## Data Ingestion

Collect posts:
python -m app.collect_data

Collect users:
python -m app.collect_users

Collect interactions (falls back to synthetic if real API not available):
python -m app.collect_interactions

Verify counts:
python -c "import sqlite3; c=sqlite3.connect('app.db'); print('posts=', c.execute('SELECT COUNT(*) FROM posts').fetchone()[0], 'users=', c.execute('SELECT COUNT(*) FROM users').fetchone()[0], 'interactions=', c.execute('SELECT COUNT(*) FROM interactions').fetchone()[0])"

## Run API

Start server:
uvicorn app.main:app --reload

Endpoints:
- GET /              Health check
- GET /recommend/{user_id}?top_k={n}

Example:
http://127.0.0.1:8000/recommend/1?top_k=5

Open API docs:
http://127.0.0.1:8000/docs

## Postman
Import postman/video_recommendation_api.postman_collection.json into Postman to test:
- Health Check
- Get Recommendations by User ID

## Notes
- Interactions collector uses a synthetic fallback to unblock development when the real endpoint is unavailable.
- Adjust weights and scoring in app/recommend.py as needed for your use case.
- For production, replace SQLite with a managed DB and configure DATABASE_URL accordingly.
