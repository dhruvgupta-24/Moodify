"""
Models and Pydantic schemas
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# Pydantic Schemas

class AudioFeaturesBase(BaseModel):
    energy: float
    tempo: float
    valence: float
    acousticness: float
    loudness: float
    danceability: float


class AudioFeaturesResponse(AudioFeaturesBase):
    instrumentalness: float
    liveness: float
    speechiness: float
    key: int
    mode: int
    time_signature: int


class TrackBase(BaseModel):
    spotify_track_id: str
    title: str
    artist: str
    album: Optional[str] = None
    popularity: int


class TrackResponse(TrackBase):
    spotify_uri: str
    external_url: Optional[str] = None
    image_url: Optional[str] = None
    duration_ms: int
    explicit: bool
    mood: Optional[str] = None
    mood_confidence: Optional[float] = None


class MoodClassificationResponse(BaseModel):
    spotify_track_id: str
    mood: str
    confidence: float


class PlaylistResponse(BaseModel):
    """Track in a playlist with explanation"""
    spotify_track_id: str
    title: str
    artist: str
    album: Optional[str] = None
    mood: str
    confidence: float
    spotify_uri: str
    image_url: Optional[str] = None
    reason: Optional[str] = None


class RecommendationResponse(BaseModel):
    """Recommendation with explanation"""
    spotify_track_id: str
    title: str
    artist: str
    popularity: int
    similarity_score: float
    energy_similarity: float
    tempo_similarity: float
    valence_similarity: float
    acousticness_similarity: float
    danceability_similarity: float
    reason: str
    spotify_uri: str
    image_url: Optional[str] = None


class UserProfileResponse(BaseModel):
    """User profile information"""
    display_name: str
    email: Optional[str] = None
    profile_image_url: Optional[str] = None
    total_tracks: int
    last_sync: Optional[datetime] = None


class UserStatsResponse(BaseModel):
    """Mood distribution statistics"""
    total_tracks: int
    study_count: int
    sleep_count: int
    gym_count: int
    chill_count: int
    unclassified_count: int


class MoodPlaylistsResponse(BaseModel):
    """Available moods with track counts"""
    moods: dict  # e.g., {"study": 45, "sleep": 32, "gym": 28, "chill": 52}
    total_classified: int
    total_unclassified: int


class SyncResponse(BaseModel):
    """Response from sync operation"""
    status: str
    message: str
    tracks_synced: int
    new_features_fetched: int
    moods_classified: int


class AuthCallbackResponse(BaseModel):
    """Response after Spotify OAuth callback"""
    status: str
    message: str
    redirect_url: str


class AuthTokenResponse(BaseModel):
    """Token response"""
    access_token: str
    token_type: str = "bearer"


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: Optional[str] = None


# Database Models (ORM)

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    spotify_user_id = Column(String, unique=True, nullable=False)
    spotify_uri = Column(String, unique=True, nullable=False)
    access_token = Column(String, nullable=False)
    refresh_token = Column(String, nullable=False)
    token_expires_at = Column(Integer)
    display_name = Column(String)
    email = Column(String)
    profile_image_url = Column(String)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    tracks = relationship("Track", back_populates="user")
    recommendations = relationship("Recommendation", back_populates="user")


class Track(Base):
    __tablename__ = "tracks"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    spotify_track_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    artist = Column(String, nullable=False)
    album = Column(String)
    popularity = Column(Integer)
    duration_ms = Column(Integer)
    explicit = Column(Boolean)
    spotify_uri = Column(String)
    external_url = Column(String)
    image_url = Column(String)
    added_at = Column(TIMESTAMP)
    cached_at = Column(TIMESTAMP, server_default=func.now())

    user = relationship("User", back_populates="tracks")
    audio_features = relationship("AudioFeatures", uselist=False, back_populates="track")
    mood_classification = relationship("MoodClassification", uselist=False, back_populates="track")


class AudioFeatures(Base):
    __tablename__ = "audio_features"

    id = Column(Integer, primary_key=True)
    spotify_track_id = Column(String, ForeignKey("tracks.spotify_track_id", ondelete="CASCADE"), unique=True, nullable=False)
    energy = Column(Float)
    tempo = Column(Float)
    valence = Column(Float)
    acousticness = Column(Float)
    loudness = Column(Float)
    danceability = Column(Float)
    instrumentalness = Column(Float)
    liveness = Column(Float)
    speechiness = Column(Float)
    key = Column(Integer)
    mode = Column(Integer)
    time_signature = Column(Integer)
    cached_at = Column(TIMESTAMP, server_default=func.now())

    track = relationship("Track", back_populates="audio_features")


class MoodClassification(Base):
    __tablename__ = "mood_classifications"

    id = Column(Integer, primary_key=True)
    spotify_track_id = Column(String, ForeignKey("audio_features.spotify_track_id", ondelete="CASCADE"), nullable=False)
    mood = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    classified_at = Column(TIMESTAMP, server_default=func.now())

    track = relationship("AudioFeatures")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    seed_mood = Column(String, nullable=False)
    spotify_track_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    artist = Column(String, nullable=False)
    popularity = Column(Integer)
    similarity_score = Column(Float)
    energy_similarity = Column(Float)
    tempo_similarity = Column(Float)
    valence_similarity = Column(Float)
    acousticness_similarity = Column(Float)
    danceability_similarity = Column(Float)
    reason = Column(String)
    recommended_at = Column(TIMESTAMP, server_default=func.now())

    user = relationship("User", back_populates="recommendations")
