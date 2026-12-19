import React, { createContext, useContext, useEffect, useState } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('resumeai_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem('resumeai_token'));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('resumeai_token')));

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }
    let mounted = true;
    authAPI
      .me()
      .then((res) => {
        if (mounted) {
          setUser(res.data.user);
          localStorage.setItem('resumeai_user', JSON.stringify(res.data.user));
        }
      })
      .catch(() => {
        if (mounted) {
          localStorage.removeItem('resumeai_token');
          localStorage.removeItem('resumeai_user');
          setToken(null);
          setUser(null);
        }
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [token]);

  const login = async (credentials) => {
    const res = await authAPI.login(credentials);
    const { token: newToken, user: loggedUser } = res.data;
    localStorage.setItem('resumeai_token', newToken);
    localStorage.setItem('resumeai_user', JSON.stringify(loggedUser));
    setToken(newToken);
    setUser(loggedUser);
    return loggedUser;
  };

  const register = async (payload) => {
    const res = await authAPI.register(payload);
    const { token: newToken, user: newUser } = res.data;
    localStorage.setItem('resumeai_token', newToken);
    localStorage.setItem('resumeai_user', JSON.stringify(newUser));
    setToken(newToken);
    setUser(newUser);
    return newUser;
  };

  const logout = async () => {
    try {
      if (token) await authAPI.logout();
    } catch {
      // Ignore stateless logout errors
    } finally {
      localStorage.removeItem('resumeai_token');
      localStorage.removeItem('resumeai_user');
      setToken(null);
      setUser(null);
    }
  };

  const updateUser = (updatedUser) => {
    setUser(updatedUser);
    localStorage.setItem('resumeai_user', JSON.stringify(updatedUser));
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        isAdmin: user?.role === 'admin',
        login,
        register,
        logout,
        updateUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
