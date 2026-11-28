import React, { createContext, useContext, useState, useEffect } from 'react';
import { User } from '../types';
import api, { clearSession, refreshSession, storeSession } from '../services/api';

interface AuthContextType {
  user: User | null;
  token: string | null;
  /** True while the session is being restored on page load. */
  loading: boolean;
  /** True once restoration finished and the user is NOT logged in. */
  restored: boolean;
  login: (username: string, password?: string) => Promise<void>;
  guestLogin: (emailOrUsername: string, password: string) => Promise<void>;
  setSession: (token: string, user: User) => void;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [restored, setRestored] = useState<boolean>(false);

  useEffect(() => {
    let cancelled = false;
    const onExpired = () => { setToken(null); setUser(null); };
    const onSession = (event: Event) => {
      const { token, user } = (event as CustomEvent<{ token: string; user: User }>).detail;
      setToken(token);
      setUser(user);
    };
    window.addEventListener('hms:session-expired', onExpired);
    window.addEventListener('hms:session', onSession);
    refreshSession().then(session => {
      if (!cancelled) storeSession(session.token, session.user);
    }).catch(() => {
      if (!cancelled) clearSession();
    }).finally(() => {
      if (!cancelled) { setLoading(false); setRestored(true); }
    });
    return () => {
      cancelled = true;
      window.removeEventListener('hms:session-expired', onExpired);
      window.removeEventListener('hms:session', onSession);
    };
  }, []);

  const setSession = storeSession;

  const login = async (username: string, password?: string) => {
    try {
      const response = await api.post('/auth/login', { username, password });
      const { token: jwtToken, user: loggedUser } = response.data;
      setSession(jwtToken, loggedUser);
    } catch (err: any) {
      const msg = err.response?.data?.error || (err.code === 'ERR_NETWORK' || !err.response
        ? 'Cannot connect to backend server (port 5000). Please make sure to run "npm run dev" from the project ROOT folder.'
        : 'Login failed. Please check credentials.');
      throw new Error(msg);
    }
  };

  const guestLogin = async (emailOrUsername: string, password: string) => {
    try {
      const response = await api.post('/auth/guest-login', { emailOrUsername, password });
      const { token: jwtToken, user: loggedUser } = response.data;
      setSession(jwtToken, loggedUser);
    } catch (err: any) {
      const msg = err.response?.data?.error || 'Guest login failed. Please check credentials.';
      throw new Error(msg);
    }
  };

  const logout = async () => {
    await api.post('/auth/logout');
    clearSession();
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, restored, login, guestLogin, setSession, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
