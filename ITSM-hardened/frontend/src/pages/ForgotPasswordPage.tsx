import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { passwordResetApi as api } from '@/api/passwordReset';
import { toast } from 'sonner';

const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);

  const validateEmail = (email: string): boolean => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Sanitize input
    const sanitizedEmail = email.trim().toLowerCase();

    // Validate email
    if (!validateEmail(sanitizedEmail)) {
      toast.error('Format d\'email invalide');
      return;
    }

    setIsLoading(true);
    
    try {
      await api.post('auth/password-reset/', { email: sanitizedEmail });
      setIsSubmitted(true);
      toast.success('Si un compte existe avec cet email, vous recevrez un lien de réinitialisation.');
    } catch (error: unknown) {
      const status = (error as { response?: { status?: number } }).response?.status;
      toast.error(status === 429 ? 'Trop de demandes. Réessayez plus tard.' : 'Service indisponible. Réessayez plus tard.');
    } finally {
      setIsLoading(false);
    }
  };

  if (isSubmitted) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100 dark:bg-gray-950 p-4">
        <div className="w-full max-w-md mockup-card dark:bg-gray-900 dark:border-gray-800 overflow-hidden shadow-xl">
          <div className="bg-gray-900 dark:bg-black p-8 text-center border-b border-gray-800">
            <div className="inline-flex items-center justify-center h-16 w-16 rounded-xl bg-white text-orange-600 font-bold text-3xl mb-4">
              S
            </div>
            <h1 className="text-white text-2xl font-bold tracking-tight">SIGAI</h1>
          </div>
          
          <div className="p-8 text-center space-y-6">
            <div className="inline-flex items-center justify-center h-16 w-16 rounded-full bg-green-100 text-green-600 mb-4">
              <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            
            <h2 className="text-xl font-bold text-gray-900 dark:text-white">Demande reçue</h2>
            
            <p className="text-gray-600 dark:text-gray-400">
              Si un compte existe avec cet email, vous recevrez un lien de réinitialisation de mot de passe.
              Vérifiez votre boîte de réception et les spams.
            </p>
            
            <Link 
              to="/login" 
              className="inline-block bg-orange-500 hover:bg-orange-600 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200"
            >
              Retour à la connexion
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100 dark:bg-gray-950 p-4">
      <div className="w-full max-w-md mockup-card dark:bg-gray-900 dark:border-gray-800 overflow-hidden shadow-xl">
        <div className="bg-gray-900 dark:bg-black p-8 text-center border-b border-gray-800">
          <div className="inline-flex items-center justify-center h-16 w-16 rounded-xl bg-white dark:bg-gray-900 text-orange-600 dark:text-orange-500 font-bold text-3xl mb-4 shadow-inner">
            S
          </div>
          <h1 className="text-white text-2xl font-bold tracking-tight">SIGAI</h1>
          <p className="text-gray-400 text-sm mt-1 opacity-90">Réinitialiser le mot de passe</p>
        </div>
        
        <form onSubmit={handleSubmit} className="p-8 space-y-6 bg-white dark:bg-gray-900">
          <div className="space-y-2">
            <label htmlFor="email" className="text-sm font-medium text-gray-700">Email professionnel</label>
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
          
          <button 
            type="submit" 
            disabled={isLoading || !email}
            className="w-full bg-orange-500 hover:bg-orange-600 text-white font-semibold py-3 rounded-lg transition-all duration-200 shadow-md hover:shadow-lg flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? (
              <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              "Envoyer le lien de réinitialisation"
            )}
          </button>
          
          <div className="text-center space-y-2">
            <Link to="/login" className="text-sm text-orange-600 hover:underline">
              ← Retour à la connexion
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ForgotPasswordPage;
