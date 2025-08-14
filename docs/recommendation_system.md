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
  - Viewed posts (`/posts/view`)
  - Liked posts (`/posts/like`)
  - Inspired posts (`/posts/inspire`)
  - Rated posts (`/posts/rating`)

### 2.2 Database Management
- **SQLite** database configured via SQLAlchemy ORM.
- **Alembic** handles migrations to keep schema in sync, including `project_code` column addition.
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
3. **Popularity boosting** — promotes trending content.
4. **Cold start handling** — mood-based recommendations for new users.

### 3.2 Scoring Algorithm

#### Step 1: Build User Profile
- Aggregate tags from posts the user has interacted with.
- Weight tags based on interaction type:
  - `view` = 0.2
  - `like` = 1.0
  - `bookmark/inspired` = 1.2
  - `rating` = rating_value * 0.5

#### Step 2: Score Candidate Posts
- **Content score**: Sum of matching tag weights between user profile and post tags.
- **Popularity boost**: `log(1 + view_count + upvote_count + bookmark_count)`.
- **Seen penalty**: Reduce score by 50% if user already interacted with the post.

#### Step 3: Cold Start Handling
- If user has no interaction history, use `mood` parameter (comma-separated tags).
- If no `mood` provided, default to popular content with broad-interest tags.
- Example: `mood=motivation,fitness` seeds recommendations with those tags.

#### Step 4: Filtering & Ranking
- Apply filters (`project_code`, `category`, `tag`) before scoring.
- Sort posts by final score in descending order.
- Return top-K results.

---

## 4. Enhanced Data Collection

### 4.1 Interaction Endpoints
The system collects interaction data from multiple Socialverse API endpoints:

```http
GET /posts/view?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if
GET /posts/like?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if
GET /posts/inspire?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if
GET /posts/rating?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if
```

### 4.2 Synthetic Fallback
When real interaction APIs are unavailable:
- Generate synthetic interactions based on post engagement metrics.
- Randomly assign interactions to users proportional to post popularity.
- Ensures recommendation logic remains testable during development.

---

## 5. API Endpoints

### 5.1 Health Check
```http
GET /
```
Returns `{"status": "ok"}`.

### 5.2 Main Recommendation Endpoint
```http
GET /feed?username={username}&top_k={N}&project_code={code}&category={cat}&tag={tag}
```

**Parameters:**
- `username` (required) — User's username
- `top_k` (optional, default=5) — Number of recommendations (1-100)
- `project_code` (optional) — Filter by project code
- `category` (optional) — Filter by content category
- `tag` (optional) — Filter by content tags

**Behavior:**
- No filters → Personalized feed based on user history
- With filters → Filtered recommendations within specified criteria

**Examples:**
```http
GET /feed?username=alice&top_k=5
GET /feed?username=alice&project_code=EV&top_k=5
GET /feed?username=alice&tag=motivation&top_k=5
GET /feed?username=alice&category=wellness&tag=fitness&top_k=10
```

### 5.3 Legacy Endpoint (Backward Compatibility)
```http
GET /recommend/{user_id}?top_k=N
```
Supports existing integrations using user IDs instead of usernames.

---

## 6. Cold Start Problem Solution

### 6.1 New User Scenarios
For users with no interaction history, the system provides:

1. **Mood-based recommendations**: Uses broad category tags
2. **Popular content**: Trending posts across all categories
3. **Diverse sampling**: Ensures variety in initial recommendations

### 6.2 Implementation
```python
def handle_cold_start(username: str, mood: str = None, category: str = None):
    if mood:
        # Use mood tags for content matching
        mood_tags = mood.split(',')
        return get_posts_by_tags(mood_tags)
    elif category:
        # Return popular posts in category
        return get_popular_posts_by_category(category)
    else:
        # Default to general popular content
        return get_popular_posts()
```

---

## 7. Database Schema

### 7.1 Core Tables

#### Posts Table
```sql
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    slug VARCHAR UNIQUE,
    title VARCHAR,
    tags JSON,
    category VARCHAR,
    project_code VARCHAR,
    view_count INTEGER,
    upvote_count INTEGER,
    rating_count INTEGER,
    average_rating FLOAT,
    created_at_ms BIGINT
);
```

#### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR UNIQUE,
    name VARCHAR,
    created_at_ms BIGINT
);
```

#### Interactions Table
```sql
CREATE TABLE interactions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    post_id INTEGER,
    interaction_type VARCHAR,
    rating INTEGER,
    created_at_ms BIGINT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (post_id) REFERENCES posts(id)
);
```

---

## 8. Performance Considerations

### 8.1 Optimization Strategies
- **Caching**: User profiles and popular posts cached in memory
- **Indexing**: Database indexes on `username`, `category`, `project_code`, `tags`
- **Pagination**: Large result sets handled with cursor-based pagination
- **Async Processing**: Data collection runs asynchronously

### 8.2 Scalability
- **Database**: SQLite suitable for development; PostgreSQL recommended for production
- **Caching Layer**: Redis integration for distributed caching
- **Load Balancing**: Horizontal scaling with multiple API instances

---

## 9. Future Enhancements

### 9.1 Machine Learning Improvements
- **Deep Learning**: Neural collaborative filtering with embeddings
- **Real-time Learning**: Online learning from user feedback
- **A/B Testing**: Multiple algorithm variants for performance comparison

### 9.2 Feature Additions
- **Social Recommendations**: Friend-based recommendations
- **Temporal Patterns**: Time-aware recommendation scoring
- **Multi-modal Content**: Image and text content analysis
- **Recommendation Explanations**: Why a post was recommended

---

## 10. Conclusion

This recommendation engine provides a robust foundation with:

✅ **Username-based API** meeting assignment requirements  
✅ **Hybrid algorithm** combining content and collaborative filtering  
✅ **Cold start handling** for new users  
✅ **Enhanced data collection** from multiple interaction endpoints  
✅ **Flexible filtering** by project_code, category, and tags  
✅ **Scalable architecture** ready for production deployment  

The system successfully addresses the core requirements while providing extensibility for future improvements and advanced recommendation strategies.
