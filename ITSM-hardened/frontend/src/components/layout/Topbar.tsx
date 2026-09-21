import React, { useState } from 'react';
import { useLocation, Link } from 'react-router-dom';
import { useAuthStore } from '@/stores/authStore';
import { useUIStore } from '@/stores/uiStore';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ChevronDown,
  User as UserIcon,
  LogOut,
  Settings,
  Network,
  UserPlus,
  Menu,
  Sun,
  Moon
} from 'lucide-react';
import { NotificationCenter } from '@/components/common/NotificationCenter';

export const Topbar: React.FC = () => {
  const { user, clearAuth } = useAuthStore();
  const { setMobileMenuOpen, darkMode, toggleDarkMode } = useUIStore();
  const location = useLocation();
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);

  // Get page title based on current path
  const getPageTitle = () => {
    const path = location.pathname;
    if (path === '/dashboard') return 'Tableau de bord';
    if (path === '/actifs') return 'Actifs';
    if (path === '/actifs/new') return 'Nouvel Actif';
    if (path === '/attributions') return 'Attributions';
    if (path === '/licences') return 'Licences';
    if (path === '/users') return 'Utilisateurs';
    if (path === '/audit-logs') return 'Journal d\'Audit';
    if (path === '/settings') return 'Paramètres';
    if (path === '/stock-situation') return 'Situation Stock';
    if (path === '/equipement-age') return 'Âge des Équipements';
    if (path === '/imprimantes') return 'Gestion des Imprimantes';
    if (path === '/garanties-pv') return 'Garanties & Procès-Verbaux';
    if (path === '/reformes') return 'Réforme des Équipements';
    if (path === '/archives') return 'Archives';
    return 'Tableau de bord';
  };

  return (
    <header className="h-16 sticky top-0 z-40 w-full bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 flex items-center justify-between px-4 lg:px-6">
      {/* Left: Mobile Menu Button + Page Title */}
      <div className="flex items-center gap-3">
        <motion.button
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setMobileMenuOpen(true)}
          className="lg:hidden p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-600 dark:text-gray-400"
        >
          <Menu size={20} />
        </motion.button>
        <h1 className="text-lg lg:text-xl font-bold text-gray-900 dark:text-white">{getPageTitle()}</h1>
      </div>

      {/* Right: Icons + Avatar + Customize */}
      <div className="flex items-center gap-2 lg:gap-3">
        {/* Dark Mode Toggle */}
        <motion.button
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => toggleDarkMode()}
          className="h-9 w-9 rounded-lg border border-gray-200 dark:border-gray-700 flex items-center justify-center hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
        >
          {darkMode ? <Sun size={16} className="text-gray-500 dark:text-gray-400" /> : <Moon size={16} className="text-gray-500 dark:text-gray-400" />}
        </motion.button>

        {/* Network Icon */}
        <button className="h-9 w-9 rounded-lg border border-gray-200 dark:border-gray-700 flex items-center justify-center hover:bg-gray-50 dark:hover:bg-gray-800 hover:border-orange-300 transition-all duration-200 hidden sm:flex">
          <Network size={16} className="text-gray-500 dark:text-gray-400 hover:text-orange-600" />
        </button>

        {/* Notification Center */}
        <NotificationCenter 
          isOpen={notificationsOpen} 
          onClose={() => setNotificationsOpen(false)} 
          onToggle={() => setNotificationsOpen(!notificationsOpen)} 
        />

        {/* Avatar Stack - Team Members */}
        <div className="hidden md:flex items-center -space-x-2 mr-1">
          <div className="h-8 w-8 rounded-full bg-indigo-500 text-white font-bold flex items-center justify-center text-xs border-2 border-white dark:border-gray-900">JD</div>
          <div className="h-8 w-8 rounded-full bg-amber-500 text-white font-bold flex items-center justify-center text-xs border-2 border-white dark:border-gray-900">AM</div>
          <div className="h-8 w-8 rounded-full bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-gray-300 font-bold flex items-center justify-center text-xs border-2 border-white dark:border-gray-900 text-[10px]">+3</div>
        </div>

        {/* User Profile Button */}
        <button className="h-9 w-9 rounded-lg border border-gray-200 dark:border-gray-700 flex items-center justify-center hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors">
          <UserPlus size={16} className="text-gray-500 dark:text-gray-400" />
        </button>

        {/* Customize Widget Button */}
        <button className="hidden md:flex items-center gap-2 px-4 py-2 rounded-lg border border-gray-200 dark:border-gray-700 text-sm font-medium text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors">
          <Settings size={14} />
          <span>Personnaliser Widget</span>
        </button>

        {/* User Profile Dropdown */}
        <div className="relative">
          <button
            onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
            className="flex items-center gap-2 p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
          >
            <div className="h-8 w-8 rounded-full bg-gray-900 dark:bg-orange-500 text-white font-bold flex items-center justify-center text-xs shrink-0">
              {user?.prenom?.[0]}{user?.nom?.[0]}
            </div>
            <ChevronDown size={14} className="text-gray-500 hidden sm:block" />
          </button>

          {/* Profile Dropdown */}
          <AnimatePresence>
            {profileDropdownOpen && (
              <motion.div
                initial={{ opacity: 0, y: -10, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -10, scale: 0.95 }}
                transition={{ duration: 0.2, ease: "easeInOut" }}
                className="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl shadow-lg py-1.5 z-50"
              >
                <div className="px-4 py-2 border-b border-gray-200 dark:border-gray-700">
                  <p className="text-sm font-semibold text-gray-900 dark:text-white truncate">{user?.prenom} {user?.nom}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 truncate">{user?.email}</p>
                </div>
                <motion.div
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.15, delay: 0.05 }}
                >
                  <Link
                    to="/settings"
                    onClick={() => setProfileDropdownOpen(false)}
                    className="flex items-center space-x-2 px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                  >
                    <UserIcon size={14} />
                    <span>Mon profil</span>
                  </Link>
                </motion.div>
                <motion.div
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.15, delay: 0.1 }}
                >
                  <button
                    onClick={() => {
                      setProfileDropdownOpen(false);
                      clearAuth();
                    }}
                    className="w-full flex items-center space-x-2 px-4 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors text-left"
                  >
                    <LogOut size={14} />
                    <span>Se déconnecter</span>
                  </button>
                </motion.div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </header>
  );
};
