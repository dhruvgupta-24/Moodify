# Mood Classification Logic - Detailed Explanation

## Overview

Moodify uses a **rule-based threshold system** to classify tracks into moods. Each mood is defined by ranges for 6 key Spotify audio features. A track is assigned to the mood with the highest confidence score.

## Audio Features Used

| Feature | Range | Meaning |
|---------|-------|---------|
| **Energy** | 0.0-1.0 | Intensity and activity (0=quiet, 1=loud/energetic) |
| **Tempo** | BPM | Speed of the track (e.g., 120 BPM = 2 beats/sec) |
| **Valence** | 0.0-1.0 | Musical positivity (0=sad, 1=happy) |
| **Acousticness** | 0.0-1.0 | Probability track is acoustic (0=electronic, 1=acoustic) |
| **Danceability** | 0.0-1.0 | Suitability for dancing (0=not danceable, 1=very) |
| **Loudness** | dB (-60 to 0) | Overall loudness (-60=quiet, 0=loud) |

---

## Mood Thresholds

### 1. STUDY / FOCUS

**Goal**: Sustained concentration without distraction

**Feature Ranges**:
| Feature | Min | Max | Rationale |
|---------|-----|-----|-----------|
| Energy | 0.40 | 0.70 | Medium, sustained (not too intense or boring) |
| Tempo | 90 | 130 | 90-130 BPM aids concentration (binaural beats effect) |
| Valence | 0.20 | 0.60 | Neutral to slightly positive (doesn't distract) |
| Acousticness | 0.30 | 0.90 | Both acoustic and electronic okay (not overly synthetic) |
| Danceability | 0.20 | 0.50 | Low-medium (won't make you tap your foot) |
| Loudness | -8.0 | -4.0 | Soft (won't startle during study session) |

**Example Songs**: Chillhop, lo-fi hip hop, ambient, classical, indie acoustic

---

### 2. SLEEP / RELAX

**Goal**: Calm, soothing atmosphere for rest

**Feature Ranges**:
| Feature | Min | Max | Rationale |
|---------|-----|-----|-----------|
| Energy | 0.00 | 0.40 | Very low (should not excite) |
| Tempo | 60 | 100 | Slow (below resting heart rate ~60-80 BPM) |
| Valence | 0.00 | 0.50 | Neutral to melancholic (no upbeat energy) |
| Acousticness | 0.30 | 1.00 | Can be anything; acoustic often preferred |
| Danceability | 0.00 | 0.30 | Very low (definitely not danceable) |
| Loudness | -15.0 | -6.0 | Very soft (minimal disturbance) |

**Example Songs**: Sleep playlists, ambient, slow jazz, sad ballads, meditation

---

### 3. GYM / HIGH ENERGY

**Goal**: Maximum motivation and rhythm for workouts

**Feature Ranges**:
| Feature | Min | Max | Rationale |
|---------|-----|-----|-----------|
| Energy | 0.70 | 1.00 | High (maximum intensity) |
| Tempo | 120 | 200 | Fast (120-200 BPM keeps you moving) |
| Valence | 0.50 | 1.00 | Upbeat, positive (motivating) |
| Acousticness | 0.00 | 0.50 | Electronic preferred (synths, beats, drops) |
| Danceability | 0.70 | 1.00 | Very high (rhythmic, bouncy) |
| Loudness | -4.0 | 2.0 | Loud (impactful, gets adrenaline going) |

**Example Songs**: EDM, trap, high-energy pop, pump-up rock, dubstep

---

### 4. CHILL

**Goal**: Relaxed, comfortable vibe without being sleepy

**Feature Ranges**:
| Feature | Min | Max | Rationale |
|---------|-----|-----|-----------|
| Energy | 0.30 | 0.65 | Low to medium (not intense, but not boring) |
| Tempo | 80 | 130 | Moderate (not slow, not fast) |
| Valence | 0.30 | 0.80 | Wide range (happy, sad, neutral all work) |
| Acousticness | 0.20 | 1.00 | Any (acoustic + electronic blend) |
| Danceability | 0.40 | 0.70 | Medium (subtle groove, not demanding) |
| Loudness | -8.0 | -3.0 | Moderate (present but not aggressive) |

**Example Songs**: Indie pop, lo-fi beats, R&B, alternative, indie folk, downtempo

---

## Classification Algorithm

### Algorithm: `classify_mood(track_id: str) -> (mood: str, confidence: float)`

```
STEP 1: Fetch audio features for track from database
STEP 2: For each mood in [study, sleep, gym, chill]:
          STEP 2a: Calculate mood confidence score
STEP 3: Select mood with highest confidence
STEP 4: If highest confidence < 0.5:
          RETURN ("unclassified", score)
STEP 5: RETURN (best_mood, highest_confidence)
```

### Sub-algorithm: `score_mood(features, thresholds) -> float`

For each audio feature (energy, tempo, valence, acousticness, danceability, loudness):

```
IF feature_value is within [min_threshold, max_threshold]:
    feature_score = 1.0  (perfect match)
ELSE:
    # Penalize being outside range
    distance = min(
        abs(feature_value - min_threshold),
        abs(feature_value - max_threshold)
    )
    range_size = max_threshold - min_threshold
    feature_score = max(0, 1.0 - (distance / range_size * 0.5))

mood_confidence = AVERAGE(all 6 feature_scores)
RETURN mood_confidence
```

### Why This Scoring?

1. **Perfect match inside range**: 1.0
2. **Penalty outside**: Gradual penalty based on distance from range boundary
3. **Scaling by range size**: Larger ranges are more forgiving
4. **Factor 0.5**: Even being far outside range gives partial credit (encourages cross-mood songs)

### Confidence Score Interpretation

| Score | Meaning | Action |
|-------|---------|--------|
| 0.75-1.0 | Excellent fit | Confidently include in mood playlist |
| 0.60-0.74 | Good fit | Include (may appear in multiple moods) |
| 0.50-0.59 | Borderline | Include if needed, but not ideal |
| < 0.50 | Poor fit | Mark as "unclassified" |

---

## Example: Classifying a Track

**Track**: "Levitating" by Dua Lipa

**Spotify Audio Features**:
```
energy: 0.80
tempo: 103
valence: 0.93
acousticness: 0.15
danceability: 0.72
loudness: -6.5
```

**Scoring for Each Mood**:

### GYM/HIGH ENERGY:
```
Energy:           0.80 ∈ [0.70, 1.00] ✓ → 1.0
Tempo:           103 ∈ [120, 200]? NO, 103 < 120
                 distance = 120 - 103 = 17
                 range = 200 - 120 = 80
                 score = 1.0 - (17 / 80 * 0.5) = 0.89
Valence:         0.93 ∈ [0.50, 1.00] ✓ → 1.0
Acousticness:    0.15 ∈ [0.00, 0.50] ✓ → 1.0
Danceability:    0.72 ∈ [0.70, 1.00] ✓ → 1.0
Loudness:       -6.5 ∈ [-4.0, 2.0]? NO, -6.5 < -4.0
                 distance = -4.0 - (-6.5) = 2.5
                 range = 2.0 - (-4.0) = 6.0
                 score = 1.0 - (2.5 / 6.0 * 0.5) = 0.79

GYM confidence = (1.0 + 0.89 + 1.0 + 1.0 + 1.0 + 0.79) / 6 = 0.94 ⭐
```

### CHILL:
```
Energy:           0.80 ∈ [0.30, 0.65]? NO, 0.80 > 0.65
                 distance = 0.80 - 0.65 = 0.15
                 range = 0.65 - 0.30 = 0.35
                 score = 1.0 - (0.15 / 0.35 * 0.5) = 0.78
Tempo:           103 ∈ [80, 130] ✓ → 1.0
Valence:         0.93 ∈ [0.30, 0.80]? NO, 0.93 > 0.80
                 distance = 0.93 - 0.80 = 0.13
                 range = 0.80 - 0.30 = 0.50
                 score = 1.0 - (0.13 / 0.50 * 0.5) = 0.87
Acousticness:    0.15 ∈ [0.20, 1.00]? NO, 0.15 < 0.20
                 distance = 0.20 - 0.15 = 0.05
                 range = 1.00 - 0.20 = 0.80
                 score = 1.0 - (0.05 / 0.80 * 0.5) = 0.97
Danceability:    0.72 ∈ [0.40, 0.70]? NO, 0.72 > 0.70
                 distance = 0.72 - 0.70 = 0.02
                 range = 0.70 - 0.40 = 0.30
                 score = 1.0 - (0.02 / 0.30 * 0.5) = 0.97
Loudness:       -6.5 ∈ [-8.0, -3.0] ✓ → 1.0

CHILL confidence = (0.78 + 1.0 + 0.87 + 0.97 + 0.97 + 1.0) / 6 = 0.93
```

### STUDY:
```
Energy:           0.80 ∈ [0.40, 0.70]? NO, 0.80 > 0.70 → score ≈ 0.7
Tempo:           103 ∈ [90, 130] ✓ → 1.0
Valence:         0.93 ∈ [0.20, 0.60]? NO, 0.93 > 0.60 → score ≈ 0.5
Acousticness:    0.15 ∈ [0.30, 0.90]? NO → score ≈ 0.4
Danceability:    0.72 ∈ [0.20, 0.50]? NO → score ≈ 0.3
Loudness:       -6.5 ∈ [-8.0, -4.0]? NO → score ≈ 0.6

STUDY confidence ≈ 0.58
```

### SLEEP:
```
Energy:           0.80 ∈ [0.00, 0.40]? NO → score ≈ 0.3
Tempo:           103 ∈ [60, 100]? NO → score ≈ 0.4
Valence:         0.93 ∈ [0.00, 0.50]? NO → score ≈ 0.2
Acousticness:    0.15 ∈ [0.30, 1.00]? NO → score ≈ 0.4
Danceability:    0.72 ∈ [0.00, 0.30]? NO → score ≈ 0.1
Loudness:       -6.5 ∈ [-15.0, -6.0]? YES → 1.0

SLEEP confidence ≈ 0.34
```

**RESULT**: 
- GYM: 0.94 ⭐ (WINNER)
- CHILL: 0.93
- STUDY: 0.58
- SLEEP: 0.34

**Classification**: ("gym", 0.94)

**Explanation**: "Levitating is classified as GYM (94% confidence). High energy, upbeat valence, excellent danceability, and strong rhythm make it perfect for workouts."

---

## Tuning Thresholds

If you find:
- **Too many songs unclassified**: Lower confidence threshold from 0.50 to 0.40
- **Too many cross-mood songs**: Tighten ranges (e.g., energy 0.65-0.75 instead of 0.40-0.70)
- **A specific feature always too strict**: Expand that feature's range or adjust penalty factor

Thresholds are in: `backend/mood_classifier.py`

---

## Implementation

The Python implementation is in `backend/mood_classifier.py` with functions:
- `classify_mood(track_id: str)`: Returns (mood, confidence)
- `batch_classify(track_ids: List[str])`: Efficient batch processing
- `get_mood_centroid(mood: str)`: Average features for a mood (used in recommendations)
