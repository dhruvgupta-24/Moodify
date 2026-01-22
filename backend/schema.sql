-- Moodify Database Schema (SQLite)

-- Users table: Store Spotify user credentials
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    spotify_user_id TEXT UNIQUE NOT NULL,
    spotify_uri TEXT UNIQUE NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT NOT NULL,
    token_expires_at INTEGER,
    display_name TEXT,
    email TEXT,
    profile_image_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tracks table: User's liked songs from Spotify
CREATE TABLE IF NOT EXISTS tracks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    spotify_track_id TEXT NOT NULL,
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    album TEXT,
    popularity INTEGER,
    duration_ms INTEGER,
    explicit BOOLEAN,
    spotify_uri TEXT,
    external_url TEXT,
    image_url TEXT,
    added_at TIMESTAMP,
    cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, spotify_track_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Audio features table: Spotify audio features for each track
CREATE TABLE IF NOT EXISTS audio_features (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    spotify_track_id TEXT UNIQUE NOT NULL,
    energy REAL,                  -- 0.0-1.0: intensity/activity
    tempo REAL,                   -- BPM (beats per minute)
    valence REAL,                 -- 0.0-1.0: positivity
    acousticness REAL,            -- 0.0-1.0: likelihood acoustic
    loudness REAL,                -- dB: typical -60 to 0
    danceability REAL,            -- 0.0-1.0: suitability for dancing
    instrumentalness REAL,        -- 0.0-1.0: likelihood no vocals
    liveness REAL,                -- 0.0-1.0: audience presence
    speechiness REAL,             -- 0.0-1.0: detected spoken words
    key INTEGER,                  -- pitches (0-11)
    mode INTEGER,                 -- major (1) or minor (0)
    time_signature INTEGER,       -- beats per measure
    cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (spotify_track_id) REFERENCES tracks(spotify_track_id) ON DELETE CASCADE
);

-- Mood classifications table: Maps tracks to moods with confidence
CREATE TABLE IF NOT EXISTS mood_classifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    spotify_track_id TEXT NOT NULL,
    mood TEXT NOT NULL,           -- 'study', 'sleep', 'gym', 'chill'
    confidence REAL NOT NULL,     -- 0.0-1.0: confidence in classification
    classified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(spotify_track_id, mood),
    FOREIGN KEY (spotify_track_id) REFERENCES audio_features(spotify_track_id) ON DELETE CASCADE
);

-- Recommendations table: Track recommendations with explainability
CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    seed_mood TEXT NOT NULL,      -- The mood this recommendation is for
    spotify_track_id TEXT NOT NULL,
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    popularity INTEGER,
    similarity_score REAL,        -- 0.0-1.0: cosine similarity
    energy_similarity REAL,
    tempo_similarity REAL,
    valence_similarity REAL,
    acousticness_similarity REAL,
    danceability_similarity REAL,
    reason TEXT,                  -- Explanation: "Similar energy (0.8) and tempo (0.75)..."
    recommended_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_tracks_user ON tracks(user_id);
CREATE INDEX IF NOT EXISTS idx_tracks_spotify_id ON tracks(spotify_track_id);
CREATE INDEX IF NOT EXISTS idx_mood_classifications_track ON mood_classifications(spotify_track_id);
CREATE INDEX IF NOT EXISTS idx_mood_classifications_mood ON mood_classifications(mood);
CREATE INDEX IF NOT EXISTS idx_audio_features_track ON audio_features(spotify_track_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_recommendations_mood ON recommendations(seed_mood);
