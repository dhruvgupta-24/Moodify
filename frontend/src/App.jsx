import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useState, useEffect } from 'react';
import Login from './components/Login';
import Home from './components/Home';
import Callback from './components/Callback';

function App() {
  const [user, setUser] = useState(null);

  useEffect(() => {
    // Check for saved user
    const savedUser = localStorage.getItem('moodify_user');
    const savedToken = localStorage.getItem('moodify_token');
    
    if (savedUser && savedToken) {
      setUser({ userId: savedUser, accessToken: savedToken });
    }
  }, []);

  const handleLogin = (userId, accessToken) => {
    localStorage.setItem('moodify_user', userId);
    localStorage.setItem('moodify_token', accessToken);
    setUser({ userId, accessToken });
  };

  const handleLogout = () => {
    localStorage.removeItem('moodify_user');
    localStorage.removeItem('moodify_token');
    setUser(null);
  };

  return (
    <Router>
      <Routes>
        <Route 
          path="/" 
          element={user ? <Home user={user} onLogout={handleLogout} /> : <Login />} 
        />
        <Route 
          path="/callback" 
          element={<Callback onLogin={handleLogin} />} 
        />
      </Routes>
    </Router>
  );
}

export default App;
