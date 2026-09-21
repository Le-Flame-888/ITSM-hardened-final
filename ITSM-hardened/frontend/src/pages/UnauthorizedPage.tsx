import React from 'react';
import { Link } from 'react-router-dom';

const UnauthorizedPage: React.FC = () => {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center text-center px-4">
      <div className="h-20 w-20 rounded-2xl bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400 flex items-center justify-center mb-6">
        <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>
      </div>
      <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">Accès Non Autorisé</h1>
      <p className="text-gray-500 dark:text-gray-400 max-w-md mb-8">
        Désolé, vous n'avez pas les permissions nécessaires pour accéder à cette section. 
        Veuillez contacter l'administrateur DSI si vous pensez qu'il s'agit d'une erreur.
      </p>
      <Link 
        to="/dashboard" 
        className="bg-gray-900 dark:bg-gray-100 text-white dark:text-gray-900 px-6 py-2.5 rounded-lg font-semibold hover:bg-gray-800 dark:hover:bg-white transition-colors shadow-sm"
      >
        Retour au tableau de bord
      </Link>
    </div>
  );
};

export default UnauthorizedPage;
