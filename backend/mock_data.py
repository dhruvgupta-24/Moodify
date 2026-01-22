"""Mock Spotify data for demo mode"""

MOCK_SONGS = {
    "happy": [
        {
            "id": "1",
            "name": "Good Vibes",
            "artists": [{"name": "Sunny Days"}],
            "album": {"name": "Summer Collection", "images": [{"url": "https://via.placeholder.com/300/FFD700/000000?text=Good+Vibes"}]},
            "duration_ms": 215000,
            "uri": "spotify:track:mock1",
            "audio_features": {
                "valence": 0.85,
                "energy": 0.80,
                "danceability": 0.75,
                "tempo": 128,
                "acousticness": 0.2
            }
        },
        {
            "id": "2",
            "name": "Dancing in the Sun",
            "artists": [{"name": "The Joyful Band"}],
            "album": {"name": "Happiness", "images": [{"url": "https://via.placeholder.com/300/FFA500/000000?text=Dancing"}]},
            "duration_ms": 198000,
            "uri": "spotify:track:mock2",
            "audio_features": {
                "valence": 0.90,
                "energy": 0.85,
                "danceability": 0.88,
                "tempo": 135,
                "acousticness": 0.1
            }
        },
        {
            "id": "3",
            "name": "Celebration Time",
            "artists": [{"name": "Party People"}],
            "album": {"name": "Greatest Hits", "images": [{"url": "https://via.placeholder.com/300/FFFF00/000000?text=Celebration"}]},
            "duration_ms": 205000,
            "uri": "spotify:track:mock3",
            "audio_features": {
                "valence": 0.88,
                "energy": 0.82,
                "danceability": 0.80,
                "tempo": 125,
                "acousticness": 0.15
            }
        }
    ],
    "sad": [
        {
            "id": "4",
            "name": "Tears in the Rain",
            "artists": [{"name": "Melancholy Soul"}],
            "album": {"name": "Broken Hearts", "images": [{"url": "https://via.placeholder.com/300/4169E1/FFFFFF?text=Tears"}]},
            "duration_ms": 245000,
            "uri": "spotify:track:mock4",
            "audio_features": {
                "valence": 0.20,
                "energy": 0.30,
                "danceability": 0.35,
                "tempo": 75,
                "acousticness": 0.75
            }
        },
        {
            "id": "5",
            "name": "Empty Room",
            "artists": [{"name": "Lonely Nights"}],
            "album": {"name": "Solitude", "images": [{"url": "https://via.placeholder.com/300/000080/FFFFFF?text=Empty"}]},
            "duration_ms": 268000,
            "uri": "spotify:track:mock5",
            "audio_features": {
                "valence": 0.15,
                "energy": 0.25,
                "danceability": 0.30,
                "tempo": 68,
                "acousticness": 0.85
            }
        },
        {
            "id": "6",
            "name": "Goodbye Forever",
            "artists": [{"name": "Heartbreak Avenue"}],
            "album": {"name": "The End", "images": [{"url": "https://via.placeholder.com/300/191970/FFFFFF?text=Goodbye"}]},
            "duration_ms": 280000,
            "uri": "spotify:track:mock6",
            "audio_features": {
                "valence": 0.18,
                "energy": 0.28,
                "danceability": 0.32,
                "tempo": 72,
                "acousticness": 0.80
            }
        }
    ],
    "energetic": [
        {
            "id": "7",
            "name": "Power Rush",
            "artists": [{"name": "Electric Storm"}],
            "album": {"name": "High Voltage", "images": [{"url": "https://via.placeholder.com/300/FF0000/FFFFFF?text=Power"}]},
            "duration_ms": 185000,
            "uri": "spotify:track:mock7",
            "audio_features": {
                "valence": 0.75,
                "energy": 0.95,
                "danceability": 0.70,
                "tempo": 145,
                "acousticness": 0.05
            }
        },
        {
            "id": "8",
            "name": "Adrenaline",
            "artists": [{"name": "The Pumped"}],
            "album": {"name": "Gym Beats", "images": [{"url": "https://via.placeholder.com/300/DC143C/FFFFFF?text=Adrenaline"}]},
            "duration_ms": 195000,
            "uri": "spotify:track:mock8",
            "audio_features": {
                "valence": 0.70,
                "energy": 0.98,
                "danceability": 0.75,
                "tempo": 150,
                "acousticness": 0.03
            }
        },
        {
            "id": "9",
            "name": "Maximum Drive",
            "artists": [{"name": "Intensity"}],
            "album": {"name": "Motivation", "images": [{"url": "https://via.placeholder.com/300/8B0000/FFFFFF?text=Drive"}]},
            "duration_ms": 178000,
            "uri": "spotify:track:mock9",
            "audio_features": {
                "valence": 0.72,
                "energy": 0.96,
                "danceability": 0.72,
                "tempo": 148,
                "acousticness": 0.04
            }
        }
    ],
    "calm": [
        {
            "id": "10",
            "name": "Peaceful Waters",
            "artists": [{"name": "Serenity Now"}],
            "album": {"name": "Meditation", "images": [{"url": "https://via.placeholder.com/300/87CEEB/000000?text=Peaceful"}]},
            "duration_ms": 325000,
            "uri": "spotify:track:mock10",
            "audio_features": {
                "valence": 0.50,
                "energy": 0.15,
                "danceability": 0.25,
                "tempo": 60,
                "acousticness": 0.90
            }
        },
        {
            "id": "11",
            "name": "Morning Dew",
            "artists": [{"name": "Zen Garden"}],
            "album": {"name": "Tranquility", "images": [{"url": "https://via.placeholder.com/300/B0E0E6/000000?text=Morning"}]},
            "duration_ms": 310000,
            "uri": "spotify:track:mock11",
            "audio_features": {
                "valence": 0.55,
                "energy": 0.18,
                "danceability": 0.22,
                "tempo": 62,
                "acousticness": 0.92
            }
        },
        {
            "id": "12",
            "name": "Breathe Easy",
            "artists": [{"name": "Calm Collective"}],
            "album": {"name": "Relaxation", "images": [{"url": "https://via.placeholder.com/300/ADD8E6/000000?text=Breathe"}]},
            "duration_ms": 340000,
            "uri": "spotify:track:mock12",
            "audio_features": {
                "valence": 0.52,
                "energy": 0.12,
                "danceability": 0.20,
                "tempo": 58,
                "acousticness": 0.95
            }
        }
    ],
    "romantic": [
        {
            "id": "13",
            "name": "Love's Embrace",
            "artists": [{"name": "The Romantics"}],
            "album": {"name": "Heart & Soul", "images": [{"url": "https://via.placeholder.com/300/FF69B4/FFFFFF?text=Love"}]},
            "duration_ms": 235000,
            "uri": "spotify:track:mock13",
            "audio_features": {
                "valence": 0.70,
                "energy": 0.45,
                "danceability": 0.55,
                "tempo": 95,
                "acousticness": 0.55
            }
        },
        {
            "id": "14",
            "name": "You and Me",
            "artists": [{"name": "Sweet Harmony"}],
            "album": {"name": "Together Forever", "images": [{"url": "https://via.placeholder.com/300/FF1493/FFFFFF?text=You+Me"}]},
            "duration_ms": 248000,
            "uri": "spotify:track:mock14",
            "audio_features": {
                "valence": 0.75,
                "energy": 0.50,
                "danceability": 0.60,
                "tempo": 98,
                "acousticness": 0.50
            }
        },
        {
            "id": "15",
            "name": "Moonlight Kiss",
            "artists": [{"name": "Passion Project"}],
            "album": {"name": "Romance", "images": [{"url": "https://via.placeholder.com/300/C71585/FFFFFF?text=Moonlight"}]},
            "duration_ms": 265000,
            "uri": "spotify:track:mock15",
            "audio_features": {
                "valence": 0.72,
                "energy": 0.42,
                "danceability": 0.52,
                "tempo": 92,
                "acousticness": 0.60
            }
        }
    ]
}

MOCK_USER = {
    "id": "demo_user",
    "display_name": "Demo User",
    "email": "demo@moodify.com",
    "images": [{"url": "https://via.placeholder.com/150/6A5ACD/FFFFFF?text=Demo"}]
}

MOCK_PLAYLISTS = [
    {
        "id": "playlist_1",
        "name": "My Happy Mix",
        "images": [{"url": "https://via.placeholder.com/300/FFD700/000000?text=Happy+Mix"}],
        "tracks": {"total": 25},
        "owner": {"display_name": "Demo User"}
    },
    {
        "id": "playlist_2",
        "name": "Chill Vibes",
        "images": [{"url": "https://via.placeholder.com/300/87CEEB/000000?text=Chill"}],
        "tracks": {"total": 30},
        "owner": {"display_name": "Demo User"}
    },
    {
        "id": "playlist_3",
        "name": "Workout Energy",
        "images": [{"url": "https://via.placeholder.com/300/FF0000/FFFFFF?text=Workout"}],
        "tracks": {"total": 20},
        "owner": {"display_name": "Demo User"}
    }
]

def get_mock_recommendations(mood: str, limit: int = 10):
    """Get mock song recommendations for a given mood"""
    mood_lower = mood.lower()
    songs = MOCK_SONGS.get(mood_lower, MOCK_SONGS["happy"])
    # Repeat songs to reach the limit
    while len(songs) < limit:
        songs = songs + songs
    return songs[:limit]
