import { useState, useEffect } from 'react';
import { getRecommendations, addToQueue } from '../api';

function Recommendations({ mood, userId }) {
  const [loading, setLoading] = useState(false);
  const [popular, setPopular] = useState([]);
  const [hiddenGems, setHiddenGems] = useState([]);
  const [addingToQueue, setAddingToQueue] = useState({});

  useEffect(() => {
    // Auto-load recommendations when mood changes
    loadRecommendations();
  }, [mood, userId]);

  const loadRecommendations = async () => {
    try {
      setLoading(true);
      const data = await getRecommendations(mood, userId, 15, true);
      setPopular(data.popular?.tracks || []);
      setHiddenGems(data.hidden_gems?.tracks || []);
    } catch (error) {
      console.error('Error loading recommendations:', error);
      if (error.response?.status === 400) {
        alert('You need at least a few songs in this mood to get recommendations.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleAddToQueue = async (trackUri, trackTitle) => {
    try {
      setAddingToQueue(prev => ({ ...prev, [trackUri]: true }));
      await addToQueue(userId, trackUri);
      alert(`Added "${trackTitle}" to your queue!`);
    } catch (error) {
      console.error('Error adding to queue:', error);
      if (error.response?.status === 404) {
        alert('No active Spotify device found. Please open Spotify first.');
      } else {
        alert('Error adding to queue. Please try again.');
      }
    } finally {
      setAddingToQueue(prev => ({ ...prev, [trackUri]: false }));
    }
  };

  const renderTrack = (rec, index) => (
    <div key={index} className="recommendation-item">
      <div className="rec-title">
        {rec.title}
        {rec.explicit && <span className="explicit-badge" title="Explicit content">🅴</span>}
      </div>
      <div className="rec-artist">{rec.artist}</div>
      
      <div className="rec-scores">
        <div className="rec-score">
          Match: {(rec.similarity_score * 100).toFixed(0)}%
        </div>
        <div className="rec-score">
          Popularity: {rec.popularity}
        </div>
      </div>
      
      <div className="rec-reason">
        {rec.reason}
      </div>
      
      {rec.spotify_uri && (
        <div style={{ marginTop: '10px', display: 'flex', gap: '10px' }}>
          <button
            onClick={() => handleAddToQueue(rec.spotify_uri, rec.title)}
            disabled={addingToQueue[rec.spotify_uri]}
            className="btn btn-primary"
            style={{ fontSize: '12px', padding: '5px 15px' }}
          >
            {addingToQueue[rec.spotify_uri] ? 'Adding...' : '➕ Add to Queue'}
          </button>
          <a 
            href={rec.spotify_uri} 
            target="_blank" 
            rel="noopener noreferrer"
            className="btn btn-secondary"
            style={{ fontSize: '12px', padding: '5px 10px' }}
          >
            Open in Spotify
          </a>
        </div>
      )}
    </div>
  );

  return (
    <div className="recommendations-section">
      <div className="recommendations-header">
        <h2>Recommendations for {mood.toUpperCase()}</h2>
        <button 
          className="btn" 
          onClick={loadRecommendations} 
          disabled={loading}
        >
          {loading ? 'Loading...' : 'Refresh'}
        </button>
      </div>

      {loading && popular.length === 0 && hiddenGems.length === 0 && (
        <div className="loading">
          <div className="spinner"></div>
          <p style={{ marginTop: '20px' }}>Finding perfect songs for you...</p>
        </div>
      )}

      {!loading && popular.length === 0 && hiddenGems.length === 0 && (
        <div className="empty-state">
          <p>No recommendations available yet.</p>
          <p><small>Try syncing more songs or selecting a different mood.</small></p>
        </div>
      )}

      {popular.length > 0 && (
        <div className="recommendation-category">
          <h3>🔥 Popular Tracks ({popular.length})</h3>
          <p className="category-desc">Trending songs in this mood</p>
          <div>
            {popular.map((rec, index) => renderTrack(rec, `pop-${index}`))}
          </div>
        </div>
      )}

      {hiddenGems.length > 0 && (
        <div className="recommendation-category">
          <h3>💎 Hidden Gems ({hiddenGems.length})</h3>
          <p className="category-desc">Underrated tracks you might love</p>
          <div>
            {hiddenGems.map((rec, index) => renderTrack(rec, `gem-${index}`))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Recommendations;
