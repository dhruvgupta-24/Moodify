# Moodify: System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   MOODIFY SYSTEM FLOW                       │
└─────────────────────────────────────────────────────────────┘

[User Browser - React Frontend]
           │
           │ HTTP
           ▼
┌──────────────────────────────────────────┐
│    FastAPI Backend (Python)              │
│  ┌────────────────────────────────────┐  │
│  │ 1. Spotify Authentication (OAuth)  │  │
│  │ 2. Fetch Liked Songs               │  │
│  │ 3. Extract Audio Features          │  │
│  │ 4. Cache Features (DB)             │  │
│  │ 5. Classify Moods (Rule-based)    │  │
│  │ 6. Generate Recommendations       │  │
│  │ 7. Serve Playlists                │  │
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
           │
           │ SQL
           ▼
    ┌──────────────────┐
    │   SQLite DB      │
    │  ┌────────────┐  │
    │  │ Users      │  │
    │  │ Tracks     │  │
    │  │ Features   │  │
    │  │ Moods      │  │
    │  │ Recom.     │  │
    │  └────────────┘  │
    └──────────────────┘
           │
           │ API Calls
           ▼
    ┌──────────────────┐
    │ Spotify Web API  │
    └──────────────────┘
```

## Component Architecture

### 1. Frontend (React)
- **Role**: User interface for mood selection, playlist display, recommendations
- **Pages**:
  - `/`: Mood selector (buttons: Study, Sleep, Gym, Chill)
  - `/playlist/:mood`: Display tracks for selected mood with explanations
  - `/recommendations`: Show recommended tracks with similarity scores
- **State Management**: React hooks (useState, useContext)
- **API Communication**: Axios/Fetch for HTTP calls to backend

### 2. Backend (FastAPI)
- **Role**: Core business logic, Spotify integration, mood classification, recommendations
- **Key Modules**:
  - `auth.py`: Spotify OAuth flow, token management
  - `spotify_client.py`: Spotify API wrapper (get liked songs, audio features)
  - `mood_classifier.py`: Rule-based mood classification engine
  - `recommender.py`: Cosine similarity-based recommendation engine
  - `models.py`: SQLAlchemy/Pydantic models
  - `database.py`: SQLite connection, migrations
  - `routes/`: API endpoints (auth, tracks, moods, recommendations)

### 3. Database (SQLite)
- **Role**: Persistent storage of user data, tracks, features, mood mappings
- **Tables**:
  - `users`: user_id, spotify_uri, access_token, refresh_token, created_at
  - `tracks`: user_id, track_id, title, artist, popularity, uri
  - `audio_features`: track_id, energy, tempo, valence, acousticness, loudness, danceability
  - `mood_classifications`: track_id, mood, confidence, created_at
  - `recommendations`: user_id, seed_track_id, recommended_track_id, similarity_score, reason

### 4. Spotify Web API Integration
- **OAuth 2.0**: Authorization Code flow
- **Endpoints Used**:
  - `GET /v1/me/tracks`: Fetch liked songs (paginated, max 50/request)
  - `GET /v1/audio-features`: Batch fetch audio features (max 100/request)
  - `GET /v1/search`: Find recommendations using keywords

## Data Flow

### Flow 1: Initial Onboarding
1. User clicks "Login with Spotify"
2. Backend initiates OAuth flow
3. User grants permissions
4. Backend receives access_token + refresh_token
5. Backend fetches all liked songs
6. For each song, fetch audio features
7. Cache everything in SQLite
8. Redirect to mood selector

### Flow 2: Mood Selection
1. User selects mood (e.g., "Study")
2. Frontend calls `/api/playlists/{mood}`
3. Backend queries DB: Find all tracks with mood == "Study"
4. Backend returns: [Track(id, title, artist, mood, reason)]
5. Frontend displays playlist with explanations

### Flow 3: Get Recommendations
1. User clicks "Get Recommendations"
2. Frontend calls `/api/recommendations/{mood}`
3. Backend:
   - Gets tracks in selected mood
   - Computes average audio feature profile
   - Searches Spotify for similar tracks
   - Filters out existing liked songs
   - Ranks by similarity + popularity balance
   - Returns top 10 with explanations
4. Frontend displays with reasons (e.g., "Similar energy and tempo to your study playlist")

## Mood Classification Algorithm

### Rule-Based Thresholds

Four moods defined by audio feature ranges:

**STUDY / FOCUS**
- Energy: 0.4-0.7 (medium, sustained)
- Tempo: 90-130 BPM (moderate pace, aids focus)
- Valence: 0.2-0.6 (not too cheerful, not sad)
- Acousticness: 0.3-0.9 (can be acoustic or electronic)
- Danceability: 0.2-0.5 (not distracting)
- Loudness: -8 to -4 dB (softer, won't startle)

**SLEEP / RELAX**
- Energy: 0.0-0.4 (very low)
- Tempo: 60-100 BPM (slow, calming)
- Valence: 0.0-0.5 (neutral to slightly sad)
- Acousticness: 0.3-1.0 (any, but acoustic preferred)
- Danceability: 0.0-0.3 (very low)
- Loudness: -15 to -6 dB (very soft)

**GYM / HIGH ENERGY**
- Energy: 0.7-1.0 (high)
- Tempo: 120-200 BPM (fast, energizing)
- Valence: 0.5-1.0 (happy, upbeat)
- Acousticness: 0.0-0.5 (electronic preferred)
- Danceability: 0.7-1.0 (very high)
- Loudness: -4 to +2 dB (loud, impactful)

**CHILL**
- Energy: 0.3-0.6 (low to medium)
- Tempo: 80-120 BPM (relaxed)
- Valence: 0.3-0.8 (happy, neutral, or melancholic)
- Acousticness: 0.2-1.0 (any)
- Danceability: 0.4-0.7 (medium)
- Loudness: -8 to -3 dB (moderate)

### Classification Logic
```python
def classify_mood(features: AudioFeatures) -> (str, float):
    """
    Classify a track into a mood with confidence score.
    Returns: (mood_name, confidence)
    
    Confidence = average of normalized feature matches.
    Range: 0.0 (no match) to 1.0 (perfect match)
    
    If confidence < 0.5 for all moods, label as "UNCLASSIFIED"
    """
    scores = {
        "study": score_mood(features, STUDY_THRESHOLDS),
        "sleep": score_mood(features, SLEEP_THRESHOLDS),
        "gym": score_mood(features, GYM_THRESHOLDS),
        "chill": score_mood(features, CHILL_THRESHOLDS),
    }
    best_mood = max(scores, key=scores.get)
    return best_mood, scores[best_mood]

def score_mood(features, thresholds) -> float:
    """
    Calculate how well features match mood thresholds.
    For each feature:
      - If in range: score = 1.0
      - If outside: score = 1.0 - (distance_from_range / range_size)
    Average all feature scores.
    """
    feature_scores = []
    for feature_name, (min_val, max_val) in thresholds.items():
        actual = getattr(features, feature_name)
        if min_val <= actual <= max_val:
            feature_scores.append(1.0)
        else:
            # Penalty for being outside range
            range_size = max_val - min_val
            distance = max(min_val - actual, actual - max_val, 0)
            score = max(0, 1.0 - (distance / range_size))
            feature_scores.append(score)
    return sum(feature_scores) / len(feature_scores)
```

## Recommendation Algorithm

### Step-by-Step Process

1. **Get Seed Profile** (for selected mood)
   - Query DB: All tracks with mood == selected_mood
   - Compute average audio features across these tracks
   - This is the "mood centroid"

2. **Define Search Criteria**
   - Base filters from mood centroid (±0.1 range on energy, valence, etc.)
   - Convert to Spotify search parameters

3. **Fetch Candidate Tracks**
   - Call Spotify search with filters
   - Exclude all tracks already in user's liked songs
   - Get top 50 candidates

4. **Compute Similarity**
   - For each candidate, compute cosine similarity to mood centroid
   - Use audio features: [energy, tempo, valence, acousticness, danceability]
   - Formula: similarity = dot_product(candidate, centroid) / (||candidate|| * ||centroid||)

5. **Balance Popularity**
   - Tracks with popularity >= 60: weight = similarity
   - Tracks with popularity < 60: weight = similarity * 1.2 (boost underhyped)
   - Sort by weight descending

6. **Return Top Results**
   - Return top 10-15 with scores and explanations
   - Explanation: "Similar energy (0.75/1.0) and tempo (0.82/1.0) to your study playlist"

### Why This Approach?

- **Explainable**: Each feature contributes to the score, user sees why
- **Balanced**: Doesn't just recommend hits; finds hidden gems
- **Fast**: Cosine similarity is O(n*m) where n = features, m = candidates (both small)
- **Scalable**: Can handle 1000+ liked songs without slowdown

## API Endpoints

### Authentication
- `POST /api/auth/login`: Initiate Spotify OAuth
- `GET /api/auth/callback`: OAuth callback handler
- `POST /api/auth/refresh`: Refresh access token

### Tracks Management
- `GET /api/tracks/sync`: Fetch & cache all liked songs
- `GET /api/tracks`: Get all cached tracks with moods

### Mood-Based Playback
- `GET /api/playlists/{mood}`: Get all tracks for a mood with explanations
- `GET /api/playlists`: Get all moods and track counts

### Recommendations
- `GET /api/recommendations/{mood}`: Get 10-15 recommended tracks for mood

### User
- `GET /api/user/profile`: Get user info (name, total tracks, last sync)
- `GET /api/user/stats`: Get mood distribution stats

## Database Design Decisions

1. **SQLite**: Lightweight, no server needed, perfect for resume project
2. **No user auth on backend**: Spotify tokens are tied to users; could add if needed
3. **Feature caching**: Avoids re-fetching from Spotify (rate limits: 429)
4. **Mood confidence**: Track how confident the classification is
5. **Recommendation reasons**: Store feature scores for explainability

## Deployment Considerations

1. **Development**: FastAPI dev server, SQLite on local disk
2. **Production**: Use PostgreSQL for scalability, Gunicorn + Nginx, store tokens securely
3. **Caching**: Implement Redis for feature cache if scaling
4. **Rate Limits**: Spotify API has rate limits; implement exponential backoff

## Key Assumptions

1. **No user authentication needed** on backend (Spotify handles it)
2. **Mood classification is deterministic** (same track always same mood)
3. **Recommendation updates weekly** (can refresh with button)
4. **Small to medium library** (tested with ~500 songs)
5. **User has typical internet connection** (no offline support)

---

**Next Steps**: Implement database schema, then mood classifier, then backend routes, then frontend.
