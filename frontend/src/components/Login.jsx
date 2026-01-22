import { getAuthUrl } from '../api';

function Login() {
  const handleLogin = async () => {
    try {
      const data = await getAuthUrl();
      window.location.href = data.auth_url;
    } catch (error) {
      console.error('Login error:', error);
      alert('Failed to initiate login. Please try again.');
    }
  };

  return (
    <div className="login-container">
      <div className="login-card">
        <div style={{ marginBottom: '20px' }}>
          <img 
            src="/logo.png" 
            alt="Moodify Logo" 
            style={{ width: '100px', height: '100px', borderRadius: '50%' }}
          />
        </div>
        <h1>Moodify</h1>
        <p>Mood & Context-Aware Music Recommendations</p>
        <p style={{ fontSize: '14px', marginBottom: '20px', color: '#FF6B6B', fontWeight: 'bold' }}>
          🎵 DEMO MODE - No Spotify account needed!
        </p>
        <p style={{ fontSize: '14px', marginBottom: '30px' }}>
          Explore mood-based music recommendations with our demo.
        </p>
        <button className="btn" onClick={handleLogin}>
          Try Demo
        </button>
      </div>
    </div>
  );
}

export default Login;
