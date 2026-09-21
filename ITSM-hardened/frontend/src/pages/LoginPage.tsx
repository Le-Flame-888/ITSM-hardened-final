import React, { useState } from 'react';
import { useAuthStore } from '@/stores/authStore';
import { Navigate, Link } from 'react-router-dom';
import api from '@/api/axios';
import { toast } from 'sonner';
import { securityLogger } from '@/lib/securityLogger';

const LoginPage: React.FC = () => {
  const { setAuth, isAuthenticated } = useAuthStore();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [mfaToken, setMfaToken] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [passwordError, setPasswordError] = useState('');
  const [requiresMfa, setRequiresMfa] = useState(false);

  if (isAuthenticated()) {
    return <Navigate to="/dashboard" replace />;
  }

  const validatePassword = (pwd: string): boolean => {
    if (pwd.length < 8) {
      setPasswordError('Le mot de passe doit contenir au moins 8 caractères');
      return false;
    }
    if (!/[A-Z]/.test(pwd)) {
      setPasswordError('Le mot de passe doit contenir au moins une majuscule');
      return false;
    }
    if (!/[a-z]/.test(pwd)) {
      setPasswordError('Le mot de passe doit contenir au moins une minuscule');
      return false;
    }
    if (!/[0-9]/.test(pwd)) {
      setPasswordError('Le mot de passe doit contenir au moins un chiffre');
      return false;
    }
    if (!/[!@#$%^&*(),.?":{}|<>]/.test(pwd)) {
      setPasswordError('Le mot de passe doit contenir au moins un caractère spécial');
      return false;
    }
    setPasswordError('');
    return true;
  };

  const validateEmail = (email: string): boolean => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();

    // Sanitize input
    const sanitizedEmail = email.trim().toLowerCase();
    const sanitizedPassword = password.trim();

    // Validate email
    if (!validateEmail(sanitizedEmail)) {
      toast.error('Format d\'email invalide');
      return;
    }

    // Validate password
    if (!validatePassword(sanitizedPassword)) {
      toast.error(passwordError);
      return;
    }

    setIsLoading(true);

    try {
      const payload: any = {
        email: sanitizedEmail,
        password: sanitizedPassword
      };

      // Add MFA token if required
      if (requiresMfa) {
        if (!mfaToken || mfaToken.length !== 6) {
          toast.error('Code MFA requis (6 chiffres)');
          setIsLoading(false);
          return;
        }
        payload.mfa_token = mfaToken;
      }

      const response = await api.post('auth/login/', payload);

      // Check if MFA is required
      if (response.data.requires_mfa) {
        setRequiresMfa(true);
        toast.info('Code MFA requis pour les administrateurs');
        setIsLoading(false);
        return;
      }

      const { user, access, refresh } = response.data;

      setAuth(user, access, refresh);
      securityLogger.logAuthSuccess(user.id, user.email);
      toast.success(`Bienvenue, ${user.prenom}`);

      // Clear sensitive data from memory immediately
      setEmail('');
      setPassword('');
      setMfaToken('');
      setPasswordError('');
      setRequiresMfa(false);

      // Redirect to dashboard or original location
      const state = (window.history.state as any)?.state;
      const from = state?.from?.pathname || '/dashboard';
      window.location.href = from;
    } catch (error: any) {
      // Log authentication failure
      securityLogger.logAuthFailure(sanitizedEmail, 'Invalid credentials or MFA');

      // Generic error message to avoid information leakage
      const message = "Échec de la connexion. Vérifiez vos identifiants.";
      toast.error(message);

      // Clear sensitive data on error
      if (!requiresMfa) {
        setPassword('');
      }
      setMfaToken('');
      setPasswordError('');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100 dark:bg-gray-950 p-4">
      <div className="w-full max-w-md mockup-card dark:bg-gray-900 dark:border-gray-800 overflow-hidden shadow-xl">
        <div className="bg-gray-900 dark:bg-black p-8 text-center border-b border-gray-800">
          <div className="inline-flex items-center justify-center h-16 w-16 rounded-xl bg-white dark:bg-gray-900 text-orange-600 dark:text-orange-500 font-bold text-3xl mb-4 shadow-inner">
            S
          </div>
          <h1 className="text-white text-2xl font-bold tracking-tight">SIGAI</h1>
          <p className="text-gray-400 text-sm mt-1 opacity-90">Système Intégré de Gestion des Actifs</p>
        </div>
        
        <form onSubmit={handleLogin} className="p-8 space-y-6 bg-white dark:bg-gray-900">
          <div className="space-y-2">
            <label htmlFor="email" className="text-sm font-medium text-gray-700 dark:text-gray-300">Email professionnel</label>
            <input 
              id="email"
              type="email" 
              autoComplete="email"
              className="form-input" 
              placeholder="votre.nom@ministere.ma"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required 
            />
          </div>
          
          <div className="space-y-2">
            <div className="flex justify-between">
              <label htmlFor="password" className="text-sm font-medium text-gray-700 dark:text-gray-300">Mot de passe</label>
              <Link to="/forgot-password" className="text-xs text-orange-600 dark:text-orange-500 hover:underline">Oublié ?</Link>
            </div>
            <input
              id="password"
              type="password"
              autoComplete="current-password"
              className="form-input"
              placeholder="••••••••••••"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                validatePassword(e.target.value);
              }}
              required
              disabled={requiresMfa}
            />
            {passwordError && (
              <p className="text-xs text-red-600 dark:text-red-400 mt-1">{passwordError}</p>
            )}
          </div>

          {requiresMfa && (
            <div className="space-y-2">
              <label htmlFor="mfa" className="text-sm font-medium text-gray-700 dark:text-gray-300">Code MFA</label>
              <input
                id="mfa"
                type="text"
                inputMode="numeric"
                pattern="[0-9]*"
                maxLength={6}
                className="form-input text-center tracking-widest"
                placeholder="000000"
                value={mfaToken}
                onChange={(e) => setMfaToken(e.target.value.replace(/\D/g, '').slice(0, 6))}
                required
                autoFocus
              />
              <p className="text-xs text-gray-500 dark:text-gray-400">
                Entrez le code à 6 chiffres depuis votre application d'authentification
              </p>
            </div>
          )}

          <button
            type="submit"
            disabled={isLoading || !email || !password || (requiresMfa && !mfaToken)}
            className="w-full bg-orange-500 hover:bg-orange-600 text-white font-semibold py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? (
              <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              requiresMfa ? "Vérifier" : "Se connecter"
            )}
          </button>
          
          <div className="text-center space-y-2">
            <p className="text-xs text-gray-500 dark:text-gray-400">
              Accès réservé au personnel autorisé de la DSI.
              Toutes les connexions sont tracées (OWASP A09).
            </p>
            <Link to="/register" className="text-sm text-orange-600 dark:text-orange-500 hover:underline font-medium">
              Créer un compte
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
};

export default LoginPage;
