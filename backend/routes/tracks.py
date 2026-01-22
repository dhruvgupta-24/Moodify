"""
Tracks management routes
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
import logging

from spotify_client import SpotifyClient, extract_track_data, extract_audio_features
from database import get_db
from models import User, Track, AudioFeatures, TrackResponse, SyncResponse
from mood_classifier import MoodClassifier

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/sync")
async def sync_liked_songs(
    user_id: str,
    db: Session = Depends(get_db)
) -> SyncResponse:
    """
    Fetch and cache user's liked songs from Spotify
    
    This is a heavy operation that should be called:
    - On first login
    - When user requests a refresh
    - Periodically (e.g., daily)
    """
    try:
        # Get user
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        logger.info(f"Starting sync for user: {user_id}")

        # Fetch all liked songs (paginated)
        all_tracks = []
        offset = 0
        limit = 50

        while True:
            logger.info(f"Fetching tracks at offset {offset}")
            response = SpotifyClient.get_liked_songs(user.access_token, limit=limit, offset=offset)

            items = response.get("items", [])
            if not items:
                break

            all_tracks.extend(items)
            offset += limit

            if response.get("next") is None:
                break

        logger.info(f"Fetched {len(all_tracks)} liked songs total")

        # Extract track data and store
        tracks_synced = 0
        track_ids = []

        for item in all_tracks:
            track_obj = item.get("track", {})
            if not track_obj:
                continue

            track_id = track_obj.get("id")
            if not track_id:
                continue

            track_ids.append(track_id)

            # Check if track already exists
            existing = db.query(Track).filter(
                Track.user_id == user.id,
                Track.spotify_track_id == track_id
            ).first()

            if existing:
                continue

            # Extract and store track data
            track_data = extract_track_data(track_obj)
            track_data["user_id"] = user.id
            track_data["added_at"] = item.get("added_at")

            track = Track(**track_data)
            db.add(track)
            tracks_synced += 1

        db.commit()
        logger.info(f"Synced {tracks_synced} new tracks")

        # Fetch audio features for all tracks
        features_fetched = 0

        # First, check which tracks need features
        tracks_needing_features = []
        for track_id in track_ids:
            existing_features = db.query(AudioFeatures).filter(
                AudioFeatures.spotify_track_id == track_id
            ).first()

            if not existing_features:
                tracks_needing_features.append(track_id)

        logger.info(f"Need to fetch features for {len(tracks_needing_features)} tracks")

        if tracks_needing_features:
            try:
                features_list = SpotifyClient.get_audio_features(
                    tracks_needing_features,
                    user.access_token
                )

                for features in features_list:
                    track_id = features.get("id")
                    if not track_id:
                        continue

                    features_data = extract_audio_features(features)
                    audio_features = AudioFeatures(**features_data)
                    db.add(audio_features)
                    features_fetched += 1

                db.commit()
                logger.info(f"Fetched features for {features_fetched} tracks")
            except Exception as e:
                logger.error(f"Error fetching audio features: {e}")

        # Classify moods for all tracks
        moods_classified = 0

        try:
            track_ids_for_classification = [t.spotify_track_id for t in db.query(Track).filter(
                Track.user_id == user.id
            ).all()]

            classifications = MoodClassifier.batch_classify(db, track_ids_for_classification)
            moods_classified = len(classifications)
            logger.info(f"Classified {moods_classified} tracks")
        except Exception as e:
            logger.error(f"Error classifying moods: {e}")

        logger.info(f"Sync complete for user {user_id}")

        return SyncResponse(
            status="success",
            message="Sync completed successfully",
            tracks_synced=tracks_synced,
            new_features_fetched=features_fetched,
            moods_classified=moods_classified
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Sync error: {e}")
        raise HTTPException(status_code=500, detail="Failed to sync tracks")


@router.get("/")
async def get_tracks(
    user_id: str,
    mood: str = Query(None),
    skip: int = Query(0),
    limit: int = Query(50),
    db: Session = Depends(get_db)
) -> dict:
    """
    Get user's cached tracks with optional mood filter
    
    Query params:
    - user_id: Spotify user ID (required)
    - mood: Filter by mood (optional): "study", "sleep", "gym", "chill"
    - skip: Pagination offset (default 0)
    - limit: Results per page (default 50, max 100)
    """
    try:
        # Get user
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Build query
        query = db.query(Track).filter(Track.user_id == user.id)

        if mood:
            from models import MoodClassification
            query = query.join(
                MoodClassification,
                Track.spotify_track_id == MoodClassification.spotify_track_id
            ).filter(MoodClassification.mood == mood)

        # Pagination
        total = query.count()
        tracks = query.offset(skip).limit(min(limit, 100)).all()

        # Format response
        response_tracks = []
        for track in tracks:
            from models import MoodClassification
            mood_class = db.query(MoodClassification).filter(
                MoodClassification.spotify_track_id == track.spotify_track_id
            ).first()

            track_dict = {
                "spotify_track_id": track.spotify_track_id,
                "title": track.title,
                "artist": track.artist,
                "album": track.album,
                "popularity": track.popularity,
                "spotify_uri": track.spotify_uri,
                "image_url": track.image_url,
                "mood": mood_class.mood if mood_class else None,
                "mood_confidence": mood_class.confidence if mood_class else None
            }
            response_tracks.append(track_dict)

        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "tracks": response_tracks
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get tracks error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get tracks")


@router.get("/{track_id}")
async def get_track(
    track_id: str,
    user_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """Get details for a specific track"""
    try:
        track = db.query(Track).filter(
            Track.spotify_track_id == track_id
        ).first()

        if not track:
            raise HTTPException(status_code=404, detail="Track not found")

        from models import MoodClassification, AudioFeatures
        mood_class = db.query(MoodClassification).filter(
            MoodClassification.spotify_track_id == track.spotify_track_id
        ).first()

        features = db.query(AudioFeatures).filter(
            AudioFeatures.spotify_track_id == track.spotify_track_id
        ).first()

        return {
            "spotify_track_id": track.spotify_track_id,
            "title": track.title,
            "artist": track.artist,
            "album": track.album,
            "popularity": track.popularity,
            "spotify_uri": track.spotify_uri,
            "image_url": track.image_url,
            "mood": mood_class.mood if mood_class else None,
            "mood_confidence": mood_class.confidence if mood_class else None,
            "audio_features": {
                "energy": features.energy,
                "tempo": features.tempo,
                "valence": features.valence,
                "acousticness": features.acousticness,
                "danceability": features.danceability,
                "loudness": features.loudness,
            } if features else None
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get track error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get track")
