"""
User profile and statistics routes
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

from database import get_db
from models import User, Track, MoodClassification, UserProfileResponse, UserStatsResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/profile")
async def get_user_profile(
    user_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """Get user's profile information"""
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        total_tracks = db.query(Track).filter(Track.user_id == user.id).count()

        return {
            "display_name": user.display_name,
            "email": user.email,
            "profile_image_url": user.profile_image_url,
            "spotify_user_id": user.spotify_user_id,
            "total_tracks": total_tracks,
            "created_at": user.created_at,
            "updated_at": user.updated_at
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get profile")


@router.get("/stats")
async def get_user_stats(
    user_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """Get user's mood distribution statistics"""
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        def count_mood(mood_name):
            return db.query(MoodClassification).join(
                Track,
                MoodClassification.spotify_track_id == Track.spotify_track_id
            ).filter(
                Track.user_id == user.id,
                MoodClassification.mood == mood_name
            ).count()

        total_tracks = db.query(Track).filter(Track.user_id == user.id).count()
        study_count = count_mood("study")
        sleep_count = count_mood("sleep")
        gym_count = count_mood("gym")
        chill_count = count_mood("chill")
        unclassified_count = count_mood("unclassified")

        return {
            "total_tracks": total_tracks,
            "study_count": study_count,
            "sleep_count": sleep_count,
            "gym_count": gym_count,
            "chill_count": chill_count,
            "unclassified_count": unclassified_count,
            "study_percentage": round(100 * study_count / total_tracks, 1) if total_tracks > 0 else 0,
            "sleep_percentage": round(100 * sleep_count / total_tracks, 1) if total_tracks > 0 else 0,
            "gym_percentage": round(100 * gym_count / total_tracks, 1) if total_tracks > 0 else 0,
            "chill_percentage": round(100 * chill_count / total_tracks, 1) if total_tracks > 0 else 0,
            "unclassified_percentage": round(100 * unclassified_count / total_tracks, 1) if total_tracks > 0 else 0,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get stats")
