import api from './api';

export async function login(email, password) {
  const response = await api.post('/auth/login', { email, password });
  return response.data;
}

function clearAuthData() {
  localStorage.removeItem('aapm_token');
  localStorage.removeItem('aapm_user');
}

function isTokenExpired(token) {
  try {
    const payload = token.split('.')[1];
    if (!payload) return true;

    const normalizedPayload = payload.replace(/-/g, '+').replace(/_/g, '/');
    const paddedPayload = normalizedPayload.padEnd(normalizedPayload.length + ((4 - normalizedPayload.length % 4) % 4), '=');
    const decoded = JSON.parse(window.atob(paddedPayload));

    return decoded.exp ? decoded.exp * 1000 <= Date.now() : true;
  } catch {
    return true;
  }
}

export function logout() {
  clearAuthData();
}

export function saveAuthData(token, user) {
  localStorage.setItem('aapm_token', token);
  localStorage.setItem('aapm_user', JSON.stringify(user));
}

export function getAuthUser() {
  const token = localStorage.getItem('aapm_token');
  if (!token || isTokenExpired(token)) {
    if (token) {
      sessionStorage.setItem('aapm_session_expired', '1');
    }
    clearAuthData();
    return null;
  }

  const raw = localStorage.getItem('aapm_user');
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}
