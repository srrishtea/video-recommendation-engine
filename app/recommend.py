import os, sys, math, json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.database import SessionLocal
from app import models

# Weights for interaction types
WEIGHTS = {
    "view": 0.2,
    "like": 1.0,
    "bookmark": 1.2,
    "rating": 1.5,  # multiplied by (value/5) if ratings are 1-5; adjust if your scale differs
}

def normalize_tags(tags):
    if not tags:
        return set()
    if isinstance(tags, str):
        try:
            tags = json.loads(tags)
        except Exception:
            tags = [t.strip() for t in tags.split(",") if t.strip()]
    return set([str(t).strip().lower() for t in tags if t is not None])

def get_user_profile(db: Session, user_id: int):
    """
    Build a simple user profile as a weighted tag counter from the user's interactions.
    """
    interactions = db.execute(
        select(models.Interaction, models.Post.tags)
        .join(models.Post, models.Post.id == models.Interaction.post_id)
        .where(models.Interaction.user_id == user_id)
    ).all()

    tag_weights = {}
    for inter, tags in interactions:
        w = WEIGHTS.get(inter.type, 0.0)
        if inter.type == "rating" and inter.value:
            # scale rating; if your ratings are 0-100, divide accordingly
            w *= float(inter.value) / 5.0 if inter.value <= 5 else float(inter.value) / 100.0
        for tag in normalize_tags(tags):
            tag_weights[tag] = tag_weights.get(tag, 0.0) + w

    return tag_weights  # dict tag -> weight

def score_post_for_user(db: Session, user_id: int, post: models.Post, user_tag_profile: dict):
    """
    Hybrid score:
    - content: overlap of post tags with user's weighted tag profile
    - popularity: small boost from post-level counts
    - interaction penalty: downweight posts the user already interacted with heavily
    """
    # Content similarity
    post_tags = normalize_tags(post.tags)
    content_score = sum(user_tag_profile.get(t, 0.0) for t in post_tags)

    # Popularity boost (log-scaled to avoid domination)
    pop = (post.view_count or 0) + 2*(post.upvote_count or 0) + 3*(post.bookmark_count or 0)
    popularity_score = math.log1p(pop) if pop > 0 else 0.0

    # Already seen penalty
    seen_weight = db.execute(
        select(func.count(models.Interaction.id))
        .where(models.Interaction.user_id == user_id, models.Interaction.post_id == post.id)
    ).scalar_one()
    penalty = 0.5 * seen_weight  # simple penalty per prior interaction type

    return content_score + 0.3 * popularity_score - penalty

def recommend_for_user(user_id: int, top_k: int = 5):
    db: Session = SessionLocal()
    try:
        # Build user tag profile
        tag_profile = get_user_profile(db, user_id)

        # Fetch candidate posts (all; for scale, you’d filter)
        posts = db.execute(select(models.Post)).scalars().all()
        if not posts:
            return []

        # Score each post
        scored = []
        for p in posts:
            s = score_post_for_user(db, user_id, p, tag_profile)
            scored.append((s, p))

        # Sort and return top_k
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [{
            "post_id": p.id,
            "title": p.title,
            "slug": p.slug,
            "score": round(s, 4),
            "tags": list(normalize_tags(p.tags)),
            "view_count": p.view_count,
            "upvote_count": p.upvote_count,
            "bookmark_count": p.bookmark_count,
            "average_rating": p.average_rating,
        } for s, p in scored[:top_k]]
        return top
    finally:
        db.close()

if __name__ == "__main__":
    # Quick manual test: change user_id as needed
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--user_id", type=int, required=True)
    parser.add_argument("--top_k", type=int, default=5)
    args = parser.parse_args()
    recs = recommend_for_user(args.user_id, args.top_k)
    print(recs)
