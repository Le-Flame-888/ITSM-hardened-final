import axios from 'axios';

// Public recovery calls must work even when a saved JWT is invalid or expired.
export const passwordResetApi = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1/',
  timeout: 15000,
});
