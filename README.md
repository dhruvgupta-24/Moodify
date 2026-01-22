# 🎵 Moodify - Mood & Context-Aware Music Recommendation System

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2+-61DAFB.svg)](https://reactjs.org/)
[![Spotify API](https://img.shields.io/badge/Spotify-API-1DB954.svg)](https://developer.spotify.com/)

> **Automatically organize your Spotify liked songs by mood and discover new music tailored to your context.**

---

## 🎯 Problem Statement

Music listeners keep all genres in a single "Liked Songs" playlist. When studying, sleeping, or working out, they want **context-appropriate songs** without manually creating multiple playlists.

**Moodify solves this** by:
- 🤖 **Automatically classifying** songs by mood (Study, Sleep, Gym, Chill)
- 🎧 **Dynamic mood-based playback** from your own library
- 🔍 **Smart recommendations** balancing popular hits and hidden gems
- 📊 **Explainable results** showing why each song fits a mood

---

## ✨ Features & Tech Stack

### 🎶 Core Features
- **Backend**: Python FastAPI, SQLAlchemy, SQLite/PostgreSQL
- **Frontend**: React 18, Vite, Axios
- **Authentication**: Spotify OAuth 2.0
- **Classification**: Rule-based algorithm (6 audio features)
- **Recommendations**: Cosine similarity with popularity balancing
- **API**: RESTful, auto-documented with OpenAPI

### 🎮 Playback Integration
- **▶️ Play on Spotify**: Click any song to play it on your phone/PC Spotify
- **🎵 Queue Mood Playlists**: Play entire mood playlists with one click
- **📤 Export Playlists**: Create real Spotify playlists from your moods
- **🔄 Seamless Control**: No switching apps - control playback from Moodify

### 🎭 Smart Features (NEW!)
- **🎭 Family Mode**: One-click filter to remove explicit content
- **🔄 Auto Queue Management**: Automatically clears previous queue when switching moods
- **💎 Smart Suggestions**: Recommendations split into Popular Tracks + Hidden Gems
- **➕ Quick Add to Queue**: Add recommended songs to queue without interrupting playback
- **🅴 Explicit Badges**: Visual indicators for content with explicit lyrics

See [PLAYBACK_FEATURES.md](PLAYBACK_FEATURES.md) for playback documentation.  
See [SMART_FEATURES.md](SMART_FEATURES.md) for smart queuing & family mode guide.  
See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design.  
See [SETUP.md](SETUP.md) for installation instructions.  
See [docs/](docs/) for algorithm explanations.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+, Node.js 18+, Spotify Developer Account

### Setup

```bash
# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env  # Add your Spotify credentials
python main.py  # Runs on http://localhost:8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev  # Runs on http://localhost:3000
```

Visit http://localhost:3000 and login with Spotify!

---

## 📊 How It Works

### Mood Classification

Each song is analyzed using Spotify audio features:
- **Study**: Medium energy (0.4-0.7), 90-130 BPM, neutral valence
- **Sleep**: Low energy (0.0-0.4), 60-100 BPM, soft
- **Gym**: High energy (0.7-1.0), 120-200 BPM, upbeat
- **Chill**: Balanced (0.3-0.65), 80-130 BPM, relaxed

### Recommendations

1. Calculate average features for selected mood (centroid)
2. Search Spotify for similar songs
3. Compute cosine similarity
4. Boost underhyped gems (popularity < 60)
5. Return top 15 with explanations

Example: *"Similar energy (92%) and tempo (88%) to your study playlist"*

---

## 🎓 Project Highlights (Resume)

This demonstrates:
- **Full-stack development** (React + Python + REST API)
- **OAuth 2.0 integration** (Spotify authentication)
- **Algorithm design** (classification + similarity search)
- **Database modeling** (normalized schema with SQLAlchemy)
- **Clean architecture** (modular, documented, type-safe)
- **Explainability** (every result has a reason)

---

## 📂 Key Files

- [backend/main.py](backend/main.py) - FastAPI app
- [backend/mood_classifier.py](backend/mood_classifier.py) - Classification logic
- [backend/recommender.py](backend/recommender.py) - Recommendation engine
- [frontend/src/App.jsx](frontend/src/App.jsx) - React app
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- [docs/MOOD_LOGIC.md](docs/MOOD_LOGIC.md) - Detailed algorithms

---

**Created by Dhruv** | Resume project showcasing full-stack + ML algorithms  
**Star ⭐ if helpful!**