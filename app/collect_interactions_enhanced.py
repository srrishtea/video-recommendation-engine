import os
import time
import math
import requests
from typing import Dict, List, Tuple, Any, Optional
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models
from dotenv import load_dotenv

load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "https://api.socialverseapp.com")
FLIC_TOKEN = os.getenv("FLIC_TOKEN")

HEADERS = {"Flic-Token": FLIC_TOKEN} if FLIC_TOKEN else {}

ACTION_MAP = {
    "viewed": ("view", None),
    "liked": ("like", None),
    "inspired": ("bookmark", None),  
    "rated": ("rating", "rating_value"), 
}

def _get(url: str, params: dict = None) -> Any:
    r = requests.get(url, headers=HEADERS, params=params or {}, timeout=30)
    r.raise_for_status()
    return r.json()

def fetch_all(endpoint: str, page_param: str = "page", size_param: str = "page_size", page_size: int = 100) -> List[dict]:
    out = []
    page = 1
    while True:
        data = _get(f"{API_BASE}{endpoint}", params={page_param: page, size_param: page_size})
        items = data if isinstance(data, list) else data.get("results") or data.get("data") or []
        out.extend(items)
        # Stop if fewer than page_size returned
        if len(items) < page_size:
            break
        page += 1
        time.sleep(0.2)
    return out

def ensure_user_and_post_maps(db: Session) -> Tuple[Dict[str, int], Dict[str, int]]:
    # username -> user_id
    users = db.execute(select(models.User.id, models.User.username)).all()
    user_map = {u.username: u.id for u in (models.User(id=row[0], username=row[1]) for row in users)} if users else {}
    # external_id/slug -> post_id (adjust key based on what API returns)
    posts = db.execute(select(models.Post.id, models.Post.slug)).all()
    post_map = {slug: pid for pid, slug in posts}
    return user_map, post_map

def upsert_interactions(db: Session, rows: List[models.Interaction]):
    for r in rows:
        db.add(r)
    db.commit()

def collect():
    if not FLIC_TOKEN:
        raise RuntimeError("FLIC_TOKEN not set in environment")

    db: Session = SessionLocal()
    try:
        user_map, post_map = ensure_user_and_post_maps(db)

        # Endpoints (adjust to exact paths your API provides)
        viewed = fetch_all("/analytics/viewed-posts")
        liked = fetch_all("/analytics/liked-posts")
        inspired = fetch_all("/analytics/inspired-posts")
        rated = fetch_all("/analytics/rated-posts")

        bucket = []
        def enqueue(items: List[dict], action_key: str):
            i_type, value_key = ACTION_MAP[action_key]
            for it in items:
                username = it.get("username") or it.get("user") or it.get("user_name")
                post_slug = it.get("slug") or it.get("post_slug") or it.get("post", {}).get("slug")
                if not username or not post_slug:
                    continue
                user_id = user_map.get(username)
                post_id = post_map.get(post_slug)
                if not user_id or not post_id:
                    continue
                value = None
                if value_key:
                    raw = it.get(value_key) or it.get("rating") or it.get("score")
                    try:
                        value = float(raw) if raw is not None else None
                    except Exception:
                        value = None
                bucket.append(models.Interaction(user_id=user_id, post_id=post_id, type=i_type, value=value))

        enqueue(viewed, "viewed")
        enqueue(liked, "liked")
        enqueue(inspired, "inspired")
        enqueue(rated, "rated")

        if not bucket:
            print("No interactions to insert.")
            return

        print(f"Inserting {len(bucket)} interactions...")
        upsert_interactions(db, bucket)
        print("Done.")

    finally:
        db.close()

if __name__ == "__main__":
    collect()
