/**
 * API Service
 * Centralized API calls using Axios
 * 
 * Why Axios:
 * - Automatic JSON transformation
 * - Request/response interceptors
 * - Better error handling than fetch
 * - Request cancellation support
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - Handle auth errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      // Token expired, clear auth and redirect to login
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data) => api.post('/api/v1/auth/register', data),
  login: (data) => api.post('/api/v1/auth/login', data),
};

export const userAPI = {
  getMe: () => api.get('/api/v1/users/me'),
  updateMe: (data) => api.put('/api/v1/users/me', data),
};

export const taskAPI = {
  getAll: () => api.get('/api/v1/tasks/'),
  getOne: (id) => api.get(`/api/v1/tasks/${id}`),
  create: (data) => api.post('/api/v1/tasks/', data),
  update: (id, data) => api.put(`/api/v1/tasks/${id}`, data),
  delete: (id) => api.delete(`/api/v1/tasks/${id}`),
};

export const projectAPI = {
  getAll: () => api.get('/api/v1/projects/'),
  getOne: (id) => api.get(`/api/v1/projects/${id}`),
  create: (data) => api.post('/api/v1/projects/', data),
};

export default api;
