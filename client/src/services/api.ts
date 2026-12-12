/// <reference types="vite/client" />
import axios, { AxiosError } from 'axios';
import type { User } from '../types';

export function apiError(error: unknown): string | undefined {
  if (!axios.isAxiosError<{ error?: string }>(error)) return undefined;
  if (!error.response) return 'Cannot reach the server. Check your connection and try again.';
  return error.response.data?.error ||
    (error.response.status === 403 ? 'You do not have permission to do that.' : undefined);
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  withCredentials: true, // send the httpOnly refresh cookie
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request Interceptor: Attach JWT access token if available
api.interceptors.request.use((config) => {
  const token = accessToken;
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => Promise.reject(error));

const AUTH_ENDPOINTS = ['/auth/login', '/auth/guest-login', '/auth/refresh', '/auth/logout'];

type Session = { token: string; user: User };
let accessToken: string | null = null;
let refreshing: Promise<Session> | null = null;

export function storeSession(token: string, user: User) {
  accessToken = token;
  window.dispatchEvent(new CustomEvent<Session>('hms:session', { detail: { token, user } }));
}

export function clearSession() {
  accessToken = null;
  localStorage.removeItem('hms_token');
  localStorage.removeItem('hms_user');
  window.dispatchEvent(new Event('hms:session-expired'));
}

export function refreshSession() {
  const request = () => api.post<Session>('/auth/refresh').then(({ data }) => data);
  const refresh = async () => navigator.locks ? await navigator.locks.request('hotel-session', request) : await request();
  refreshing ??= refresh().finally(() => { refreshing = null; });
  return refreshing;
}

function redirectAfterLogout() {
  const currentPath = window.location.pathname;
  const isPublicPage = ['/', '/hotels', '/rooms', '/login', '/guest-login', '/register'].includes(currentPath);
  if (!isPublicPage) {
    window.location.href = currentPath === '/guest-dashboard' ? '/guest-login' : '/login';
  }
}

/**
 * When the server rejects the access token:
 * 1. Try one silent refresh using the httpOnly cookie.
 * 2. If that fails, clear the session and redirect to login.
 */
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const config = error.config as (typeof error.config & { _retry?: boolean }) | undefined;
    if (!config) return Promise.reject(error);
    const url = config.url || '';

    // Refresh endpoint failures mean the session is dead — just clean up.
    if (url.includes('/auth/refresh')) {
      return Promise.reject(error);
    }

    const status = error.response?.status;
    if ([401, 403].includes(status ?? 0) && (status !== 403 || (error.response?.data as { error?: string })?.error === 'Your account is banned') && !AUTH_ENDPOINTS.some((e) => url.includes(e))) {
      if (config._retry || status === 403) {
        clearSession();
        redirectAfterLogout();
        return Promise.reject(error);
      }
      config._retry = true;
      try {
        if (!accessToken || config.headers?.Authorization === 'Bearer ' + accessToken) {
          const session = await refreshSession();
          storeSession(session.token, session.user);
        }
        return api(config);
      } catch {
        clearSession();
        redirectAfterLogout();
      }
    }

    return Promise.reject(error);
  }
);

export default api;
