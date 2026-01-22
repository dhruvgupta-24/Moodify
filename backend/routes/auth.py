"""
Authentication routes
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging
import os

from spotify_client import SpotifyClient, extract_track_data
from database import get_db
from models import User, AuthCallbackResponse, AuthTokenResponse, ErrorResponse

logger = logging.getLogger(__name__)
router = APIRouter()

DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")


@router.get("/login")
async def login():
    """Initiate Spotify OAuth flow"""
    if DEMO_MODE:
        # In demo mode, return a fake callback URL
        return {"auth_url": f"{FRONTEND_URL}/callback?code=demo_code"}
    
    try:
        auth_url = SpotifyClient.get_auth_url()
        return {"auth_url": auth_url}
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Failed to initiate login")


@router.get("/callback")
async def callback(code: str = None, error: str = None, db: Session = Depends(get_db)):
    """
    Spotify OAuth callback endpoint
    
    Spotify redirects here after user authorization
    """
    if DEMO_MODE:
        # In demo mode, create a mock session
        demo_token = "demo_access_token"
        demo_user_id = "demo_user"
        
        # Try to find or create demo user
        user = db.query(User).filter(User.spotify_user_id == demo_user_id).first()
        
        if not user:
            user = User(
                spotify_user_id=demo_user_id,
                spotify_uri="spotify:user:demo_user",
                access_token=demo_token,
                refresh_token="demo_refresh_token",
                token_expires_at=int((datetime.now() + timedelta(days=365)).timestamp()),
                display_name="Demo User",
                email="demo@moodify.com",
                profile_image_url="https://via.placeholder.com/150/6A5ACD/FFFFFF?text=Demo"
            )
            db.add(user)
            db.commit()
        
        return {
            "status": "success",
            "message": "Demo mode active",
            "redirect_url": f"{FRONTEND_URL}/?access_token={demo_token}&user_id={demo_user_id}"
        }
    
    if error:
        logger.error(f"OAuth error: {error}")
        return {
            "status": "error",
            "message": f"Authorization failed: {error}"
        }

    if not code:
        raise HTTPException(status_code=400, detail="No authorization code received")

    try:
        # Exchange code for tokens
        token_data = SpotifyClient.exchange_code_for_token(code)

        # Get user profile
        user_profile = SpotifyClient.get_current_user(token_data["access_token"])
        spotify_user_id = user_profile.get("id")

        # Calculate token expiration
        expires_at = int((datetime.now() + timedelta(seconds=token_data["expires_in"])).timestamp())

        # Check if user exists
        user = db.query(User).filter(User.spotify_user_id == spotify_user_id).first()

        if user:
            # Update existing user
            user.access_token = token_data["access_token"]
            user.refresh_token = token_data.get("refresh_token", user.refresh_token)
            user.token_expires_at = expires_at
            user.updated_at = datetime.now()
        else:
            # Create new user
            user = User(
                spotify_user_id=spotify_user_id,
                spotify_uri=user_profile.get("uri"),
                access_token=token_data["access_token"],
                refresh_token=token_data.get("refresh_token"),
                token_expires_at=expires_at,
                display_name=user_profile.get("display_name"),
                email=user_profile.get("email"),
                profile_image_url=user_profile.get("images", [{}])[0].get("url") if user_profile.get("images") else None
            )
            db.add(user)

        db.commit()

        logger.info(f"User authenticated: {spotify_user_id}")

        # Return redirect URL with access token
        return {
            "status": "success",
            "message": "Authentication successful",
            "redirect_url": f"{FRONTEND_URL}/callback?access_token={token_data['access_token']}&user_id={spotify_user_id}"
        }

    except Exception as e:
        logger.error(f"Callback error: {e}")
        raise HTTPException(status_code=500, detail="Failed to complete authentication")


@router.post("/refresh")
async def refresh_token(user_id: str, db: Session = Depends(get_db)):
    """Refresh user's access token"""
    try:
        user = db.query(User).filter(User.spotify_user_id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Check if token is expired
        if user.token_expires_at and user.token_expires_at < int(datetime.now().timestamp()):
            # Refresh token
            token_data = SpotifyClient.refresh_access_token(user.refresh_token)
            user.access_token = token_data["access_token"]
            user.token_expires_at = int((datetime.now() + timedelta(seconds=token_data["expires_in"])).timestamp())
            db.commit()
            logger.info(f"Token refreshed for user: {user_id}")

        return {
            "access_token": user.access_token,
            "token_type": "Bearer"
        }

    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(status_code=500, detail="Failed to refresh token")


@router.post("/logout")
async def logout(user_id: str, db: Session = Depends(get_db)):
    """Logout user (clear session)"""
    # In this implementation, logout is client-side only
    # We don't revoke tokens as we might need them for background tasks
    return {"status": "success", "message": "Logged out"}
