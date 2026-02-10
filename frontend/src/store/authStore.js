/**
 * Authentication Store (Zustand)
 * 
 * Why Zustand over Redux:
 * - Simpler API, less boilerplate
 * - No Provider needed
 * - Better TypeScript support
 * - Smaller bundle size
 * - Built-in devtools support
 */

import { create } from 'zustand';
import { authAPI, userAPI } from '../services/api';

export const useAuthStore = create((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  
  // Initialize auth state from localStorage
  initialize: async () => {
    const token = localStorage.getItem('access_token');
    if (token) {
      try {
        const response = await userAPI.getMe();
        set({ user: response.data, isAuthenticated: true, isLoading: false });
      } catch (error) {
        localStorage.removeItem('access_token');
        set({ isLoading: false });
      }
    } else {
      set({ isLoading: false });
    }
  },
  
  // Login action
  login: async (email, password) => {
    const response = await authAPI.login({ email, password });
    const { access_token, refresh_token } = response.data;
    
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
    
    const userResponse = await userAPI.getMe();
    set({ user: userResponse.data, isAuthenticated: true });
  },
  
  // Register action
  register: async (userData) => {
    await authAPI.register(userData);
  },
  
  // Logout action
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    set({ user: null, isAuthenticated: false });
  },
}));
