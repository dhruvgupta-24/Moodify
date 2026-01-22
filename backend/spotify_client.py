"""
Spotify API client wrapper
Handles authentication, fetching tracks, and audio features
Supports demo mode with mock data
"""

import os
import requests
import base64
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

SPOTIFY_API_BASE = "https://api.spotify.com/v1"
SPOTIFY_AUTH_BASE = "https://accounts.spotify.com"

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
SPOTIFY_REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

# Import mock data if in demo mode
if DEMO_MODE:
    from mock_data import MOCK_USER, MOCK_SONGS, MOCK_PLAYLISTS, get_mock_recommendations


class SpotifyClient:
    """Wrapper for Spotify Web API"""

    @staticmethod
    def get_auth_url():
        """Get Spotify authorization URL for OAuth flow"""
        scopes = [
            "user-library-read",
            "user-read-private",
            "user-read-email",
            "user-modify-playback-state",  # Control playback
            "user-read-playback-state",    # Read current playback
            "user-read-currently-playing",  # See what's playing
            "playlist-modify-public",       # Create public playlists
            "playlist-modify-private"        # Create private playlists
        ]
        scope_str = "%20".join(scopes)
        
        auth_url = (
            f"{SPOTIFY_AUTH_BASE}/authorize?"
            f"client_id={SPOTIFY_CLIENT_ID}&"
            f"response_type=code&"
            f"redirect_uri={SPOTIFY_REDIRECT_URI}&"
            f"scope={scope_str}&"
            f"show_dialog=true"
        )
        return auth_url

    @staticmethod
    def exchange_code_for_token(code: str) -> Dict:
        """Exchange authorization code for access token"""
        auth_str = f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}"
        auth_bytes = auth_str.encode("utf-8")
        auth_base64 = base64.b64encode(auth_bytes).decode("utf-8")

        headers = {
            "Authorization": f"Basic {auth_base64}",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": SPOTIFY_REDIRECT_URI
        }

        response = requests.post(
            f"{SPOTIFY_AUTH_BASE}/api/token",
            headers=headers,
            data=data
        )

        if response.status_code != 200:
            logger.error(f"Token exchange failed: {response.text}")
            raise Exception("Failed to exchange code for token")

        token_data = response.json()
        return {
            "access_token": token_data["access_token"],
            "refresh_token": token_data.get("refresh_token"),
            "expires_in": token_data.get("expires_in", 3600),
            "token_type": token_data.get("token_type", "Bearer")
        }

    @staticmethod
    def refresh_access_token(refresh_token: str) -> Dict:
        """Refresh access token using refresh token"""
        auth_str = f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}"
        auth_bytes = auth_str.encode("utf-8")
        auth_base64 = base64.b64encode(auth_bytes).decode("utf-8")

        headers = {
            "Authorization": f"Basic {auth_base64}",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        }

        response = requests.post(
            f"{SPOTIFY_AUTH_BASE}/api/token",
            headers=headers,
            data=data
        )

        if response.status_code != 200:
            logger.error(f"Token refresh failed: {response.text}")
            raise Exception("Failed to refresh token")

        token_data = response.json()
        return {
            "access_token": token_data["access_token"],
            "refresh_token": token_data.get("refresh_token", refresh_token),
            "expires_in": token_data.get("expires_in", 3600),
            "token_type": token_data.get("token_type", "Bearer")
        }

    @staticmethod
    def get_current_user(access_token: str) -> Dict:
        """Get current user profile"""
        if DEMO_MODE:
            return MOCK_USER
            
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(
            f"{SPOTIFY_API_BASE}/me",
            headers=headers
        )

        if response.status_code != 200:
            logger.error(f"Get user failed: {response.text}")
            raise Exception("Failed to get user profile")

        return response.json()

    @staticmethod
    def get_liked_songs(access_token: str, limit: int = 50, offset: int = 0) -> Dict:
        """
        Get user's liked songs (paginated)
        
        Args:
            access_token: User's Spotify access token
            limit: Number of tracks per request (max 50)
            offset: Pagination offset
        
        Returns:
            Dict with tracks, total, next pagination info
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {
            "limit": min(limit, 50),
            "offset": offset
        }

        response = requests.get(
            f"{SPOTIFY_API_BASE}/me/tracks",
            headers=headers,
            params=params
        )

        if response.status_code != 200:
            logger.error(f"Get liked songs failed: {response.text}")
            raise Exception("Failed to fetch liked songs")

        return response.json()

    @staticmethod
    def get_audio_features(track_ids: List[str], access_token: str) -> List[Dict]:
        """
        Get audio features for multiple tracks (max 100 per request)
        
        Args:
            track_ids: List of Spotify track IDs
            access_token: User's Spotify access token
        
        Returns:
            List of audio feature dicts
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        features = []

        # Spotify allows max 100 IDs per request
        for i in range(0, len(track_ids), 100):
            batch = track_ids[i:i+100]
            params = {"ids": ",".join(batch)}

            response = requests.get(
                f"{SPOTIFY_API_BASE}/audio-features",
                headers=headers,
                params=params
            )

            if response.status_code != 200:
                logger.error(f"Get audio features failed: {response.text}")
                continue

            data = response.json()
            features.extend([f for f in data.get("audio_features", []) if f is not None])

        return features

    @staticmethod
    def search_tracks(query: str, access_token: str, limit: int = 20) -> List[Dict]:
        """
        Search for tracks on Spotify
        
        Args:
            query: Search query (e.g., "ambient lo-fi")
            access_token: User's Spotify access token
            limit: Number of results
        
        Returns:
            List of track dicts
        """
        if DEMO_MODE:
            # Return mock data based on query keywords
            query_lower = query.lower()
            for mood in MOCK_SONGS:
                if mood in query_lower:
                    return MOCK_SONGS[mood][:limit]
            # Default to happy songs
            return MOCK_SONGS["happy"][:limit]
            
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {
            "q": query,
            "type": "track",
            "limit": limit
        }

        response = requests.get(
            f"{SPOTIFY_API_BASE}/search",
            headers=headers,
            params=params
        )

        if response.status_code != 200:
            logger.error(f"Search failed: {response.text}")
            raise Exception("Failed to search tracks")

        data = response.json()
        return data.get("tracks", {}).get("items", [])

    @staticmethod
    def get_track(track_id: str, access_token: str) -> Dict:
        """Get full track information"""
        headers = {"Authorization": f"Bearer {access_token}"}

        response = requests.get(
            f"{SPOTIFY_API_BASE}/tracks/{track_id}",
            headers=headers
        )

        if response.status_code != 200:
            logger.error(f"Get track failed: {response.text}")
            raise Exception("Failed to get track")

        return response.json()

    @staticmethod
    def get_available_devices(access_token: str) -> List[Dict]:
        """Get user's available Spotify devices (phone, PC, etc.)"""
        headers = {"Authorization": f"Bearer {access_token}"}

        response = requests.get(
            f"{SPOTIFY_API_BASE}/me/player/devices",
            headers=headers
        )

        if response.status_code != 200:
            logger.error(f"Get devices failed: {response.text}")
            return []

        return response.json().get("devices", [])

    @staticmethod
    def play_track(track_uri: str, access_token: str, device_id: str = None) -> bool:
        """Play a track on user's active Spotify device"""
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        data = {"uris": [track_uri]}

        # If device_id specified, play on that device
        params = {"device_id": device_id} if device_id else {}

        response = requests.put(
            f"{SPOTIFY_API_BASE}/me/player/play",
            headers=headers,
            params=params,
            json=data
        )

        if response.status_code == 204:
            return True
        elif response.status_code == 404:
            logger.error("No active device found. Please open Spotify on your phone or PC.")
            return False
        else:
            logger.error(f"Play track failed: {response.status_code} - {response.text}")
            return False

    @staticmethod
    def play_tracks_in_context(track_uris: List[str], access_token: str, device_id: str = None) -> bool:
        """Play multiple tracks as a queue"""
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        data = {"uris": track_uris}
        params = {"device_id": device_id} if device_id else {}

        response = requests.put(
            f"{SPOTIFY_API_BASE}/me/player/play",
            headers=headers,
            params=params,
            json=data
        )

        return response.status_code == 204

    @staticmethod
    def pause_playback(access_token: str) -> bool:
        """Pause current playback"""
        headers = {"Authorization": f"Bearer {access_token}"}

        response = requests.put(
            f"{SPOTIFY_API_BASE}/me/player/pause",
            headers=headers
        )

        return response.status_code == 204

    @staticmethod
    def get_current_playback(access_token: str) -> Optional[Dict]:
        """Get current playback state"""
        headers = {"Authorization": f"Bearer {access_token}"}

        response = requests.get(
            f"{SPOTIFY_API_BASE}/me/player",
            headers=headers
        )

        if response.status_code == 200:
            return response.json()
        return None

    @staticmethod
    def create_playlist(user_id: str, name: str, description: str, access_token: str, public: bool = True) -> Dict:
        """Create a new playlist for the user"""
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        data = {
            "name": name,
            "description": description,
            "public": public
        }

        response = requests.post(
            f"{SPOTIFY_API_BASE}/users/{user_id}/playlists",
            headers=headers,
            json=data
        )

        if response.status_code != 201:
            logger.error(f"Create playlist failed: {response.text}")
            raise Exception("Failed to create playlist")

        return response.json()

    @staticmethod
    def add_tracks_to_playlist(playlist_id: str, track_uris: List[str], access_token: str) -> bool:
        """Add tracks to a playlist"""
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        # Spotify allows max 100 tracks per request
        for i in range(0, len(track_uris), 100):
            batch = track_uris[i:i+100]
            data = {"uris": batch}

            response = requests.post(
                f"{SPOTIFY_API_BASE}/playlists/{playlist_id}/tracks",
                headers=headers,
                json=data
            )

            if response.status_code != 201:
                logger.error(f"Add tracks to playlist failed: {response.text}")
                return False

        return True

    @staticmethod
    def get_queue(access_token: str) -> Optional[Dict]:
        """
        Get user's current playback queue
        Returns queue information with upcoming tracks
        """
        headers = {"Authorization": f"Bearer {access_token}"}

        response = requests.get(
            f"{SPOTIFY_API_BASE}/me/player/queue",
            headers=headers
        )

        if response.status_code == 200:
            return response.json()
        elif response.status_code == 204:
            return None
        else:
            logger.error(f"Failed to get queue: {response.text}")
            return None

    @staticmethod
    def clear_queue_and_play(track_uris: List[str], access_token: str, device_id: str = None) -> bool:
        """
        Clear current queue and play new tracks
        This replaces the entire playback context
        """
        if not track_uris:
            return False

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        data = {"uris": track_uris}

        url = f"{SPOTIFY_API_BASE}/me/player/play"
        if device_id:
            url += f"?device_id={device_id}"

        response = requests.put(url, headers=headers, json=data)

        if response.status_code == 204:
            logger.info(f"Cleared queue and started playing {len(track_uris)} tracks")
            return True
        elif response.status_code == 404:
            logger.error("No active device found")
            return False
        else:
            logger.error(f"Failed to clear queue and play: {response.text}")
            return False

    @staticmethod
    def add_to_queue(track_uri: str, access_token: str, device_id: str = None) -> bool:
        """
        Add a single track to the user's queue
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"uri": track_uri}

        if device_id:
            params["device_id"] = device_id

        response = requests.post(
            f"{SPOTIFY_API_BASE}/me/player/queue",
            headers=headers,
            params=params
        )

        if response.status_code == 204:
            logger.info(f"Added {track_uri} to queue")
            return True
        elif response.status_code == 404:
            logger.error("No active device found")
            return False
        else:
            logger.error(f"Failed to add to queue: {response.text}")
            return False


def extract_track_data(spotify_track: Dict) -> Dict:
    """Extract relevant track data from Spotify response"""
    return {
        "spotify_track_id": spotify_track.get("id"),
        "title": spotify_track.get("name"),
        "artist": ", ".join([a.get("name") for a in spotify_track.get("artists", [])]),
        "album": spotify_track.get("album", {}).get("name"),
        "popularity": spotify_track.get("popularity"),
        "duration_ms": spotify_track.get("duration_ms"),
        "explicit": spotify_track.get("explicit"),
        "spotify_uri": spotify_track.get("uri"),
        "external_url": spotify_track.get("external_urls", {}).get("spotify"),
        "image_url": spotify_track.get("album", {}).get("images", [{}])[0].get("url"),
    }


def extract_audio_features(spotify_features: Dict) -> Dict:
    """Extract audio features from Spotify response"""
    return {
        "spotify_track_id": spotify_features.get("id"),
        "energy": spotify_features.get("energy"),
        "tempo": spotify_features.get("tempo"),
        "valence": spotify_features.get("valence"),
        "acousticness": spotify_features.get("acousticness"),
        "loudness": spotify_features.get("loudness"),
        "danceability": spotify_features.get("danceability"),
        "instrumentalness": spotify_features.get("instrumentalness"),
        "liveness": spotify_features.get("liveness"),
        "speechiness": spotify_features.get("speechiness"),
        "key": spotify_features.get("key"),
        "mode": spotify_features.get("mode"),
        "time_signature": spotify_features.get("time_signature"),
    }
