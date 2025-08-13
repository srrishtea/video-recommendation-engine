# Video Recommendation Engine

## Overview
A backend service that ingests data from the Socialverse API (posts, users, interactions), stores it in SQLite via SQLAlchemy/Alembic, and serves personalized top-N video recommendations via FastAPI. Includes collectors for each data type and a hybrid recommendation algorithm based on content tags and user interactions.

## Tech Stack
- Python 3.10+
- FastAPI
- SQLAlchemy + Alembic
- SQLite
- Requests, python-dotenv

## Setup Instructions

### 1. Clone Repository
```

git clone <your-repo-url>
cd video-recommendation-engine

```

### 2. Create Virtual Environment (Windows)
```

python -m venv venv
.\venv\Scripts\activate

```

### 3. Install Dependencies
```

pip install -r requirements.txt

```

### 4. Configure Environment
Copy `.env.example` to `.env` and set values:
```

FLIC_TOKEN=<your_flic_token>
API_BASE_URL=https://api.socialverseapp.com
DATABASE_URL=sqlite:///./app.db

```

### 5. Initialize Database
```

python -m alembic upgrade head

```

## Data Ingestion

### Collect Posts
```

python -m app.collect_data

```

### Collect Users
```

python -m app.collect_users

```

### Collect Interactions
```

python -m app.collect_interactions

```

### Verify Data Counts
```

python -c "import sqlite3; c=sqlite3.connect('app.db'); print('posts=', c.execute('SELECT COUNT(*) FROM posts').fetchone(), 'users=', c.execute('SELECT COUNT(*) FROM users').fetchone(), 'interactions=', c.execute('SELECT COUNT(*) FROM interactions').fetchone())"

```

## Run the API
```

uvicorn app.main:app --reload

```

**Endpoints**
- `GET /` — Health check
- `GET /recommend/{user_id}?top_k=N` — Get top-N recommendations for a user

Example:
```

http://127.0.0.1:8000/recommend/1?top_k=5

```

Swagger UI:
```

http://127.0.0.1:8000/docs

```

## Testing with Postman
Import:
```

postman/video_recommendation_api.postman_collection.json

```
Requests included:
- Health Check
- Get Recommendations



