import { useState, useEffect } from 'react';
import { getUserProfile, getUserStats, syncTracks, getAllPlaylists, exportPlaylist } from '../api';
import MoodSelector from './MoodSelector';
import Playlist from './Playlist';
import Recommendations from './Recommendations';

function Home({ user, onLogout }) {
  const isDemo = user?.userId === 'demo_user';
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [profile, setProfile] = useState(null);
  const [stats, setStats] = useState(null);
  const [moods, setMoods] = useState(null);
  const [selectedMood, setSelectedMood] = useState(null);
  const [view, setView] = useState('playlists'); // 'playlists' or 'recommendations'

  useEffect(() => {
    if (isDemo) {
      // In demo mode we don't load real Spotify data
      setLoading(false);
      if (!selectedMood) {
        setSelectedMood('happy');
      }
      return;
    }

    loadData();
  }, [user.userId, isDemo]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [profileData, statsData, moodsData] = await Promise.all([
        getUserProfile(user.userId),
        getUserStats(user.userId),
        getAllPlaylists(user.userId),
      ]);
      setProfile(profileData);
      setStats(statsData);
      setMoods(moodsData);
      
      // Auto-select first mood with tracks
      if (!selectedMood && moodsData?.moods) {
        const firstMood = Object.keys(moodsData.moods).find(m => moodsData.moods[m] > 0);
        if (firstMood) setSelectedMood(firstMood);
      }
    } catch (error) {
      console.error('Error loading data:', error);
      if (error.response?.status === 404) {
        // User needs to sync
        handleSync();
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSync = async () => {
    if (isDemo) {
      alert('Sync is disabled in demo mode.');
      return;
    }
    if (syncing) return;
    
    const confirmed = window.confirm(
      'This will fetch all your liked songs from Spotify and classify them by mood. ' +
      'It may take a minute or two. Continue?'
    );
    
    if (!confirmed) return;

    try {
      setSyncing(true);
      await syncTracks(user.userId);
      alert('Sync complete! Your music has been organized by mood.');
      await loadData();
    } catch (error) {
      console.error('Sync error:', error);
      alert('Failed to sync. Please try again.');
    } finally {
      setSyncing(false);
    }
  };

  const handleExportPlaylist = async () => {
    if (isDemo) {
      alert('Export to Spotify is disabled in demo mode.');
      return;
    }
    if (!selectedMood || exporting) return;

    const playlistName = window.prompt(
      `Enter a name for your ${selectedMood} playlist:`,
      `Moodify - ${selectedMood.charAt(0).toUpperCase() + selectedMood.slice(1)}`
    );

    if (!playlistName) return;

    try {
      setExporting(true);
      const result = await exportPlaylist(user.userId, selectedMood, playlistName, true);
      const viewOnSpotify = window.confirm(
        `Success! Created playlist "${playlistName}" with ${result.track_count} songs.\n\n` +
        'Open in Spotify now?'
      );
      
      if (viewOnSpotify && result.playlist_url) {
        window.open(result.playlist_url, '_blank');
      }
    } catch (error) {
      console.error('Export error:', error);
      alert('Failed to export playlist. Please try again.');
    } finally {
      setExporting(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p style={{ marginTop: '20px' }}>Loading...</p>
      </div>
    );
  }

  // Demo mode UI: simple header, mood selector, and recommendations
  if (isDemo) {
    return (
      <div>
        <header>
          <div className="container">
            <h1>Moodify</h1>
            <div className="user-info">
              Demo User (Demo Mode) | <button onClick={onLogout} style={{ background: 'none', border: 'none', color: '#fff', cursor: 'pointer', textDecoration: 'underline', padding: 0 }}>Logout</button>
            </div>
          </div>
        </header>

        <div className="container">
          <p style={{ marginBottom: '20px', fontSize: '14px', color: '#ccc' }}>
            You are exploring Moodify in demo mode. Pick a mood to see example recommendations.
          </p>

          <MoodSelector 
            moods={null}
            selectedMood={selectedMood}
            onSelectMood={setSelectedMood}
          />

          {selectedMood && (
            <Recommendations mood={selectedMood} userId={user.userId} />
          )}
        </div>
      </div>
    );
  }

  if (!stats || stats.total_tracks === 0) {
    return (
      <div className="container">
        <header>
          <div className="container">
            <h1>Moodify</h1>
            <div className="user-info">
              {profile?.display_name} | <button onClick={onLogout} style={{ background: 'none', border: 'none', color: '#fff', cursor: 'pointer', textDecoration: 'underline' }}>Logout</button>
            </div>
          </div>
        </header>

        <div className="empty-state">
          <h2>Welcome to Moodify!</h2>
          <p>Looks like you haven't synced your music yet.</p>
          <p>Click the button below to import your liked songs from Spotify.</p>
          <button 
            className="btn" 
            onClick={handleSync} 
            disabled={syncing}
            style={{ marginTop: '20px' }}
          >
            {syncing ? 'Syncing...' : 'Sync My Music'}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div>
      <header>
        <div className="container">
          <h1>Moodify</h1>
          <div className="user-info">
            {profile?.display_name} | {stats.total_tracks} tracks | <button onClick={onLogout} style={{ background: 'none', border: 'none', color: '#fff', cursor: 'pointer', textDecoration: 'underline', padding: 0 }}>Logout</button>
          </div>
        </div>
      </header>

      <div className="container">
        <nav>
          <button 
            className={view === 'playlists' ? 'active' : ''} 
            onClick={() => setView('playlists')}
          >
            My Playlists
          </button>
          <button 
            className={view === 'recommendations' ? 'active' : ''} 
            onClick={() => setView('recommendations')}
          >
            Recommendations
          </button>
          <button onClick={handleSync} disabled={syncing}>
            {syncing ? 'Syncing...' : 'Re-sync'}
          </button>
          <button 
            onClick={handleExportPlaylist} 
            disabled={exporting || !selectedMood}
            title="Export this mood playlist to Spotify"
          >
            {exporting ? 'Exporting...' : '📤 Export to Spotify'}
          </button>
        </nav>

        {/* Stats */}
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats.study_count}</div>
            <div className="stat-label">Study</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.sleep_count}</div>
            <div className="stat-label">Sleep</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.gym_count}</div>
            <div className="stat-label">Gym</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.chill_count}</div>
            <div className="stat-label">Chill</div>
          </div>
        </div>

        {/* Mood Selector */}
        <MoodSelector 
          moods={moods}
          selectedMood={selectedMood}
          onSelectMood={setSelectedMood}
        />

        {/* Content */}
        {view === 'playlists' && selectedMood && (
          <Playlist mood={selectedMood} userId={user.userId} />
        )}

        {view === 'recommendations' && selectedMood && (
          <Recommendations mood={selectedMood} userId={user.userId} />
        )}
      </div>
    </div>
  );
}

export default Home;
