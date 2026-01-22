"""
Recommendation routes
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
import logging
import os

from database import get_db
from models import User, RecommendationResponse
from recommender import RecommendationEngine

logger = logging.getLogger(__name__)
router = APIRouter()

DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"
if DEMO_MODE:
    from mock_data import get_mock_recommendations

VALID_MOODS = ["study", "sleep", "gym", "chill", "happy", "sad", "energetic", "calm", "romantic"]


@router.get("/{mood}")
async def get_recommendations(
    mood: str,
    user_id: str,
    limit: int = Query(15, ge=5, le=50),
    split_recommendations: bool = Query(True),
    db: Session = Depends(get_db)
) -> dict:
    """
    Get recommendations for a mood, split into popular and hidden gems
    
    Path params:
    - mood: One of the valid moods
    
    Query params:
    - user_id: Spotify user ID (required)
    - limit: Number of recommendations (default 15, max 50)
    - split_recommendations: Split into popular/gems (default True)
    
    Returns:
    - List of recommended tracks with similarity scores and explanations
    - Optionally split into 'popular' and 'hidden_gems' categories
    """
    if mood not in VALID_MOODS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mood. Must be one of: {', '.join(VALID_MOODS)}"
        )

    try:
        # Demo mode - return mock data
        if DEMO_MODE:
            mock_tracks = get_mock_recommendations(mood, limit)
            
            # Format mock tracks to match frontend expectations
            formatted_tracks = []
            for track in mock_tracks:
                formatted_tracks.append({
                    "title": track["name"],
                    "artist": track["artists"][0]["name"],
                    "album": track["album"]["name"],
                    "image_url": track["album"]["images"][0]["url"],
                    "duration_ms": track["duration_ms"],
                    "spotify_uri": track["uri"],
                    "popularity": int(track["audio_features"]["energy"] * 100),
                    "similarity_score": 0.85 + (hash(track["id"]) % 15) / 100,
                    "reason": f"Matches your {mood} vibe",
                    "explicit": False,
                })
            
            if split_recommendations:
                popular = [r for r in formatted_tracks if r.get("popularity", 0) >= 60]
                hidden_gems = [r for r in formatted_tracks if r.get("popularity", 0) < 60]
                
                return {
                    "mood": mood,
                    "count": len(formatted_tracks),
                    "popular": {
                        "count": len(popular),
                        "description": "Trending tracks in this mood",
                        "tracks": popular
                    },
                    "hidden_gems": {
                        "count": len(hidden_gems),
                        "description": "Underrated gems you might love",
                        "tracks": hidden_gems
                    }
                }
            else:
                return {
                    "mood": mood,
                    "count": len(formatted_tracks),
                    "recommendations": formatted_tracks
                }
        
        # Real Spotify mode
        # Get user
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Check if user has any songs for this mood
        from models import Track, MoodClassification
        mood_tracks = db.query(MoodClassification).join(
            Track,
            MoodClassification.spotify_track_id == Track.spotify_track_id
        ).filter(
            Track.user_id == user.id,
            MoodClassification.mood == mood
        ).count()

        if mood_tracks == 0:
            logger.warning(f"User {user_id} has no songs for mood {mood}")
            raise HTTPException(
                status_code=400,
                detail=f"You need at least a few songs in your {mood} playlist to get recommendations"
            )

        logger.info(f"Generating recommendations for {user_id}, mood: {mood}")

        # Generate recommendations
        recommendations = RecommendationEngine.get_recommendations(
            db=db,
            mood=mood,
            access_token=user.access_token,
            user_spotify_id=user.spotify_user_id,
            limit=limit
        )

        # Split into popular and hidden gems if requested
        if split_recommendations:
            popular = [r for r in recommendations if r.get("popularity", 0) >= 60]
            hidden_gems = [r for r in recommendations if r.get("popularity", 0) < 60]

            return {
                "mood": mood,
                "count": len(recommendations),
                "popular": {
                    "count": len(popular),
                    "description": "Trending tracks in this mood",
                    "tracks": popular
                },
                "hidden_gems": {
                    "count": len(hidden_gems),
                    "description": "Underrated gems you might love",
                    "tracks": hidden_gems
                }
            }
        else:
            return {
                "mood": mood,
                "count": len(recommendations),
                "recommendations": recommendations
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recommendations error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate recommendations: {str(e)}")


@router.get("/")
async def get_recommendation_info(
    user_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Get information about recommendations
    
    Tells which moods have enough data for recommendations
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        from models import Track, MoodClassification
        
        mood_info = {}

        for mood in VALID_MOODS:
            count = db.query(MoodClassification).join(
                Track,
                MoodClassification.spotify_track_id == Track.spotify_track_id
            ).filter(
                Track.user_id == user.id,
                MoodClassification.mood == mood
            ).count()

            mood_info[mood] = {
                "track_count": count,
                "can_recommend": count >= 3  # At least 3 tracks needed
            }

        return {"moods": mood_info}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recommendation info error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get info")
