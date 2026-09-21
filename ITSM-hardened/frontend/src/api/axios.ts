import axios from 'axios';
import { useAuthStore } from '@/stores/authStore';

// Determine base API URL
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1/';

// Sanitize URL to prevent SSRF attacks
const sanitizeUrl = (url: string): string => {
  // Prevent protocol-relative URLs
  if (url.startsWith('//')) {
    throw new Error('Protocol-relative URLs are not allowed');
  }
  // Prevent javascript: protocol
  if (url.toLowerCase().startsWith('javascript:')) {
    throw new Error('JavaScript URLs are not allowed');
  }
  return url;
};

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
    'X-Requested-With': 'XMLHttpRequest',
  },
  withCredentials: false, // Disable credentials for security (use tokens instead)
});

// Request Interceptor: Attach bearer token and validate requests
api.interceptors.request.use(
  (config) => {
    // Validate URL
    if (config.url) {
      try {
        config.url = sanitizeUrl(config.url);
      } catch (error) {
        return Promise.reject(new Error('Invalid URL'));
      }
    }

    const token = useAuthStore.getState().accessToken;
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Add timestamp to prevent replay attacks
    config.headers['X-Request-Timestamp'] = Date.now().toString();
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response Interceptor: Handle JWT auto-refresh and 403 errors
let isRefreshing = false;
let failedQueue: Array<{
  resolve: (value: any) => void;
  reject: (reason: any) => void;
}> = [];

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

api.interceptors.response.use(
  (response) => {
    // Validate response data structure
    if (response.data && typeof response.data !== 'object') {
      console.warn('Unexpected response data format');
    }
    return response;
  },
  async (error) => {
    const originalRequest = error.config as any & { _retry?: boolean };

    // Handle 403 Forbidden (OWASP A01)
    if (error.response?.status === 403) {
      console.warn("Accès interdit - 403");
      return Promise.reject(error);
    }

    // Handle 401 Unauthorized (Token Expiry)
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (originalRequest.url === 'auth/token/refresh/' || originalRequest.url === 'auth/login/') {
        useAuthStore.getState().clearAuth();
        return Promise.reject(error);
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            if (originalRequest.headers) {
              originalRequest.headers.Authorization = `Bearer ${token}`;
            }
            return api(originalRequest);
          })
          .catch((err) => {
            return Promise.reject(err);
          });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refresh = useAuthStore.getState().refreshToken;
      if (!refresh) {
        useAuthStore.getState().clearAuth();
        return Promise.reject(error);
      }

      try {
        const refreshResponse = await axios.post(`${API_BASE_URL}auth/token/refresh/`, {
          refresh,
        });

        const newAccessToken = refreshResponse.data.access;
        const newRefreshToken = refreshResponse.data.refresh;

        const user = useAuthStore.getState().user;
        if (user) {
          useAuthStore.getState().setAuth(user, newAccessToken, newRefreshToken);
        }

        processQueue(null, newAccessToken);
        
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
        }
        return api(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError, null);
        useAuthStore.getState().clearAuth();
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default api;
