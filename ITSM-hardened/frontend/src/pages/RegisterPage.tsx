import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import api from '@/api/axios';
import { toast } from 'sonner';

const RegisterPage: React.FC = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: '',
    nom: '',
    prenom: '',
    password: '',
    confirmPassword: '',
  });
  const [isLoading, setIsLoading] = useState(false);
  const [passwordError, setPasswordError] = useState('');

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

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Sanitize input
    const sanitizedEmail = formData.email.trim().toLowerCase();
    const sanitizedNom = formData.nom.trim();
    const sanitizedPrenom = formData.prenom.trim();
    const sanitizedPassword = formData.password.trim();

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

    // Validate password confirmation
    if (sanitizedPassword !== formData.confirmPassword) {
      toast.error('Les mots de passe ne correspondent pas');
      return;
    }

    // Validate name fields
    if (!sanitizedNom || !sanitizedPrenom) {
      toast.error('Le nom et le prénom sont requis');
      return;
    }

    setIsLoading(true);
    
    try {
      await api.post('users/register/', {
        email: sanitizedEmail,
        nom: sanitizedNom,
        prenom: sanitizedPrenom,
        password: sanitizedPassword,
        role: 'agent',
      });

      toast.success('Compte créé avec succès. Vous pouvez maintenant vous connecter.');
      navigate('/login');
    } catch (error: any) {
      const message = error.response?.data?.detail || "Erreur lors de la création du compte.";
      toast.error(message);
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
          <p className="text-gray-400 text-sm mt-1 opacity-90">Créer un compte</p>
        </div>
        
        <form onSubmit={handleRegister} className="p-8 space-y-6 bg-white dark:bg-gray-900">
          <div className="space-y-2">
            <label htmlFor="email" className="text-sm font-medium text-gray-700">Email professionnel</label>
            <input 
              id="email"
              type="email" 
              autoComplete="email"
              className="form-input" 
              placeholder="votre.nom@ministere.ma"
              value={formData.email}
              onChange={(e) => setFormData({...formData, email: e.target.value})}
              required 
            />
          </div>
          
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <label htmlFor="nom" className="text-sm font-medium text-gray-700">Nom</label>
              <input 
                id="nom"
                type="text" 
                autoComplete="family-name"
                className="form-input" 
                placeholder="Nom"
                value={formData.nom}
                onChange={(e) => setFormData({...formData, nom: e.target.value})}
                required 
              />
            </div>
            <div className="space-y-2">
              <label htmlFor="prenom" className="text-sm font-medium text-gray-700">Prénom</label>
              <input 
                id="prenom"
                type="text" 
                autoComplete="given-name"
                className="form-input" 
                placeholder="Prénom"
                value={formData.prenom}
                onChange={(e) => setFormData({...formData, prenom: e.target.value})}
                required 
              />
            </div>
          </div>
          
          <div className="space-y-2">
            <label htmlFor="password" className="text-sm font-medium text-gray-700">Mot de passe</label>
            <input 
              id="password"
              type="password" 
              autoComplete="new-password"
              className="form-input" 
              placeholder="••••••••••••"
              value={formData.password}
              onChange={(e) => {
                setFormData({...formData, password: e.target.value});
                validatePassword(e.target.value);
              }}
              required 
            />
            {passwordError && (
              <p className="text-xs text-red-600 mt-1">{passwordError}</p>
            )}
          </div>

          <div className="space-y-2">
            <label htmlFor="confirmPassword" className="text-sm font-medium text-gray-700">Confirmer le mot de passe</label>
            <input 
              id="confirmPassword"
              type="password" 
              autoComplete="new-password"
              className="form-input" 
              placeholder="••••••••••••"
              value={formData.confirmPassword}
              onChange={(e) => setFormData({...formData, confirmPassword: e.target.value})}
              required 
            />
          </div>
          
          <button 
            type="submit" 
            disabled={isLoading || !formData.email || !formData.nom || !formData.prenom || !formData.password || !formData.confirmPassword}
            className="w-full bg-orange-500 hover:bg-orange-600 text-white font-semibold py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? (
              <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              "Créer un compte"
            )}
          </button>
          
          <div className="text-center">
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Vous avez déjà un compte ?{' '}
              <Link to="/login" className="text-orange-600 dark:text-orange-500 hover:underline font-medium">
                Se connecter
              </Link>
            </p>
          </div>
        </form>
      </div>
    </div>
  );
};

export default RegisterPage;
