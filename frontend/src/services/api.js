import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout for production
});

// Add response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Character API
export const characterApi = {
  // Get all characters with optional filters
  getCharacters: async (filters = {}, page = 1, size = 20) => {
    const params = new URLSearchParams();
    if (filters.search) params.append('search', filters.search);
    if (filters.source) params.append('source', filters.source);
    params.append('page', page.toString());
    params.append('size', size.toString());

    const response = await api.get(`/characters/?${params}`);
    return response.data;
  },

  // Get character by ID
  getCharacter: async (id) => {
    const response = await api.get(`/characters/${id}`);
    return response.data;
  },

  // Update character
  updateCharacter: async (id, updates) => {
    const response = await api.put(`/characters/${id}`, updates);
    return response.data;
  },

  // Get character sources
  getSources: async () => {
    const response = await api.get('/characters/sources');
    return response.data;
  },
};

// Player API
export const playerApi = {
  // Get all players with optional filters
  getPlayers: async (filters = {}, page = 1, size = 20) => {
    const params = new URLSearchParams();
    if (filters.search) params.append('search', filters.search);
    if (filters.position) params.append('position', filters.position);
    params.append('page', page.toString());
    params.append('size', size.toString());

    const response = await api.get(`/players/?${params}`);
    return response.data;
  },

  // Get player by ID
  getPlayer: async (id) => {
    const response = await api.get(`/players/${id}`);
    return response.data;
  },

  // Update player
  updatePlayer: async (id, updates) => {
    const response = await api.put(`/players/${id}`, updates);
    return response.data;
  },

  // Get player positions
  getPositions: async () => {
    const response = await api.get('/players/positions');
    return response.data;
  },
};

// Stats API
export const statsApi = {
  // Get summary statistics
  getSummary: async () => {
    const response = await api.get('/stats/summary');
    return response.data;
  },
};

export default api;
