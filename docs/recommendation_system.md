# **\# Recommendation System - Technical Overview**

**\#\# 1. Introduction**
This document explains the design and working of the Video Recommendation Engine implemented in this project.  
The goal is to recommend personalized video content to users based on historical interactions and content similarity.

---

**\#\# 2. Data Flow Overview**

**\#\#\# 2.1 Data Collection**
Data is ingested from the Socialverse API through three dedicated scripts:

- **\*\*collect\_data.py\*\*** — Fetches posts along with metadata (title, tags, counts, etc.).
- **\*\*collect\_users.py\*\*** — Fetches registered users.
- **\*\*collect\_interactions.py\*\*** — Fetches user–post interactions.  
  *\*If the real API endpoint is not available, synthetic interactions are generated from post engagement counts.\**

**\#\#\# 2.2 Database Management**

- **\*\*SQLite\*\*** database configured via SQLAlchemy ORM.
- **\*\*Alembic\*\*** handles migrations — ensures schema consistency.
- Three main tables:
  - \`posts\` — Stores post details and metrics.
  - \`users\` — Stores user identifiers and profile info.
  - \`interactions\` — Records user actions on posts (view, like, bookmark, rating).

---

**\#\# 3. Recommendation Logic**

**\#\#\# 3.1 Approach**
A **\*\*hybrid recommendation system\*\*** combining:

1. **\*\*Content-based filtering\*\*** using post tags and metadata.
2. **\*\*Interaction-based scoring\*\*** from user activity history.

**\#\#\# 3.2 Steps**

1. **\*\*Build User Profile\*\***  
   - Aggregate all tags from the posts a user has interacted with.
   - Weight each tag based on interaction type:  
     e.g., view = 0.2, like = 1.0, bookmark = 1.2, rating = scaled weight.
2. **\*\*Score Candidate Posts\*\***  
   - Content match score: sum of weights for matching tags.
   - Popularity boost: based on engagement counts (log-scaled).
   - Seen penalty: reduce score for posts already heavily interacted with.
3. **\*\*Sort \& Select\*\***  
   - Sort posts by final score in descending order.
   - Return top-N as recommendations.

---

**\#\# 4. Synthetic Interactions (Fallback Mode)**
When the interactions API returns a 404 or no data:

- For each post, randomly select a small number of users.
- Create interactions (view, like, bookmark, rating) derived from the post’s engagement stats.
- Purpose: Allows recommendation logic to work without blocking development.

---

**\#\# 5. API Endpoints**

**\#\#\# 5.1 Health Check**
\`GET /\`  
Verifies service health.

**\#\#\# 5.2 Get Recommendations**
\`GET /recommend/{user\_id}?top\_k=N\`  
Returns top-N recommended posts for a given user.

Response fields include:

- post\_id, title, tags
- engagement counts (view\_count, upvote\_count, bookmark\_count)
- hybrid score.

---

**\#\# 6. Extensibility**
Possible future improvements:

- Replace SQLite with a production-grade database.
- Replace synthetic data with real-time tracking events.
- Implement collaborative filtering with embeddings / deep learning.
- Add category/mood-based filters for cold start scenarios.

---

**\#\# 7. Conclusion**
This recommendation engine provides a functioning baseline with hybrid scoring, real or synthetic data collection, and a clean FastAPI interface.  
It meets the assignment requirements and can be extended for more complex recommendation strategies.updat this docs aswell

Got it ✅ —
you want me to **update your `docs/recommendation_system.md`** so it matches your **final codebase**, including the changes we’ve made:

- **Username-based `/feed` endpoint**
- **Single entry point with optional `project_code` / `category` / `tag` filters**
- **Cold start mood-based recommendations**
- **Enhanced interaction data collection** (view, like, inspired, rating)
- **Project_code DB column + migration**

Here’s the **updated Technical Overview** — you can replace your existing file with this:

***

```markdown
# Recommendation System - Technical Overview

## 1. Introduction
This document explains the design and working of the Video Recommendation Engine implemented in this project.  
The goal is to recommend personalized video content to users based on historical interactions, content similarity, and optional filters such as category, tags, or project codes.

---

## 2. Data Flow Overview

### 2.1 Data Collection
Data is ingested from the Socialverse API using these scripts:

- **collect_data.py** — Fetches posts along with metadata (title, tags, counts, etc.).
- **collect_users.py** — Fetches registered users.
- **collect_interactions.py** — Fetches user–post interactions.  
  *If the API endpoint is unavailable, synthetic interactions are generated from post engagement counts.*
- **collect_interactions_enhanced.py** — Extended collector for multiple endpoints:
  - Viewed posts
  - Liked posts
  - Inspired posts
  - Rated posts

### 2.2 Database Management
- **SQLite** database configured via SQLAlchemy ORM.
- **Alembic** handles migrations to keep schema in sync, e.g., `project_code` column addition.
- Main tables:
  - `posts` — Post details, engagement metrics, tags, optional category/project_code.
  - `users` — User identifiers and usernames.
  - `interactions` — User actions (view, like, bookmark/inspire, rating).

---

## 3. Recommendation Logic

### 3.1 Approach
A **hybrid recommendation system** combining:
1. **Content-based filtering** — uses overlap of tags between user history and posts.
2. **Interaction-based scoring** — weights based on user action types and ratings.

### 3.2 Scoring Steps
1. **Build User Profile**
   - Aggregate tags from posts the user has interacted with.
   - Weight tags based on interaction:
     - view = 0.2
     - like = 1.0
     - bookmark/inspired = 1.2
     - rating = scaled weight
2. **Score Candidate Posts**
   - **Content score**: Sum of matching tag weights.
   - **Popularity boost**: log-scaled count of views/upvotes/bookmarks.
   - **Seen penalty**: Reduce score if already heavily interacted with.
3. **Cold Start Handling**
   - If user has no interactions, accept an optional `mood` (comma-separated tags) to seed recommendations.
   - If no `mood` is passed, default to weights for broad-interest tags like `motivation`, `wellness`.
4. **Sort & Select**
   - Order posts by final score, return top-K results.

---

## 4. Synthetic Interactions (Fallback)
When the real interactions API is unavailable:
- Randomly assign a limited set of user–post interactions based on engagement metrics.
- Ensures recommendation logic is testable end-to-end without real data.

---

## 5. API Endpoints

### 5.1 Health Check
```

GET /

```
Returns `{ "status": "ok" }`.

### 5.2 Main Recommendation Endpoint
```

GET /feed?username={username}\&top_k={N}\&project_code={code}\&category={cat}\&tag={tag}\&mood={moods}

```
- **username** (required) — User's username.
- **top_k** (optional) — Number of recommendations (default `5`).
- **project_code**, **category**, **tag** — Optional filters.
- **mood** — Comma-separated tags for cold start.

**Behaviour:**
- No filter → Personalized feed.
- Any filter → Filtered recommendations.

Example:
```

/feed?username=alice\&top_k=5
/feed?username=alice\&project_code=EV\&top_k=5
/feed?username=alice\&tag=motivation\&top_k=5
/feed?username=new_user\&mood=motivation,fitness

```

### 5.3 Legacy Endpoint (User ID-based)
```

GET /recommend/{user_id}?top_k=N

```
Provided for backwards compatibility.

---

## 6. Extensibility
Future enhancements:
- Move from SQLite to a production DB.
- Replace synthetic interactions with real-time tracking.
- Add collaborative filtering with embeddings/deep learning.
- Improve category & mood taxonomy for better cold start coverage.

---

## 7. Conclusion
This recommendation engine supports:
- Username-based and filtered recommendations (`project_code`, `category`, `tag`)
- Cold start handling with moods
- Enhanced interaction data ingestion

It meets the assignment requirements and provides a foundation for future upgrades.

