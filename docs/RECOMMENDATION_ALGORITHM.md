# Recommendation Algorithm - Step-by-Step Explanation

## Overview

Moodify recommends new songs (NOT in the user's liked songs) based on **cosine similarity** to the selected mood's audio feature profile. The algorithm balances:

1. **Similarity**: Features match the user's mood preference
2. **Popularity**: Mix of mainstream hits and underhyped gems
3. **Explainability**: Each recommendation includes reasons

---

## Algorithm Steps

### Step 1: Get Mood Centroid (Seed Profile)

**Goal**: Define the "typical" audio feature profile for the selected mood

**Inputs**:
- `selected_mood`: str (e.g., "study")
- Database access

**Process**:
```python
1. Query database: Find all tracks where mood == selected_mood
2. For each feature in [energy, tempo, valence, acousticness, danceability]:
     Calculate MEAN of that feature across all tracks
3. Return centroid = {
     energy: mean_energy,
     tempo: mean_tempo,
     valence: mean_valence,
     acousticness: mean_acousticness,
     danceability: mean_danceability
   }
```

**Example**: Study Mood Centroid
```
User has 120 songs classified as "study"

Centroid = {
  energy: 0.52,           (average: studied tracks range 0.40-0.70)
  tempo: 108,             (average BPM across study tracks)
  valence: 0.41,          (slightly melancholic or neutral)
  acousticness: 0.61,     (blend of acoustic and electronic)
  danceability: 0.35,     (low, focused music)
}
```

---

### Step 2: Define Search Criteria

**Goal**: Filter Spotify search to candidates within mood boundaries

**Inputs**:
- Mood centroid from Step 1
- Mood thresholds (from mood_classifier.py)

**Process**:
```python
1. For each feature, use the mood's min/max thresholds as search bounds
2. Spotify API search parameters:
     - Genre keywords based on mood (e.g., "study" → "ambient, lo-fi, chillhop")
     - Audio feature ranges (via Spotify search filters if available)
     - Exclude user's existing liked songs
     - Limit: fetch top 50-100 candidates
```

**Example**: Study Mood Search
```
Spotify Search Query:
  genres: "ambient, lo-fi, chillhop, indie, instrumental"
  tempo_min: 85, tempo_max: 135
  energy_min: 0.3, energy_max: 0.8
  valence_min: 0.1, valence_max: 0.7
  
  Exclude track IDs: [all 120 study tracks already liked]
  
  Return: Top 50 candidates
```

**Note**: Spotify doesn't support all audio feature filters in search API. So:
1. Search using genre + basic filters
2. Post-process to enforce all audio feature ranges in Step 4

---

### Step 3: Fetch Candidate Tracks

**Goal**: Get full audio features for all candidates

**Inputs**:
- 50 candidate track IDs from Spotify search

**Process**:
```python
1. Call Spotify API: GET /v1/audio-features (batch, max 100)
2. Store features for each candidate
3. Also fetch: popularity score, title, artist
```

**Output**: List of candidates with complete feature data

---

### Step 4: Compute Cosine Similarity

**Goal**: Score each candidate's similarity to the mood centroid

**Formula**:

$$\text{cosine\_similarity}(A, B) = \frac{A \cdot B}{||A|| \times ||B||}$$

Where:
- $A$ = candidate's normalized feature vector
- $B$ = centroid's normalized feature vector
- $A \cdot B$ = dot product (sum of element-wise multiplications)
- $||A||$ = magnitude/norm of vector A

**Features Used** (5-dimensional vector):
```
normalized_energy, normalized_tempo, normalized_valence, 
normalized_acousticness, normalized_danceability
```

**Normalization**: Scale each feature to [0, 1] range
```python
def normalize(value, feature_name):
    if feature_name == "tempo":
        # Tempo: 40-200 BPM range for music
        return (value - 40) / (200 - 40)
    elif feature_name in ["energy", "valence", "acousticness", "danceability"]:
        # Already 0-1 in Spotify data
        return value
```

**Example Calculation**:

**Centroid (Study)**:
```
energy: 0.52, tempo: 108, valence: 0.41, acousticness: 0.61, danceability: 0.35

Normalized:
E = 0.52, T = (108-40)/160 = 0.425, V = 0.41, A = 0.61, D = 0.35
Centroid vector = [0.52, 0.425, 0.41, 0.61, 0.35]
Magnitude = sqrt(0.52² + 0.425² + 0.41² + 0.61² + 0.35²) 
          = sqrt(0.27 + 0.18 + 0.168 + 0.372 + 0.122) 
          = sqrt(1.122) ≈ 1.059
```

**Candidate**: "Coffee Shop Study Beats"
```
energy: 0.48, tempo: 95, valence: 0.38, acousticness: 0.72, danceability: 0.31

Normalized:
E = 0.48, T = (95-40)/160 = 0.344, V = 0.38, A = 0.72, D = 0.31
Candidate vector = [0.48, 0.344, 0.38, 0.72, 0.31]
Magnitude = sqrt(0.48² + 0.344² + 0.38² + 0.72² + 0.31²)
          = sqrt(0.230 + 0.118 + 0.144 + 0.518 + 0.096)
          = sqrt(1.106) ≈ 1.052
```

**Dot Product**:
```
[0.52, 0.425, 0.41, 0.61, 0.35] · [0.48, 0.344, 0.38, 0.72, 0.31]
= 0.52×0.48 + 0.425×0.344 + 0.41×0.38 + 0.61×0.72 + 0.35×0.31
= 0.250 + 0.146 + 0.156 + 0.439 + 0.109
= 1.100
```

**Cosine Similarity**:
```
similarity = 1.100 / (1.059 × 1.052) = 1.100 / 1.114 ≈ 0.987 ⭐
```

**Interpretation**: 0.987 out of 1.0 = Excellent similarity to study mood!

---

### Step 5: Balance Popularity (Hybrid Scoring)

**Goal**: Recommend both hits AND hidden gems

**Problem**: Cosine similarity alone favors popular songs (they have more data, better averaged features)

**Solution**: Adjust similarity score based on popularity

**Process**:

```python
def calculate_recommendation_score(similarity, popularity_score):
    """
    Balance similarity with popularity.
    popularity_score: 0-100 (from Spotify)
    
    If popularity >= 60: This is a "mainstream" song
        weight = similarity
    
    If popularity < 60: This is an "underhyped" gem
        weight = similarity * 1.2  (boost by 20%)
    
    Then normalize to [0, 1]:
        normalized_weight = min(1.0, weight)
    """
    
    if popularity_score >= 60:
        final_score = similarity
    else:
        final_score = similarity * 1.2
    
    return min(1.0, final_score)
```

**Example**:

| Candidate | Similarity | Popularity | Boost? | Final Score |
|-----------|------------|-----------|--------|-------------|
| Song A | 0.95 | 75 (hit) | No | 0.95 |
| Song B | 0.91 | 40 (gem) | Yes | min(1.0, 0.91×1.2) = 1.0 |
| Song C | 0.88 | 55 (gem) | Yes | min(1.0, 0.88×1.2) = 1.0 |
| Song D | 0.87 | 30 (gem) | Yes | min(1.0, 0.87×1.2) = 1.0 |

**Result**: Underhyped gems with good similarity can score as high as or higher than popular songs!

---

### Step 6: Sort & Filter

**Goal**: Return top 10-15 recommendations, sorted by final score

**Process**:
```python
1. Sort all candidates by final_score descending
2. Remove any with similarity < 0.70 (too dissimilar)
3. Take top 15 candidates
4. For each, calculate individual feature similarity scores
```

---

### Step 7: Generate Explanations

**Goal**: Tell user WHY each song is recommended

**For Each Recommendation**:

```python
def generate_explanation(candidate, centroid):
    """
    Compare each feature individually.
    Return: "Similar energy (0.92) and tempo (0.88) to your study playlist"
    """
    
    feature_similarities = {
        "energy": cosine_sim(candidate.energy, centroid.energy),
        "tempo": cosine_sim(candidate.tempo, centroid.tempo),
        "valence": cosine_sim(candidate.valence, centroid.valence),
        "acousticness": cosine_sim(candidate.acousticness, centroid.acousticness),
        "danceability": cosine_sim(candidate.danceability, centroid.danceability),
    }
    
    # Sort by similarity (highest first)
    sorted_features = sorted(feature_similarities.items(), 
                           key=lambda x: x[1], 
                           reverse=True)
    
    # Pick top 2-3 features
    top_features = sorted_features[:2]
    
    # Format explanation
    reasons = [f"{feature} ({score:.0%})" for feature, score in top_features]
    explanation = f"Similar {' and '.join(reasons)} to your {mood} playlist"
    
    return explanation
```

**Example Outputs**:
```
"Similar energy (92%) and tempo (88%) to your study playlist"
"Similar acousticness (85%) and low energy (79%) to your sleep playlist"
"Similar danceability (96%) and high energy (94%) to your gym playlist"
```

---

## Complete Example: Study Recommendations

### Input
```
User selected mood: "study"
User has 120 study-classified songs in liked songs
```

### Step 1: Calculate Centroid
```
centroid = {
  energy: 0.52,
  tempo: 108,
  valence: 0.41,
  acousticness: 0.61,
  danceability: 0.35
}
```

### Step 2-3: Search & Fetch Candidates
```
Searched Spotify, got 50 candidates with audio features
```

### Step 4-5: Score & Sort

| Rank | Track | Artist | Similarity | Popularity | Final Score | Explanation |
|------|-------|--------|-----------|-----------|------------|-------------|
| 1 | Moonlight | Kali Uchis | 0.92 | 45 | 1.0 | Similar energy (90%) and acousticness (88%) |
| 2 | Coffee Rain | Ólafur | 0.91 | 38 | 1.0 | Similar tempo (87%) and valence (85%) |
| 3 | Night Drive | Kavinsky | 0.89 | 55 | 1.0 | Similar acousticness (84%) and energy (80%) |
| 4 | Waltz #2 | Elliott Smith | 0.88 | 52 | 1.0 | Similar valence (79%) and tempo (77%) |
| 5 | Bloom | Troye Sivan | 0.87 | 72 | 0.87 | Similar energy (75%) and danceability (70%) |
| ... | ... | ... | ... | ... | ... | ... |

### Output (Top 5 Recommendations)
```json
[
  {
    "track_id": "spotify:track:moonlight",
    "title": "Moonlight",
    "artist": "Kali Uchis",
    "similarity_score": 0.92,
    "reason": "Similar energy (90%) and acousticness (88%) to your study playlist",
    "popularity": 45
  },
  {
    "track_id": "spotify:track:coffee_rain",
    "title": "Coffee Rain",
    "artist": "Ólafur",
    "similarity_score": 0.91,
    "reason": "Similar tempo (87%) and valence (85%) to your study playlist",
    "popularity": 38
  },
  ...
]
```

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Cosine similarity, not Euclidean** | Cosine measures angle between vectors; invariant to magnitude differences |
| **Normalize features before comparing** | Prevents tempo (0-200) from dominating over valence (0-1) |
| **5 features, not all 6** | Loudness is handled in mood classification; doesn't add signal for recommendations |
| **20% boost for gems** | Balances discovery vs. convergence to popular trends |
| **Similarity >= 0.70 threshold** | Excludes poor matches; only recommend "good" songs |
| **Top 2-3 features in explanation** | Avoids overwhelming user; focuses on most similar dimensions |

---

## Complexity Analysis

- **Time**: O(n × m) where n = candidates (50), m = features (5) = O(250) ✓ Fast
- **Space**: O(n + k) where n = candidates, k = recommendations (15) ✓ Minimal
- **Scalability**: Works for up to 10,000+ liked songs without slowdown

---

## Implementation Files

Python implementation in:
- `backend/recommender.py`: `RecommendationEngine` class
  - `get_mood_recommendations(mood, limit=15)`: Main entry point
  - `calculate_cosine_similarity(v1, v2)`: Math
  - `generate_explanation(candidate, centroid)`: Human-readable reasons
