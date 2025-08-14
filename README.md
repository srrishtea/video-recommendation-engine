# Video Recommendation Engine

A sophisticated recommendation system that suggests personalized video content based on user preferences and engagement patterns using hybrid recommendation algorithms.

## 🎯 Project Overview

This project implements a video recommendation system that:
- Delivers personalized content recommendations via FastAPI
- Handles cold start problems using mood-based recommendations  
- Utilizes hybrid algorithms combining content filtering and collaborative filtering
- Integrates with Socialverse API for real-time data collection
- Implements efficient data caching with SQLite database

## 🛠️ Technology Stack

- **Backend**: FastAPI
- **Database**: SQLite + SQLAlchemy + Alembic
- **API Documentation**: Swagger/OpenAPI
- **Data Processing**: Pandas, NumPy
- **HTTP Client**: Requests
- **Environment**: Python 3.10+

## 📋 Prerequisites

- Python 3.10 or higher
- Virtual environment (recommended)
- Flic Token for API access

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/video-recommendation-assignment.git
cd video-recommendation-assignment
```

### 2. Set Up Virtual Environment (Windows)
```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```cmd
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:
```env
FLIC_TOKEN=flic_11d3da28e403d182c36a3530453e290add87d0b4a40ee50f17611f180d47956f
API_BASE_URL=https://api.socialverseapp.com
DATABASE_URL=sqlite:///./app.db
```

### 5. Initialize Database
```cmd
alembic upgrade head
```

### 6. Collect Initial Data
```cmd
# Collect posts
python -m app.collect_data

# Collect users  
python -m app.collect_users

# Collect basic interactions
python -m app.collect_interactions

# Collect enhanced interactions (view, like, inspire, rating)
python -m app.collect_interactions_enhanced
```

### 7. Start the Server
```cmd
uvicorn app.main:app --reload
```

The API will be available at:
- **API Base**: http://127.0.0.1:8000
- **Interactive Docs**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## 📊 API Endpoints

### Core Recommendation Endpoints

#### Get Personalized Feed (Main Endpoint)
```http
GET /feed?username={username}&top_k={top_k}&project_code={project_code}&category={category}&tag={tag}
```

**Parameters:**
- `username` (required): Username for recommendations
- `top_k` (optional, default=5): Number of recommendations (1-100)
- `project_code` (optional): Filter by project code
- `category` (optional): Filter by content category  
- `tag` (optional): Filter by content tags

**Examples:**
```http
GET /feed?username=alice&top_k=10
GET /feed?username=bob&category=motivation&top_k=5
GET /feed?username=charlie&project_code=EV&top_k=8
GET /feed?username=diana&tag=fitness&top_k=6
```

#### Legacy User ID Endpoint (Backward Compatibility)
```http
GET /recommend/{user_id}?top_k={top_k}
```

### Health Check
```http
GET /
```

## 🔄 Data Collection APIs (Internal Use)

The system collects data from these Socialverse API endpoints:

### Interaction Data Collection
- **Viewed Posts**: `/posts/view?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if`
- **Liked Posts**: `/posts/like?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if`
- **Inspired Posts**: `/posts/inspire?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if`
- **Rated Posts**: `/posts/rating?page=1&page_size=1000&resonance_algorithm=resonance_algorithm_cjsvervb7dbhss8bdrj89s44jfjdbsjd0xnjkbvuire8zcjwerui3njfbvsujc5if`

### Content Data Collection
- **All Posts**: `/posts/summary/get?page=1&page_size=1000` (requires Flic-Token header)
- **All Users**: `/users/get_all?page=1&page_size=1000` (requires Flic-Token header)

## 🔐 Authorization

All external API calls require the Flic-Token header:
```http
Flic-Token: flic_11d3da28e403d182c36a3530453e290add87d0b4a40ee50f17611f180d47956f
```

## 🧠 Recommendation Algorithm

The system uses a hybrid approach combining:

1. **Content-Based Filtering**: Tag similarity and category matching
2. **Collaborative Filtering**: User interaction patterns (view, like, inspire, rate)
3. **Popularity Boost**: Trending content promotion
4. **Cold Start Handling**: Mood-based recommendations for new users
5. **Filtering**: Support for project_code, category, and tag filters

### Cold Start Problem Solution
For users with no interaction history, the system:
- Uses mood-based tag matching
- Provides popular content in requested categories
- Gradually learns preferences through interactions

## 🧪 Testing the API

### Using Python Requests
```python
import requests

base_url = "http://127.0.0.1:8000"

# Test basic feed
response = requests.get(f"{base_url}/feed", params={
    "username": "alice",
    "top_k": 5
})
print(response.json())

# Test category filtering
response = requests.get(f"{base_url}/feed", params={
    "username": "bob", 
    "category": "motivation",
    "top_k": 3
})
print(response.json())
```

### Using cURL
```bash
# Basic recommendation
curl "http://127.0.0.1:8000/feed?username=alice&top_k=5"

# Category-based recommendation  
curl "http://127.0.0.1:8000/feed?username=bob&category=motivation&top_k=3"

# Project code filtering
curl "http://127.0.0.1:8000/feed?username=charlie&project_code=EV&top_k=8"
```

## 📁 Project Structure

```
video-recommendation-assignment/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── database.py                # Database configuration
│   ├── models.py                  # SQLAlchemy models
│   ├── recommend.py               # Recommendation logic
│   ├── collect_data.py            # Post collection
│   ├── collect_users.py           # User collection
│   ├── collect_interactions.py    # Basic interactions
│   └── collect_interactions_enhanced.py  # Enhanced interactions
├── alembic/                       # Database migrations
├── docs/                          # Documentation
├── postman/                       # Postman collection
├── requirements.txt               # Dependencies
├── .env                          # Environment variables
└── README.md                     # This file
```

## 📋 Database Schema

### Core Tables
- **posts**: Video content with metadata
- **users**: User profiles and preferences  
- **interactions**: User engagement data (view, like, inspire, rate)
- **post_tags**: Many-to-many relationship for tags

## 🔍 Troubleshooting

### Common Issues

1. **"Module not found" errors**
   ```cmd
   # Ensure you're in the project root and virtual environment is activated
   cd video-recommendation-assignment
   venv\Scripts\activate
   ```

2. **Database connection errors**
   ```cmd
   # Recreate database
   alembic upgrade head
   ```

3. **API token errors**
   ```cmd
   # Verify .env file has correct FLIC_TOKEN
   ```

### Database Quick Commands

Check tables:
```cmd
python -c "import sqlite3; print([r[0] for r in sqlite3.connect('app.db').execute('SELECT name FROM sqlite_master WHERE type=\"table\"')])"
```

View posts count:
```cmd
python -c "import sqlite3; print('Posts:', sqlite3.connect('app.db').execute('SELECT COUNT(*) FROM posts').fetchone()[0])"
```

## ✅ Features Checklist

- ✅ FastAPI backend with Swagger documentation
- ✅ Username-based recommendation endpoints
- ✅ Category, tag, and project_code filtering
- ✅ Cold start problem handling
- ✅ Enhanced interaction data collection
- ✅ Hybrid recommendation algorithm
- ✅ Database migrations with Alembic
- ✅ Comprehensive error handling
- ✅ Postman collection for testing
- ✅ Docker support (optional)

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Ensure all dependencies are installed correctly
4. Verify environment variables are set properly

## 🎯 Next Steps

1. **Scale**: Replace SQLite with PostgreSQL for production
2. **Cache**: Add Redis for recommendation caching
3. **ML**: Implement deep learning models for better predictions
4. **Analytics**: Add recommendation performance tracking
5. **Real-time**: Implement WebSocket for live recommendations

---

**Note**: This system is designed for the Socialverse platform and uses their API structure for content and user data.
