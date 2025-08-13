import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI, HTTPException
from app.recommend import recommend_for_user

app = FastAPI(title="Video Recommender")

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/recommend/{user_id}")
def recommend(user_id: int, top_k: int = 5):
    try:
        recs = recommend_for_user(user_id=user_id, top_k=top_k)
        return {"user_id": user_id, "top_k": top_k, "results": recs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
