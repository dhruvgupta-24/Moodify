"""
Playback control and playlist creation routes
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
import logging

from spotify_client import SpotifyClient
from database import get_db
from models import User, Track, MoodClassification

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/devices")
async def get_devices(user_id: str, db: Session = Depends(get_db)):
    """
    Get user's available Spotify devices
    Returns list of devices (phone, PC, speakers, etc.)
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        devices = SpotifyClient.get_available_devices(user.access_token)
        
        return {
            "devices": devices,
            "count": len(devices)
        }

    except Exception as e:
        logger.error(f"Get devices error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/play")
async def play_track(
    user_id: str,
    track_uri: str,
    device_id: str = None,
    db: Session = Depends(get_db)
):
    """
    Play a track on user's Spotify
    
    Args:
        user_id: Spotify user ID
        track_uri: Spotify track URI (e.g., spotify:track:xxx)
        device_id: Optional specific device ID to play on
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        success = SpotifyClient.play_track(track_uri, user.access_token, device_id)

        if not success:
            raise HTTPException(
                status_code=404,
                detail="No active Spotify device found. Please open Spotify on your phone or PC first."
            )

        return {
            "status": "success",
            "message": "Track is now playing on your Spotify"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Play track error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/play-mood-playlist")
async def play_mood_playlist(
    user_id: str,
    mood: str,
    device_id: str = None,
    limit: int = 50,
    clean_only: bool = False,
    db: Session = Depends(get_db)
):
    """
    Clear queue and play all tracks from a mood playlist
    
    Args:
        user_id: Spotify user ID
        mood: Mood name (study, sleep, gym, chill, family)
        device_id: Optional device ID
        limit: Max number of tracks to queue (default 50)
        clean_only: Filter out explicit content (default False)
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Build query for mood tracks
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

        tracks = query.limit(limit).all()

        if not tracks:
            message = f"No tracks found for mood: {mood}"
            if clean_only:
                message += " (with clean filter)"
            raise HTTPException(status_code=404, detail=message)

        track_uris = [t.spotify_uri for t in tracks if t.spotify_uri]

        # Clear queue and play new tracks
        success = SpotifyClient.clear_queue_and_play(track_uris, user.access_token, device_id)

        if not success:
            raise HTTPException(
                status_code=404,
                detail="No active Spotify device found. Please open Spotify on your phone or PC first."
            )

        return {
            "status": "success",
            "message": f"Playing {len(track_uris)} tracks from your {mood} playlist",
            "track_count": len(track_uris),
            "clean_filter": clean_only,
            "queue_cleared": True
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Play mood playlist error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pause")
async def pause_playback(user_id: str, db: Session = Depends(get_db)):
    """Pause current playback"""
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        SpotifyClient.pause_playback(user.access_token)

        return {"status": "success", "message": "Playback paused"}

    except Exception as e:
        logger.error(f"Pause error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/current")
async def get_current_playback(user_id: str, db: Session = Depends(get_db)):
    """Get current playback state"""
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        playback = SpotifyClient.get_current_playback(user.access_token)

        if not playback:
            return {"is_playing": False, "track": None}

        return {
            "is_playing": playback.get("is_playing"),
            "track": {
                "name": playback.get("item", {}).get("name"),
                "artist": ", ".join([a.get("name") for a in playback.get("item", {}).get("artists", [])]),
                "uri": playback.get("item", {}).get("uri")
            },
            "device": playback.get("device", {}).get("name")
        }

    except Exception as e:
        logger.error(f"Get current playback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export-playlist")
async def export_mood_playlist(
    user_id: str,
    mood: str,
    playlist_name: str = None,
    public: bool = True,
    db: Session = Depends(get_db)
):
    """
    Create a real Spotify playlist from a mood
    
    Args:
        user_id: Spotify user ID
        mood: Mood name (study, sleep, gym, chill)
        playlist_name: Custom playlist name (optional)
        public: Make playlist public (default: True)
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Get all tracks for this mood
        tracks = db.query(Track).join(
            MoodClassification,
            Track.spotify_track_id == MoodClassification.spotify_track_id
        ).filter(
            Track.user_id == user.id,
            MoodClassification.mood == mood
        ).all()

        if not tracks:
            raise HTTPException(status_code=404, detail=f"No tracks found for mood: {mood}")

        # Create playlist
        if not playlist_name:
            playlist_name = f"Moodify - {mood.title()}"

        description = f"Auto-generated {mood} playlist by Moodify • {len(tracks)} songs"

        playlist = SpotifyClient.create_playlist(
            user.spotify_user_id,
            playlist_name,
            description,
            user.access_token,
            public
        )

        # Add tracks to playlist
        track_uris = [t.spotify_uri for t in tracks if t.spotify_uri]
        
        SpotifyClient.add_tracks_to_playlist(
            playlist.get("id"),
            track_uris,
            user.access_token
        )

        logger.info(f"Created playlist {playlist_name} with {len(track_uris)} tracks")

        return {
            "status": "success",
            "message": f"Created playlist '{playlist_name}' with {len(track_uris)} songs",
            "playlist_url": playlist.get("external_urls", {}).get("spotify"),
            "playlist_id": playlist.get("id"),
            "track_count": len(track_uris)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export playlist error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/add-to-queue")
async def add_track_to_queue(
    user_id: str,
    track_uri: str,
    device_id: str = None,
    db: Session = Depends(get_db)
):
    """
    Add a single track to the user's queue
    
    Args:
        user_id: Spotify user ID
        track_uri: Spotify track URI to add
        device_id: Optional device ID
    """
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        success = SpotifyClient.add_to_queue(track_uri, user.access_token, device_id)

        if not success:
            raise HTTPException(
                status_code=404,
                detail="No active Spotify device found. Please open Spotify on your phone or PC first."
            )

        return {
            "status": "success",
            "message": "Track added to queue"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Add to queue error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/queue")
async def get_queue_info(user_id: str, db: Session = Depends(get_db)):
    """Get user's current playback queue"""
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        queue = SpotifyClient.get_queue(user.access_token)

        if not queue:
            return {"queue": [], "currently_playing": None}

        return {
            "currently_playing": queue.get("currently_playing"),
            "queue": queue.get("queue", [])
        }

    except Exception as e:
        logger.error(f"Get queue error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
