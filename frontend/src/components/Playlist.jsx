import { useState, useEffect } from 'react';
import { getMoodPlaylist, playTrack, playMoodPlaylist } from '../api';

function Playlist({ mood, userId }) {
  const [loading, setLoading] = useState(true);
  const [playlist, setPlaylist] = useState(null);
  const [page, setPage] = useState(0);
  const [playingAll, setPlayingAll] = useState(false);
  const [cleanMode, setCleanMode] = useState(false);
  const limit = 20;

  useEffect(() => {
    loadPlaylist();
  }, [mood, userId, page, cleanMode]);

  const loadPlaylist = async () => {
    try {
      setLoading(true);
      const data = await getMoodPlaylist(mood, userId, page * limit, limit, cleanMode);
      setPlaylist(data);
    } catch (error) {
      console.error('Error loading playlist:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePlayTrack = async (trackUri) => {
    try {
      await playTrack(userId, trackUri);
      alert('Now playing on your Spotify!');
    } catch (error) {
      console.error('Error playing track:', error);
      if (error.response?.status === 404) {
        alert('No active Spotify device found. Please open Spotify on your phone or PC first.');
      } else {
        alert('Error playing track. Please try again.');
      }
    }
  };

  const handlePlayAll = async () => {
    try {
      setPlayingAll(true);
      await playMoodPlaylist(userId, mood, null, 50, cleanMode);
      alert(`Playing ${mood} playlist on your Spotify!${cleanMode ? ' (clean version)' : ''}`);
    } catch (error) {
      console.error('Error playing playlist:', error);
      if (error.response?.status === 404) {
        alert('No active Spotify device found. Please open Spotify on your phone or PC first.');
      } else {
        alert('Error playing playlist. Please try again.');
      }
    } finally {
      setPlayingAll(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  if (!playlist || playlist.tracks.length === 0) {
    return (
      <div className="empty-state">
        <p>No songs found for this mood.</p>
      </div>
    );
  }

  const totalPages = Math.ceil(playlist.total / limit);

  return (
    <div>
      <div className="playlist-header">
        <h2>{mood.toUpperCase()} Playlist</h2>
        <div className="stats">
          {playlist.total} songs total
          {cleanMode && ' (clean only)'}
        </div>
        <div className="playlist-controls">
          <label className="clean-mode-toggle">
            <input 
              type="checkbox" 
              checked={cleanMode} 
              onChange={(e) => setCleanMode(e.target.checked)}
            />
            <span>🎭 Family Mode (Clean Only)</span>
          </label>
          <button 
            onClick={handlePlayAll} 
            disabled={playingAll}
            className="play-all-btn"
          >
            {playingAll ? 'Loading...' : `▶ Play All${cleanMode ? ' (Clean)' : ''}`}
          </button>
        </div>
      </div>

      <div className="tracks-list">
        {playlist.tracks.map((track) => (
          <div key={track.spotify_track_id} className="track-item">
            <div className="track-image">
              {track.image_url && <img src={track.image_url} alt={track.title} />}
            </div>
            <div className="track-info">
              <div className="track-title">
                {track.title}
                {track.explicit && <span className="explicit-badge" title="Explicit content">🅴</span>}
              </div>
              <div className="track-artist">{track.artist}</div>
              <div className="track-metadata">
                <span className="mood-badge">{track.mood}</span>
                <span className="confidence">{(track.confidence * 100).toFixed(0)}% confidence</span>
              </div>
              {track.reason && <div className="reason">{track.reason}</div>}
            </div>
            <button 
              onClick={() => handlePlayTrack(track.spotify_uri)}
              className="play-btn"
              title="Play on Spotify"
            >
              ▶
            </button>
          </div>
        ))}
      </div>

      {totalPages > 1 && (
        <div className="pagination">
          <button onClick={() => setPage(p => Math.max(0, p - 1))} disabled={page === 0}>
            Previous
          </button>
          <div className="info">
            Page {page + 1} of {totalPages}
          </div>
          <button onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))} disabled={page >= totalPages - 1}>
            Next
          </button>
        </div>
      )}
    </div>
  );
}

export default Playlist;
