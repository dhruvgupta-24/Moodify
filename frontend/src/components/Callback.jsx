import { useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';

function Callback({ onLogin }) {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  useEffect(() => {
    const accessToken = searchParams.get('access_token');
    const userId = searchParams.get('user_id');
    const code = searchParams.get('code');

    if (accessToken && userId) {
      onLogin(userId, accessToken);
      navigate('/');
    } else if (code === 'demo_code') {
      // Demo mode: no real Spotify auth, use mock user
      onLogin('demo_user', 'demo_access_token');
      navigate('/');
    } else {
      // Error or no params
      navigate('/');
    }
  }, [searchParams, onLogin, navigate]);

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="spinner"></div>
        <p style={{ marginTop: '20px' }}>Logging you in...</p>
      </div>
    </div>
  );
}

export default Callback;
