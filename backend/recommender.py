"""
Recommendation engine using cosine similarity
"""

import logging
import math
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from models import AudioFeatures, MoodClassification, Recommendation
from mood_classifier import MoodClassifier, RECOMMENDATION_FEATURES
from spotify_client import SpotifyClient

logger = logging.getLogger(__name__)

# Similarity threshold for recommendations
MIN_SIMILARITY = 0.65


class RecommendationEngine:
    """Generate recommendations based on mood and audio similarity"""

    @staticmethod
    def cosine_similarity(v1: Dict[str, float], v2: Dict[str, float]) -> float:
        """
        Calculate cosine similarity between two feature vectors
        
        Both vectors should have same keys and normalized values (0-1)
        
        Returns: 0.0-1.0 where 1.0 = identical, 0.0 = completely different
        """
        # Dot product
        dot_product = 0
        for key in v1:
            if key in v2:
                dot_product += v1[key] * v2[key]

        # Magnitudes
        magnitude_v1 = math.sqrt(sum(v ** 2 for v in v1.values() if v is not None))
        magnitude_v2 = math.sqrt(sum(v ** 2 for v in v2.values() if v is not None))

        # Handle zero magnitude
        if magnitude_v1 == 0 or magnitude_v2 == 0:
            return 0.0

        # Cosine similarity
        similarity = dot_product / (magnitude_v1 * magnitude_v2)
        return max(0.0, min(1.0, similarity))  # Clamp to 0-1

    @staticmethod
    def normalize_vector(features: Dict[str, float]) -> Dict[str, float]:
        """
        Normalize feature vector to 0-1 scale for comparison
        """
        normalized = {}

        for feature, value in features.items():
            if feature == "tempo":
                # Tempo: 40-200 BPM range
                normalized[feature] = max(0, min(1, (value - 40) / (200 - 40)))
            elif feature == "loudness":
                # Loudness: -60 to 0 dB range
                normalized[feature] = max(0, min(1, (value + 60) / 60))
            else:
                # Already 0-1: energy, valence, acousticness, danceability
                normalized[feature] = max(0, min(1, value))

        return normalized

    @staticmethod
    def calculate_feature_similarities(
        candidate_features: Dict[str, float],
        centroid_features: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Calculate similarity for each individual feature
        
        Returns: Dict mapping feature_name -> similarity (0.0-1.0)
        """
        similarities = {}

        for feature in RECOMMENDATION_FEATURES:
            if feature not in candidate_features or feature not in centroid_features:
                similarities[feature] = 0.5  # Neutral
                continue

            cand_val = MoodClassifier.normalize_feature(candidate_features[feature], feature)
            cent_val = MoodClassifier.normalize_feature(centroid_features[feature], feature)

            # Distance-based similarity (1 - distance)
            similarity = 1.0 - abs(cand_val - cent_val)
            similarities[feature] = similarity

        return similarities

    @staticmethod
    def calculate_recommendation_score(
        similarity: float,
        popularity: int
    ) -> float:
        """
        Calculate final recommendation score balancing similarity and popularity
        
        Strategy: Boost underhyped songs (popularity < 60) by 20%
        This helps discover hidden gems while maintaining similarity requirement
        
        Args:
            similarity: Cosine similarity (0.0-1.0)
            popularity: Spotify popularity score (0-100)
            
        Returns:
            Final score (0.0-1.0)
        """
        if popularity >= 60:
            # Popular songs: use similarity as-is
            return similarity
        else:
            # Underhyped gems: boost by 20%
            boosted = similarity * 1.2
            return min(1.0, boosted)

    @staticmethod
    def generate_explanation(
        candidate_name: str,
        feature_similarities: Dict[str, float],
        mood: str
    ) -> str:
        """
        Generate human-readable explanation for recommendation
        
        Example: "Similar energy (92%) and tempo (88%) to your study playlist"
        """
        # Sort features by similarity (highest first)
        sorted_features = sorted(
            feature_similarities.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Take top 2-3 features
        top_count = min(2, len(sorted_features))
        top_features = sorted_features[:top_count]

        # Format explanation
        feature_strs = [
            f"{feat} ({sim:.0%})"
            for feat, sim in top_features
        ]

        explanation = f"Similar {' and '.join(feature_strs)} to your {mood} playlist"
        return explanation

    @staticmethod
    def get_recommendations(
        db: Session,
        mood: str,
        access_token: str,
        user_spotify_id: str,
        limit: int = 15
    ) -> List[Dict]:
        """
        Generate recommendations for a mood
        
        Args:
            db: Database session
            mood: Target mood ("study", "sleep", "gym", "chill")
            access_token: User's Spotify access token
            user_spotify_id: User's Spotify ID
            limit: Number of recommendations to return
            
        Returns:
            List of recommendation dicts
        """
        logger.info(f"Generating recommendations for mood: {mood}")

        # Step 1: Get mood centroid
        centroid = MoodClassifier.get_mood_centroid(db, mood)
        if not centroid:
            logger.warning(f"Could not get centroid for mood: {mood}")
            return []

        logger.info(f"Mood centroid: {centroid}")

        # Normalize centroid
        normalized_centroid = RecommendationEngine.normalize_vector(centroid)

        # Step 2: Get user's liked songs to exclude
        from models import User, Track
        user = db.query(User).filter(User.spotify_user_id == user_spotify_id).first()
        if not user:
            logger.error("User not found")
            return []

        liked_track_ids = set(
            t.spotify_track_id for t in db.query(Track).filter(Track.user_id == user.id).all()
        )
        logger.info(f"User has {len(liked_track_ids)} liked songs to exclude")

        # Step 3: Search for candidates using mood keywords
        mood_keywords = {
            "study": "ambient lo-fi chillhop instrumental focus",
            "sleep": "sleep ambient relaxation meditation calm",
            "gym": "workout pump edm trap dance high energy",
            "chill": "chill relaxation indie alternative rnb"
        }

        query = mood_keywords.get(mood, "music")
        logger.info(f"Searching with query: {query}")

        try:
            candidates = SpotifyClient.search_tracks(query, access_token, limit=50)
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []

        logger.info(f"Found {len(candidates)} candidate tracks")

        # Step 4: Filter out liked songs and get audio features
        candidate_ids = []
        candidates_by_id = {}

        for track in candidates:
            track_id = track.get("id")
            if track_id not in liked_track_ids:
                candidate_ids.append(track_id)
                candidates_by_id[track_id] = track

        logger.info(f"After filtering: {len(candidate_ids)} candidates")

        if not candidate_ids:
            logger.warning("No candidates left after filtering liked songs")
            return []

        # Step 5: Get audio features for candidates
        try:
            features_list = SpotifyClient.get_audio_features(candidate_ids, access_token)
        except Exception as e:
            logger.error(f"Failed to get audio features: {e}")
            return []

        logger.info(f"Got features for {len(features_list)} tracks")

        # Step 6: Calculate similarity scores
        recommendations = []

        for features in features_list:
            track_id = features.get("id")
            if not track_id:
                continue

            candidate_track = candidates_by_id.get(track_id)
            if not candidate_track:
                continue

            # Create feature dict
            candidate_features = {
                "energy": features.get("energy"),
                "tempo": features.get("tempo"),
                "valence": features.get("valence"),
                "acousticness": features.get("acousticness"),
                "danceability": features.get("danceability"),
            }

            # Normalize
            normalized_candidate = RecommendationEngine.normalize_vector(candidate_features)

            # Calculate cosine similarity
            similarity = RecommendationEngine.cosine_similarity(
                normalized_candidate,
                normalized_centroid
            )

            if similarity < MIN_SIMILARITY:
                continue

            # Calculate popularity-adjusted score
            popularity = candidate_track.get("popularity", 50)
            final_score = RecommendationEngine.calculate_recommendation_score(
                similarity,
                popularity
            )

            # Calculate individual feature similarities
            feature_similarities = RecommendationEngine.calculate_feature_similarities(
                candidate_features,
                centroid
            )

            # Generate explanation
            explanation = RecommendationEngine.generate_explanation(
                candidate_track.get("name"),
                feature_similarities,
                mood
            )

            recommendations.append({
                "spotify_track_id": track_id,
                "title": candidate_track.get("name"),
                "artist": ", ".join([a.get("name") for a in candidate_track.get("artists", [])]),
                "popularity": popularity,
                "similarity_score": round(similarity, 3),
                "energy_similarity": round(feature_similarities.get("energy", 0), 3),
                "tempo_similarity": round(feature_similarities.get("tempo", 0), 3),
                "valence_similarity": round(feature_similarities.get("valence", 0), 3),
                "acousticness_similarity": round(feature_similarities.get("acousticness", 0), 3),
                "danceability_similarity": round(feature_similarities.get("danceability", 0), 3),
                "reason": explanation,
                "spotify_uri": candidate_track.get("uri"),
                "image_url": candidate_track.get("album", {}).get("images", [{}])[0].get("url"),
                "final_score": final_score
            })

        # Step 7: Sort by final score and return top N
        recommendations.sort(key=lambda x: x["final_score"], reverse=True)
        recommendations = recommendations[:limit]

        logger.info(f"Returning {len(recommendations)} recommendations")

        # Save to database
        try:
            for rec in recommendations:
                db_rec = Recommendation(
                    user_id=user.id,
                    seed_mood=mood,
                    spotify_track_id=rec["spotify_track_id"],
                    title=rec["title"],
                    artist=rec["artist"],
                    popularity=rec["popularity"],
                    similarity_score=rec["similarity_score"],
                    energy_similarity=rec["energy_similarity"],
                    tempo_similarity=rec["tempo_similarity"],
                    valence_similarity=rec["valence_similarity"],
                    acousticness_similarity=rec["acousticness_similarity"],
                    danceability_similarity=rec["danceability_similarity"],
                    reason=rec["reason"]
                )
                db.add(db_rec)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to save recommendations to DB: {e}")

        # Remove final_score from output (internal use only)
        for rec in recommendations:
            del rec["final_score"]

        return recommendations
