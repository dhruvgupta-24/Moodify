# Moodify - Setup & Deployment Guide

## Prerequisites

- **Python 3.9+**
- **Node.js 18+** and npm
- **Spotify Developer Account** (free)

---

## Step 1: Spotify API Credentials

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Click "Create an App"
3. Fill in:
   - App name: "Moodify"
   - App description: "Mood-based music recommendation system"
   - Redirect URI: `http://localhost:8000/api/auth/callback`
4. Click "Create"
5. Note down:
   - **Client ID**
   - **Client Secret** (click "Show Client Secret")

### OAuth Scopes
Moodify requests the following Spotify permissions:
- `user-library-read` - Access your liked songs
- `user-read-private` - Access profile info
- `user-read-email` - Access email address
- `user-modify-playback-state` - **NEW:** Control playback on your devices
- `user-read-playback-state` - **NEW:** Read current playback state
- `user-read-currently-playing` - **NEW:** See what's currently playing
- `playlist-modify-public` - **NEW:** Create public playlists
- `playlist-modify-private` - **NEW:** Create private playlists

**Note:** If you previously logged into Moodify before the playback features were added, you'll need to log out and log back in to grant the new permissions.

---

## Step 2: Backend Setup

### 2.1 Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

Or with a virtual environment (recommended):

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2.2 Configure Environment

Create a `.env` file in the `backend/` directory:

```bash
cd backend
cp .env.example .env
```

Edit `.env` with your Spotify credentials:

```env
SPOTIFY_CLIENT_ID=your_spotify_client_id_here
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here
SPOTIFY_REDIRECT_URI=http://localhost:8000/api/auth/callback

DATABASE_URL=sqlite:///./moodify.db
DEBUG=true
ENVIRONMENT=development
FRONTEND_URL=http://localhost:3000
```

### 2.3 Initialize Database

The database will be automatically initialized when you start the server. Schema is in `backend/schema.sql`.

### 2.4 Start Backend Server

```bash
cd backend
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend should now be running at: **http://localhost:8000**

Check health: http://localhost:8000/api/health

API docs: http://localhost:8000/docs

---

## Step 3: Frontend Setup

### 3.1 Install Dependencies

```bash
cd frontend
npm install
```

### 3.2 Start Frontend Dev Server

```bash
cd frontend
npm run dev
```

Frontend should now be running at: **http://localhost:3000**

---

## Step 4: First Use

1. Open **http://localhost:3000** in your browser
2. Click "Login with Spotify"
3. Authorize the app
4. You'll be redirected back
5. Click "Sync My Music"
6. Wait for sync to complete (may take 1-2 minutes depending on library size)
7. Browse your mood-based playlists!
8. Click "Recommendations" to discover new music

---

## Folder Structure

```
Moodify/
├── backend/
│   ├── routes/
│   │   ├── auth.py          # OAuth routes
│   │   ├── tracks.py        # Track management
│   │   ├── playlists.py     # Mood playlists
│   │   ├── recommendations.py  # Recommendations
│   │   └── user.py          # User profile/stats
│   ├── main.py              # FastAPI app entry
│   ├── database.py          # SQLAlchemy setup
│   ├── models.py            # DB models & schemas
│   ├── spotify_client.py    # Spotify API wrapper
│   ├── mood_classifier.py   # Mood classification logic
│   ├── recommender.py       # Recommendation engine
│   ├── schema.sql           # Database schema
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment template
│   └── .env                 # Your credentials (gitignored)
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.jsx
│   │   │   ├── Callback.jsx
│   │   │   ├── Home.jsx
│   │   │   ├── MoodSelector.jsx
│   │   │   ├── Playlist.jsx
│   │   │   └── Recommendations.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── api.js           # API client
│   │   └── styles.css       # Global styles
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── docs/
│   ├── MOOD_LOGIC.md        # Mood classification explanation
│   └── RECOMMENDATION_ALGORITHM.md  # Recommendation algorithm
│
├── ARCHITECTURE.md          # System architecture
└── README.md
```

---

## Troubleshooting

### Backend Issues

**"Module not found"**
```bash
pip install -r requirements.txt
```

**"Database error"**
- Delete `moodify.db` and restart server
- Check that `schema.sql` exists

**"Spotify API error"**
- Verify `.env` credentials are correct
- Check redirect URI matches Spotify Dashboard settings

### Frontend Issues

**"Cannot connect to backend"**
- Ensure backend is running on port 8000
- Check browser console for CORS errors

**"npm install fails"**
```bash
rm -rf node_modules package-lock.json
npm install
```

**"Vite not starting"**
- Ensure Node.js 18+ is installed
- Try: `npm cache clean --force`

---

## Production Deployment

### Backend (Option 1: Heroku)

1. Install Heroku CLI
2. Create Heroku app:
   ```bash
   heroku create moodify-backend
   ```
3. Add Postgres addon:
   ```bash
   heroku addons:create heroku-postgresql:mini
   ```
4. Set environment variables:
   ```bash
   heroku config:set SPOTIFY_CLIENT_ID=...
   heroku config:set SPOTIFY_CLIENT_SECRET=...
   heroku config:set SPOTIFY_REDIRECT_URI=https://moodify-backend.herokuapp.com/api/auth/callback
   ```
5. Deploy:
   ```bash
   git push heroku main
   ```

### Backend (Option 2: AWS EC2)

1. Launch Ubuntu EC2 instance
2. Install Python, pip, nginx
3. Clone repo, install dependencies
4. Use Gunicorn:
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```
5. Configure nginx reverse proxy
6. Set up SSL with Let's Encrypt

### Frontend (Vercel)

1. Install Vercel CLI: `npm i -g vercel`
2. Deploy:
   ```bash
   cd frontend
   vercel
   ```
3. Update `src/api.js` with production backend URL
4. Redeploy: `vercel --prod`

### Environment Variables (Production)

Update these in production:
- `SPOTIFY_REDIRECT_URI`: Use production URL
- `FRONTEND_URL`: Use production frontend URL
- `DATABASE_URL`: Use PostgreSQL URL (not SQLite)
- `DEBUG`: Set to `false`
- `ENVIRONMENT`: Set to `production`

---

## Testing

### Test Backend

```bash
# Health check
curl http://localhost:8000/api/health

# Auth URL
curl http://localhost:8000/api/auth/login
```

### Test Frontend

Open http://localhost:3000 and click through:
1. Login
2. Sync
3. View playlists
4. Get recommendations

---

## Performance Notes

- **Initial sync**: ~1-2 minutes for 500 songs
- **Mood classification**: ~500 tracks/second
- **Recommendations**: ~1-2 seconds per mood
- **Database**: SQLite is fine for <10,000 tracks
- **Scaling**: Switch to PostgreSQL for >10,000 tracks

---

## API Rate Limits

Spotify API limits:
- **Liked Songs**: 50 tracks/request, paginated
- **Audio Features**: 100 tracks/request
- **Search**: 20 results/request
- **Rate limit**: ~180 requests/minute

If you hit rate limits, the sync will retry with exponential backoff.

---

## Security Considerations

1. **Never commit `.env`** (already in `.gitignore`)
2. **Refresh tokens** are stored in DB (encrypt in production)
3. **CORS** is enabled for `localhost:3000` (update for production)
4. **No user passwords** (Spotify OAuth only)

---

## Future Enhancements

- [ ] Export playlists to Spotify
- [ ] More moods (happy, sad, energetic, calm, etc.)
- [ ] Time-based auto-sync
- [ ] Machine learning mood classifier
- [ ] Collaborative filtering recommendations
- [ ] Social features (share playlists)

---

## Support

For issues:
1. Check logs: Backend terminal & browser console
2. Verify environment variables
3. Test API endpoints with `/docs`
4. Check Spotify API status: https://developer.spotify.com/status

---

## License

This is a portfolio/resume project. Feel free to use, modify, and learn from it!

---

**Created by:** Dhruv
**Tech Stack:** Python (FastAPI), React, SQLite, Spotify Web API
**Purpose:** Resume project demonstrating full-stack development, API integration, and algorithmic thinking
