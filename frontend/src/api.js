import axios from 'axios';

// Use environment variable or fallback to localhost
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

export const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Auth
export const getAuthUrl = async () => {
  const response = await api.get('/auth/login');
  return response.data;
};

export const refreshToken = async (userId) => {
  const response = await api.post('/auth/refresh', null, { params: { user_id: userId } });
  return response.data;
};

// Tracks
export const syncTracks = async (userId) => {
  const response = await api.post('/tracks/sync', null, { params: { user_id: userId } });
  return response.data;
};

export const getTracks = async (userId, mood = null, skip = 0, limit = 50) => {
  const params = { user_id: userId, skip, limit };
  if (mood) params.mood = mood;
  const response = await api.get('/tracks', { params });
  return response.data;
};

// Playlists
export const getAllPlaylists = async (userId) => {
  const response = await api.get('/playlists', { params: { user_id: userId } });
  return response.data;
};

export const getMoodPlaylist = async (mood, userId, skip = 0, limit = 50, cleanOnly = false) => {
  const response = await api.get(`/playlists/${mood}`, { 
    params: { user_id: userId, skip, limit, clean_only: cleanOnly } 
  });
  return response.data;
};

export const getMoodStats = async (mood, userId) => {
  const response = await api.get(`/playlists/${mood}/stats`, { 
    params: { user_id: userId } 
  });
  return response.data;
};

// Recommendations
export const getRecommendations = async (mood, userId, limit = 15, splitRecommendations = true) => {
  const response = await api.get(`/recommendations/${mood}`, { 
    params: { user_id: userId, limit, split_recommendations: splitRecommendations } 
  });
  return response.data;
};

export const getRecommendationInfo = async (userId) => {
  const response = await api.get('/recommendations', { 
    params: { user_id: userId } 
  });
  return response.data;
};

// User
export const getUserProfile = async (userId) => {
  const response = await api.get('/user/profile', { 
    params: { user_id: userId } 
  });
  return response.data;
};

export const getUserStats = async (userId) => {
  const response = await api.get('/user/stats', { 
    params: { user_id: userId } 
  });
  return response.data;
};

// Playback
export const getDevices = async (userId) => {
  const response = await api.get('/playback/devices', { 
    params: { user_id: userId } 
  });
  return response.data;
};

export const playTrack = async (userId, trackUri, deviceId = null) => {
  const params = { user_id: userId, track_uri: trackUri };
  if (deviceId) params.device_id = deviceId;
  const response = await api.post('/playback/play', null, { params });
  return response.data;
};

export const playMoodPlaylist = async (userId, mood, deviceId = null, limit = 50, cleanOnly = false) => {
  const params = { user_id: userId, mood, limit, clean_only: cleanOnly };
  if (deviceId) params.device_id = deviceId;
  const response = await api.post('/playback/play-mood-playlist', null, { params });
  return response.data;
};

export const pausePlayback = async (userId) => {
  const response = await api.post('/playback/pause', null, { 
    params: { user_id: userId } 
  });
  return response.data;
};

export const getCurrentPlayback = async (userId) => {
  const response = await api.get('/playback/current', { 
    params: { user_id: userId } 
  });
  return response.data;
};

export const exportPlaylist = async (userId, mood, playlistName = null, isPublic = true) => {
  const params = { user_id: userId, mood, public: isPublic };
  if (playlistName) params.playlist_name = playlistName;
  const response = await api.post('/playback/export-playlist', null, { params });
  return response.data;
};

// Queue Management
export const addToQueue = async (userId, trackUri, deviceId = null) => {
  const params = { user_id: userId, track_uri: trackUri };
  if (deviceId) params.device_id = deviceId;
  const response = await api.post('/playback/add-to-queue', null, { params });
  return response.data;
};

export const getQueue = async (userId) => {
  const response = await api.get('/playback/queue', { 
    params: { user_id: userId } 
  });
  return response.data;
};
