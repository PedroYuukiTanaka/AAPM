import api from './api';

export async function login(email, password) {
  const response = await api.post('/auth/login', { email, password });
  return response.data;
}

export function logout() {
  localStorage.removeItem('aapm_token');
  localStorage.removeItem('aapm_user');
}

export function saveAuthData(token, user) {
  localStorage.setItem('aapm_token', token);
  localStorage.setItem('aapm_user', JSON.stringify(user));
}

export function getAuthUser() {
  const raw = localStorage.getItem('aapm_user');
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}
