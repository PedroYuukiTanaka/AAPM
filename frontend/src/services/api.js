import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('aapm_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const requestUrl = error.config?.url || '';
    const isLoginRequest = requestUrl.includes('/auth/login');

    if (status === 401 && !isLoginRequest) {
      localStorage.removeItem('aapm_token');
      localStorage.removeItem('aapm_user');
      sessionStorage.setItem('aapm_session_expired', '1');

      if (window.location.pathname !== '/login') {
        const nextPath = `${window.location.pathname}${window.location.search}`;
        window.location.assign(`/login?session=expired&next=${encodeURIComponent(nextPath)}`);
      }
    }

    return Promise.reject(error);
  }
);

export default api;
