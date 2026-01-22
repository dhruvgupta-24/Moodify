"""
Mood classification engine using rule-based thresholds
"""

import logging
from typing import Tuple, Dict, List
from sqlalchemy.orm import Session
from models import AudioFeatures, MoodClassification

logger = logging.getLogger(__name__)

# Mood thresholds based on audio features
MOOD_THRESHOLDS = {
    "study": {
        "energy": (0.40, 0.70),
        "tempo": (90, 130),
        "valence": (0.20, 0.60),
        "acousticness": (0.30, 0.90),
        "danceability": (0.20, 0.50),
        "loudness": (-8.0, -4.0),
    },
    "sleep": {
        "energy": (0.00, 0.40),
        "tempo": (60, 100),
        "valence": (0.00, 0.50),
        "acousticness": (0.30, 1.00),
        "danceability": (0.00, 0.30),
        "loudness": (-15.0, -6.0),
    },
    "gym": {
        "energy": (0.70, 1.00),
        "tempo": (120, 200),
        "valence": (0.50, 1.00),
        "acousticness": (0.00, 0.50),
        "danceability": (0.70, 1.00),
        "loudness": (-4.0, 2.0),
    },
    "chill": {
        "energy": (0.30, 0.65),
        "tempo": (80, 130),
        "valence": (0.30, 0.80),
        "acousticness": (0.20, 1.00),
        "danceability": (0.40, 0.70),
        "loudness": (-8.0, -3.0),
    }
}

# Features used for classification
CLASSIFICATION_FEATURES = ["energy", "tempo", "valence", "acousticness", "danceability", "loudness"]

# Minimum confidence threshold for classification
MIN_CONFIDENCE = 0.50

# Features used for recommendations (subset of classification features)
RECOMMENDATION_FEATURES = ["energy", "tempo", "valence", "acousticness", "danceability"]


class MoodClassifier:
    """Mood classification engine"""

    @staticmethod
    def normalize_feature(value: float, feature_name: str) -> float:
        """
        Normalize feature to 0-1 scale for comparison
        
        Some features are already 0-1 (energy, valence, etc.)
        Some need normalization (tempo, loudness)
        """
        if feature_name == "tempo":
            # Tempo: 40-200 BPM range
            return max(0, min(1, (value - 40) / (200 - 40)))
        elif feature_name == "loudness":
            # Loudness: -60 to 0 dB range
            return max(0, min(1, (value + 60) / 60))
        else:
            # Already 0-1: energy, valence, acousticness, danceability
            return max(0, min(1, value))

    @staticmethod
    def score_feature_match(actual: float, min_threshold: float, max_threshold: float) -> float:
        """
        Score how well a feature value matches a threshold range
        
        Returns: 0.0-1.0
        - 1.0 if within range
        - Penalty if outside range based on distance from boundary
        """
        if min_threshold <= actual <= max_threshold:
            return 1.0
        
        # Calculate distance from range
        if actual < min_threshold:
            distance = min_threshold - actual
        else:
            distance = actual - max_threshold
        
        # Range size
        range_size = max_threshold - min_threshold
        
        # Penalty: max 0.5 penalty per feature (stays > 0.5 for nearby values)
        penalty = (distance / range_size) * 0.5
        return max(0.0, 1.0 - penalty)

    @staticmethod
    def classify_mood(features_dict: Dict) -> Tuple[str, float]:
        """
        Classify a track into a mood based on audio features
        
        Args:
            features_dict: Dict with keys from CLASSIFICATION_FEATURES
            
        Returns:
            (mood_name, confidence_score) where confidence is 0.0-1.0
            If confidence < 0.50 for all moods, returns ("unclassified", score)
        """
        mood_scores = {}

        # Score each mood
        for mood_name, thresholds in MOOD_THRESHOLDS.items():
            feature_scores = []

            for feature_name in CLASSIFICATION_FEATURES:
                if feature_name not in features_dict or features_dict[feature_name] is None:
                    logger.warning(f"Missing feature: {feature_name}")
                    feature_scores.append(0.5)  # Neutral score
                    continue

                actual_value = features_dict[feature_name]
                min_threshold, max_threshold = thresholds[feature_name]

                # Score this feature
                score = MoodClassifier.score_feature_match(
                    actual_value, min_threshold, max_threshold
                )
                feature_scores.append(score)

            # Average score across all features
            mood_score = sum(feature_scores) / len(feature_scores) if feature_scores else 0.0
            mood_scores[mood_name] = mood_score

        # Find best match
        best_mood = max(mood_scores, key=mood_scores.get)
        best_confidence = mood_scores[best_mood]

        # If confidence is too low, mark as unclassified
        if best_confidence < MIN_CONFIDENCE:
            return "unclassified", best_confidence

        return best_mood, best_confidence

    @staticmethod
    def batch_classify(db: Session, track_ids: List[str]) -> Dict[str, Tuple[str, float]]:
        """
        Classify multiple tracks efficiently
        
        Args:
            db: Database session
            track_ids: List of Spotify track IDs
            
        Returns:
            Dict mapping track_id -> (mood, confidence)
        """
        results = {}

        for track_id in track_ids:
            # Check if already classified
            existing = db.query(MoodClassification).filter(
                MoodClassification.spotify_track_id == track_id
            ).first()

            if existing:
                results[track_id] = (existing.mood, existing.confidence)
                continue

            # Get audio features
            features = db.query(AudioFeatures).filter(
                AudioFeatures.spotify_track_id == track_id
            ).first()

            if not features:
                logger.warning(f"No audio features for track {track_id}")
                continue

            # Classify
            features_dict = {
                "energy": features.energy,
                "tempo": features.tempo,
                "valence": features.valence,
                "acousticness": features.acousticness,
                "danceability": features.danceability,
                "loudness": features.loudness,
            }

            mood, confidence = MoodClassifier.classify_mood(features_dict)

            # Save to database
            classification = MoodClassification(
                spotify_track_id=track_id,
                mood=mood,
                confidence=confidence
            )
            db.add(classification)
            results[track_id] = (mood, confidence)

        db.commit()
        return results

    @staticmethod
    def get_mood_centroid(db: Session, mood: str) -> Dict[str, float]:
        """
        Get average audio features for all tracks of a mood
        
        Used for recommendations
        
        Args:
            db: Database session
            mood: Mood name ("study", "sleep", "gym", "chill")
            
        Returns:
            Dict with average values for recommendation features
        """
        # Query all tracks with this mood
        query = db.query(AudioFeatures).join(
            MoodClassification,
            AudioFeatures.spotify_track_id == MoodClassification.spotify_track_id
        ).filter(
            MoodClassification.mood == mood
        )

        features_list = query.all()

        if not features_list:
            logger.warning(f"No tracks found for mood: {mood}")
            # Return default centroid for mood thresholds middle point
            thresholds = MOOD_THRESHOLDS.get(mood, {})
            return {
                feat: (min_val + max_val) / 2
                for feat, (min_val, max_val) in thresholds.items()
                if feat in RECOMMENDATION_FEATURES
            }

        # Calculate averages
        centroid = {}
        for feature in RECOMMENDATION_FEATURES:
            values = [getattr(f, feature) for f in features_list if getattr(f, feature) is not None]
            if values:
                centroid[feature] = sum(values) / len(values)
            else:
                centroid[feature] = 0.5

        return centroid

    @staticmethod
    def get_explain_string(features_dict: Dict) -> str:
        """
        Create human-readable explanation for mood classification
        
        Example: "Classified as study mood based on medium energy (0.52) and moderate tempo (105 BPM)"
        """
        mood, confidence = MoodClassifier.classify_mood(features_dict)
        
        if confidence < 0.3:
            return f"Poor fit for any mood (confidence: {confidence:.0%})"

        # Top features for explanation
        thresholds = MOOD_THRESHOLDS.get(mood, {})
        top_features = []

        for feature in ["energy", "tempo", "valence", "danceability"]:
            if feature not in features_dict:
                continue

            actual = features_dict[feature]
            min_t, max_t = thresholds.get(feature, (0, 1))

            if min_t <= actual <= max_t:
                match_pct = 100
            else:
                # Distance from range
                distance = max(min_t - actual, actual - max_t, 0)
                range_size = max_t - min_t
                match_pct = max(0, int(100 * (1 - distance / range_size)))

            if feature == "tempo":
                top_features.append(f"{feature} ({int(actual)} BPM, {match_pct}% match)")
            else:
                top_features.append(f"{feature} ({actual:.2f}, {match_pct}% match)")

        explanation = f"Classified as {mood} ({confidence:.0%} confidence) - " + ", ".join(top_features[:2])
        return explanation
