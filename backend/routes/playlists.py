"""
Playlist routes - mood-based playlists
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
import logging

from database import get_db
from models import User, Track, MoodClassification, PlaylistResponse
from mood_classifier import MOOD_THRESHOLDS

logger = logging.getLogger(__name__)
router = APIRouter()

VALID_MOODS = ["study", "sleep", "gym", "chill"]


@router.get("/")
async def get_all_playlists(
    user_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Get all available moods with track counts
    
    Returns mood names and how many songs are in each
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        mood_counts = {}
        total_classified = 0
        total_unclassified = 0

        for mood in VALID_MOODS:
            count = db.query(MoodClassification).join(
                Track,
                MoodClassification.spotify_track_id == Track.spotify_track_id
            ).filter(
                Track.user_id == user.id,
                MoodClassification.mood == mood
            ).count()
            mood_counts[mood] = count
            total_classified += count

        # Count unclassified
        total_unclassified = db.query(MoodClassification).join(
            Track,
            MoodClassification.spotify_track_id == Track.spotify_track_id
        ).filter(
            Track.user_id == user.id,
            MoodClassification.mood == "unclassified"
        ).count()

        return {
            "moods": mood_counts,
            "total_classified": total_classified,
            "total_unclassified": total_unclassified
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get all playlists error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get playlists")


@router.get("/{mood}")
async def get_mood_playlist(
    mood: str,
    user_id: str,
    skip: int = Query(0),
    limit: int = Query(50),
    clean_only: bool = Query(False),
    db: Session = Depends(get_db)
) -> dict:
    """
    Get all tracks for a specific mood
    
    Path params:
    - mood: "study", "sleep", "gym", "chill", "family"
    
    Query params:
    - user_id: Spotify user ID (required)
    - skip: Pagination offset (default 0)
    - limit: Results per page (default 50, max 200)
    - clean_only: Filter out explicit content (default False)
    """
    if mood not in VALID_MOODS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mood. Must be one of: {', '.join(VALID_MOODS)}"
        )

    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Query tracks with this mood for this user
        query = db.query(Track).join(
            MoodClassification,
            Track.spotify_track_id == MoodClassification.spotify_track_id
        ).filter(
            Track.user_id == user.id,
            MoodClassification.mood == mood
        )

        # Filter explicit content if requested
        if clean_only:
            query = query.filter(Track.explicit == False)

        total = query.count()
        tracks = query.offset(skip).limit(min(limit, 200)).all()

        # Build response with mood info
        playlist_tracks = []
        for track in tracks:
            mood_class = db.query(MoodClassification).filter(
                MoodClassification.spotify_track_id == track.spotify_track_id
            ).first()

            track_dict = {
                "spotify_track_id": track.spotify_track_id,
                "title": track.title,
                "artist": track.artist,
                "album": track.album,
                "mood": mood_class.mood,
                "confidence": mood_class.confidence,
                "spotify_uri": track.spotify_uri,
                "image_url": track.image_url,
                "explicit": track.explicit,
                "reason": f"Classified as {mood} mood with {mood_class.confidence:.0%} confidence"
            }
            playlist_tracks.append(track_dict)

        return {
            "mood": mood,
            "total": total,
            "skip": skip,
            "limit": limit,
            "clean_filter": clean_only,
            "tracks": playlist_tracks
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get mood playlist error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get playlist")


@router.get("/{mood}/stats")
async def get_mood_stats(
    mood: str,
    user_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """
    Get statistics for a mood playlist
    
    Includes: track count, average audio features, etc.
    """
    if mood not in VALID_MOODS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mood. Must be one of: {', '.join(VALID_MOODS)}"
        )

    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        from models import AudioFeatures

        # Get all audio features for tracks in this mood
        query = db.query(AudioFeatures).join(
            MoodClassification,
            AudioFeatures.spotify_track_id == MoodClassification.spotify_track_id
        ).join(
            Track,
            AudioFeatures.spotify_track_id == Track.spotify_track_id
        ).filter(
            Track.user_id == user.id,
            MoodClassification.mood == mood
        )

        features_list = query.all()

        if not features_list:
            return {
                "mood": mood,
                "track_count": 0,
                "stats": {}
            }

        # Calculate statistics
        stats = {}
        for feature in ["energy", "tempo", "valence", "acousticness", "danceability", "loudness"]:
            values = [getattr(f, feature) for f in features_list if getattr(f, feature) is not None]
            if values:
                stats[feature] = {
                    "min": min(values),
                    "max": max(values),
                    "average": sum(values) / len(values)
                }

        return {
            "mood": mood,
            "track_count": len(features_list),
            "stats": stats
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get mood stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get stats")
