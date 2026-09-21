import { create } from 'zustand';
import type { User, UserRole } from '../types/index';

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  loginTime: number | null;
  setAuth: (user: User, accessToken: string, refreshToken?: string) => void;
  clearAuth: () => void;
  updateUser: (userData: Partial<User>) => void;
  isAuthenticated: () => boolean;
  hasRole: (roles: UserRole[]) => boolean;
  isSessionExpired: () => boolean;
}

const SESSION_TIMEOUT = 30 * 60 * 1000; // 30 minutes in milliseconds

export const useAuthStore = create<AuthState>((set, get) => {
  // Load initial tokens from sessionStorage with error handling
  const sessionUser = sessionStorage.getItem('sigai_user');
  const sessionAccess = sessionStorage.getItem('sigai_access');
  const sessionRefresh = sessionStorage.getItem('sigai_refresh');
  const sessionLoginTime = sessionStorage.getItem('sigai_login_time');

  let parsedUser = null;
  if (sessionUser) {
    try {
      parsedUser = JSON.parse(sessionUser);
    } catch (e) {
      console.error('Failed to parse user from sessionStorage:', e);
      sessionStorage.removeItem('sigai_user');
    }
  }

  let parsedLoginTime = null;
  if (sessionLoginTime) {
    try {
      parsedLoginTime = parseInt(sessionLoginTime, 10);
    } catch (e) {
      console.error('Failed to parse login time from sessionStorage:', e);
      sessionStorage.removeItem('sigai_login_time');
    }
  }

  return {
    user: parsedUser,
    accessToken: sessionAccess || null,
    refreshToken: sessionRefresh || null,
    loginTime: parsedLoginTime,

    setAuth: (user, accessToken, refreshToken) => {
      const loginTime = Date.now();
      sessionStorage.setItem('sigai_user', JSON.stringify(user));
      sessionStorage.setItem('sigai_access', accessToken);
      sessionStorage.setItem('sigai_login_time', loginTime.toString());
      if (refreshToken) {
        sessionStorage.setItem('sigai_refresh', refreshToken);
      }
      set({ 
        user, 
        accessToken, 
        refreshToken: refreshToken || get().refreshToken,
        loginTime
      });
    },

    clearAuth: () => {
      const userId = get().user?.id;
      sessionStorage.removeItem('sigai_user');
      sessionStorage.removeItem('sigai_access');
      sessionStorage.removeItem('sigai_refresh');
      sessionStorage.removeItem('sigai_login_time');
      set({ user: null, accessToken: null, refreshToken: null, loginTime: null });
      
      // Log session expiry if user was logged in
      if (userId) {
        // Import dynamically to avoid circular dependency
        import('@/lib/securityLogger').then(({ securityLogger }) => {
          securityLogger.logSessionExpiry(userId);
        });
      }
    },

    updateUser: (userData) => {
      const currentUser = get().user;
      if (currentUser) {
        const updatedUser = { ...currentUser, ...userData };
        sessionStorage.setItem('sigai_user', JSON.stringify(updatedUser));
        set({ user: updatedUser });
      }
    },

    isAuthenticated: () => {
      const token = get().accessToken;
      if (!token || typeof token !== 'string') return false;
      return !get().isSessionExpired();
    },

    hasRole: (roles: UserRole[]) => {
      const user = get().user;
      if (!user) return false;
      return roles.includes(user.role);
    },

    isSessionExpired: () => {
      const loginTime = get().loginTime;
      if (!loginTime) return true;
      if (typeof loginTime !== 'number' || isNaN(loginTime)) return true;
      return Date.now() - loginTime > SESSION_TIMEOUT;
    },
  };
});
