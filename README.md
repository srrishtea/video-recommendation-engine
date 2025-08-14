# Video Recommendation Engine

## Overview
A backend service that ingests video-related data from the Socialverse API (posts, users, interactions), stores it in SQLite via SQLAlchemy/Alembic, and serves personalized recommendations via FastAPI.

The system now supports:
- **Username-based recommendation endpoints**
- **Category, tag, or project_code-based filtering**
- **Cold start handling** via mood/tag fallback
- **Enhanced data collection** from multiple interaction endpoints
- **Hybrid recommendation logic** combining tags + interactions + popularity

---

## Tech Stack
- Python 3.10+
- FastAPI
- SQLAlchemy + Alembic
- SQLite (local dev; can be swapped for production DB)
- Requests, python-dotenv

---

## Features
- **Data collectors** for posts, users, interactions (real API + synthetic fallback)
- **Enhanced interaction collector**: pulls viewed, liked, inspired, and rated posts
- **Hybrid recommender**:
  - Content tag matching
  - Weighted interactions
  - Popularity boost
  - Seen penalty
- Username → User ID resolver for API requests
- Filtering by category, tag, or project_code
- Cold start: use mood/tag keywords if no interaction history

---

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
```

Copy `.env.example` → `.env`
Update:

FLIC_TOKEN=<your_flic_token>
API_BASE_URL=https://api.socialverseapp.com
DATABASE_URL=sqlite:///./app.db

```

### 5. Initialize Database
Run initial migrations:
```

alembic upgrade head

```

### 6. Add `project_code` Column (if not present)
```

alembic revision -m "add project_code to posts table"

# Edit migration file to:

# def upgrade():

# op.add_column('posts', sa.Column('project_code', sa.String(), nullable=True))

# def downgrade():

# op.drop_column('posts', 'project_code')

alembic upgrade head

```

---

## Data Ingestion

### Collect Posts
```

python -m app.collect_data

```

### Collect Users
```

python -m app.collect_users

```

### Collect Interactions (basic)
```

python -m app.collect_interactions

```

### Collect Interactions (enhanced — multiple endpoints)
```

python -m app.collect_interactions_enhanced

```

---

## Running the API
```

uvicorn app.main:app --reload

```

API will be available at:
```

http://127.0.0.1:8000
http://127.0.0.1:8000/docs  (Swagger UI)

```

---

## Endpoints

### Health Check
```

GET /

```

### Personalized Feed (User ID)
```

GET /recommend/{user_id}?top_k=N

```

### Personalized Feed (Username)
```

GET /feed/username?username=<username>\&top_k=N

```

### Category/Tag/Project Feed (Username)
```

GET /feed/category/username?username=<username>\&tag=<tag>\&top_k=N
GET /feed/category/username?username=<username>\&category=<category>\&top_k=N
GET /feed/category/username?username=<username>\&project_code=<code>\&top_k=N

```
At least **one** of `tag`, `category`, or `project_code` must be provided.

---

## Cold Start Recommendations
If the user has no interaction history:
- Pass a `mood` parameter (comma-separated tags) in `/feed/username`:
```

GET /feed/username?username=new_user\&mood=motivation,fitness\&top_k=5

```
This will seed recommendations based on mood/tags.

---

## Quick Test Without Postman

**Example using Python script:**
```

python - <<EOF
import requests
base = "http://127.0.0.1:8000"
print(requests.get(f"{base}/feed/username", params={"username": "alice", "top_k": 5}).json())
print(requests.get(f"{base}/feed/category/username", params={"username": "alice", "tag": "motivation", "top_k": 5}).json())
print(requests.get(f"{base}/feed/category/username", params={"username": "alice", "project_code": "EV", "top_k": 5}).json())
EOF

```

---

## Database Quick View Commands
Check tables:
```

python -c "import sqlite3; print([r for r in sqlite3.connect('app.db').execute(\"SELECT name FROM sqlite_master WHERE type='table'\")])"

```

Show first 5 posts:
```

python -c "import sqlite3, json; c=sqlite3.connect('app.db'); c.row_factory=lambda cur,row:{d:row[i] for i,d in enumerate(cur.description)}; print(json.dumps(list(c.execute('SELECT * FROM posts LIMIT 5')), indent=2))"



