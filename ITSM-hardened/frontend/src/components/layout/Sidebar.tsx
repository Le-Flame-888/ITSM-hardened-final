import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuthStore } from '@/stores/authStore';
import { useUIStore } from '@/stores/uiStore';
import { motion, AnimatePresence } from 'framer-motion';
import type { UserRole } from '../../types/index';
import { 
  LayoutDashboard, 
  Laptop, 
  UserCheck, 
  Key, 
  Users, 
  Network, 
  History, 
  Settings, 
  ChevronLeft, 
  ChevronRight,
  LogOut,
  Search,
  HelpCircle,
  X,
  Archive,
  Printer,
  Hourglass,
  FileText,
  ShieldAlert
} from 'lucide-react';
import { cn } from '@/lib/utils';

interface MenuItem {
  name: string;
  path: string;
  icon: React.ComponentType<any>;
  roles?: UserRole[];
  badge?: string;
}

const MAIN_MENU: MenuItem[] = [
  { name: 'Tableau de bord', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Actifs', path: '/actifs', icon: Laptop },
  { name: 'Attributions', path: '/attributions', icon: UserCheck, roles: ['super_admin', 'it_admin', 'service_manager', 'auditor'] },
  { name: 'Licences', path: '/licences', icon: Key },
  { name: 'Utilisateurs', path: '/users', icon: Users, roles: ['super_admin', 'it_admin'] },
];

const ADVANCED_MENU: MenuItem[] = [
  { name: 'Situation Stock', path: '/stock-situation', icon: Archive },
  { name: 'Âge des Équipements', path: '/equipement-age', icon: Hourglass },
  { name: 'Imprimantes', path: '/imprimantes', icon: Printer },
  { name: 'Garanties & PV', path: '/garanties-pv', icon: FileText },
  { name: 'Réformes', path: '/reformes', icon: ShieldAlert },
  { name: 'Archives', path: '/archives', icon: Archive },
];

const TOOLS_MENU: MenuItem[] = [
  { name: 'Directions', path: '/directions', icon: Network, roles: ['super_admin', 'it_admin'] },
  { name: 'Journal d\'Audit', path: '/audit-logs', icon: History, roles: ['super_admin', 'it_admin', 'auditor'] },
  { name: 'Paramètres', path: '/settings', icon: Settings },
];

const FOOTER_MENU: MenuItem[] = [
  { name: 'Aide', path: '/help', icon: HelpCircle },
];



export const Sidebar: React.FC = () => {
  const { user, clearAuth } = useAuthStore();
  const { sidebarCollapsed, toggleSidebar, mobileMenuOpen, setMobileMenuOpen } = useUIStore();
  const [isMobile, setIsMobile] = React.useState(false);

  React.useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth < 1024);
    };
    
    checkMobile();
    window.addEventListener('resize', checkMobile);
    
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  const filteredMainMenu = MAIN_MENU.filter(
    (item) => !item.roles || (user && item.roles.includes(user.role))
  );
  const filteredToolsMenu = TOOLS_MENU.filter(
    (item) => !item.roles || (user && item.roles.includes(user.role))
  );
  const filteredAdvancedMenu = ADVANCED_MENU.filter(
    (item) => !item.roles || (user && item.roles.includes(user.role))
  );

  return (
    <>
      {/* Mobile Overlay */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setMobileMenuOpen(false)}
            className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          />
        )}
      </AnimatePresence>

      <motion.aside 
        initial={false}
        animate={{ 
          width: sidebarCollapsed ? 68 : 240,
          x: mobileMenuOpen ? 0 : (isMobile ? -280 : 0)
        }}
        transition={{ duration: 0.3, ease: "easeInOut" }}
        className={cn(
          "h-screen fixed left-0 top-0 bg-white dark:bg-gray-900 shadow-sm flex flex-col overflow-hidden",
          "z-40 lg:z-30",
          "lg:rounded-2xl lg:m-3 lg:shadow-sm dark:border dark:border-gray-800",
          mobileMenuOpen ? "w-64 z-50" : ""
        )}
      >
      {/* Top Header Logo */}
      <div className="p-4 border-b border-gray-100 dark:border-gray-800">
        <div className="flex items-center justify-between">
          <AnimatePresence mode="wait">
            {!sidebarCollapsed ? (
              <motion.div
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -10 }}
                transition={{ duration: 0.2 }}
                className="flex items-center gap-2.5"
              >
                <div className="h-9 w-9 rounded-lg bg-gray-900 dark:bg-orange-500 flex items-center justify-center">
                  <svg viewBox="0 0 24 24" width="18" height="18" fill="white">
                    <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
                  </svg>
                </div>
                <div className="flex flex-col">
                  <span className="font-bold text-gray-900 dark:text-white text-xs">SIGAI</span>
                  <span className="text-[10px] text-gray-400">Ministère</span>
                </div>
              </motion.div>
            ) : (
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.8 }}
                transition={{ duration: 0.2 }}
                className="h-9 w-9 mx-auto rounded-lg bg-gray-900 dark:bg-orange-500 flex items-center justify-center"
              >
                <svg viewBox="0 0 24 24" width="18" height="18" fill="white">
                  <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
                </svg>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Collapse/Expand Button */}
          <motion.button 
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => {
              if (window.innerWidth < 1024) {
                setMobileMenuOpen(false);
              } else {
                toggleSidebar();
              }
            }}
            className="p-1 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-400 transition-colors lg:block hidden"
          >
            {sidebarCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
          </motion.button>

          {/* Mobile Close Button */}
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setMobileMenuOpen(false)}
            className="p-1 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-400 transition-colors lg:hidden"
          >
            <X size={16} />
          </motion.button>
        </div>

        {/* Search Bar */}
        <AnimatePresence>
          {!sidebarCollapsed && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.2 }}
              className="mt-4 flex items-center gap-2 bg-gray-50 dark:bg-gray-800/50 rounded-lg px-3 py-2 overflow-hidden"
            >
              <Search size={14} className="text-gray-400 shrink-0" />
              <span className="text-xs text-gray-400 flex-1">Rechercher...</span>
              <div className="flex gap-1 font-mono text-[10px] text-gray-400">
                <span className="bg-gray-200 dark:bg-gray-700 rounded px-1.5 py-0.5">⌘</span>
                <span className="bg-gray-200 dark:bg-gray-700 rounded px-1.5 py-0.5">K</span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Navigation Items */}
      <div className="flex-1 px-3 py-4 overflow-y-auto">
        {/* Main Menu */}
        <AnimatePresence>
          {!sidebarCollapsed && (
            <motion.div
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -10 }}
              transition={{ duration: 0.2 }}
              className="text-[10px] font-semibold text-gray-400 uppercase tracking-wider mb-2 px-1"
            >
              Menu Principal
            </motion.div>
          )}
        </AnimatePresence>
        <nav className="space-y-0.5 mb-6">
          {filteredMainMenu.map((item, index) => {
            const Icon = item.icon;
            return (
              <motion.div
                key={item.path}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.15, delay: index * 0.05 }}
              >
                <NavLink
                  to={item.path}
                  className={({ isActive }) => cn(
                    "flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm font-medium transition-all duration-150 group relative",
                    isActive 
                      ? "bg-gray-100 dark:bg-gray-800 text-orange-600 dark:text-orange-500 before:content-[''] before:absolute before:-left-3 before:top-1/2 before:-translate-y-1/2 before:w-[3px] before:h-5 before:bg-orange-500 before:rounded-r-lg" 
                      : "text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white"
                  )}
                >
                  <Icon size={16} strokeWidth={1.8} className="shrink-0" />
                  <AnimatePresence mode="wait">
                    {!sidebarCollapsed && (
                      <motion.span
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        exit={{ opacity: 0, x: -10 }}
                        transition={{ duration: 0.15 }}
                        className="flex-1"
                      >
                        {item.name}
                      </motion.span>
                    )}
                  </AnimatePresence>
                  <AnimatePresence mode="wait">
                    {!sidebarCollapsed && item.badge && (
                      <motion.span
                        initial={{ opacity: 0, scale: 0.8 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.8 }}
                        transition={{ duration: 0.15 }}
                        className="bg-gray-900 dark:bg-orange-500 text-white text-[10px] font-semibold rounded-full px-1.5 py-0.5"
                      >
                        {item.badge}
                      </motion.span>
                    )}
                  </AnimatePresence>
                  
                  {/* Tooltip for collapsed mode */}
                  {sidebarCollapsed && (
                    <div className="absolute left-14 invisible opacity-0 group-hover:visible group-hover:opacity-100 bg-gray-900 text-white text-xs px-2.5 py-1.5 rounded-md shadow-md whitespace-nowrap transition-all z-50">
                      {item.name}
                    </div>
                  )}
                </NavLink>
              </motion.div>
            );
          })}
        </nav>

        {/* Advanced Inventory Menu */}
        {!sidebarCollapsed && (
          <div className="text-[10px] font-semibold text-gray-400 uppercase tracking-wider mb-2 px-1 mt-6">
            Inventaire Avancé
          </div>
        )}
        <nav className="space-y-0.5 mb-6">
          {filteredAdvancedMenu.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) => cn(
                  "flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm font-medium transition-all duration-150 group relative",
                  isActive 
                    ? "bg-gray-100 dark:bg-gray-800 text-orange-600 dark:text-orange-500 before:content-[''] before:absolute before:-left-3 before:top-1/2 before:-translate-y-1/2 before:w-[3px] before:h-5 before:bg-orange-500 before:rounded-r-lg" 
                    : "text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white"
                )}
              >
                <Icon size={16} strokeWidth={1.8} className="shrink-0" />
                {!sidebarCollapsed && <span>{item.name}</span>}
                {sidebarCollapsed && (
                  <div className="absolute left-14 invisible opacity-0 group-hover:visible group-hover:opacity-100 bg-gray-900 text-white text-xs px-2.5 py-1.5 rounded-md shadow-md whitespace-nowrap transition-all z-50">
                    {item.name}
                  </div>
                )}
              </NavLink>
            );
          })}
        </nav>

        {/* Tools Menu */}
        {!sidebarCollapsed && (
          <div className="text-[10px] font-semibold text-gray-400 uppercase tracking-wider mb-2 px-1 mt-6">
            Outils
          </div>
        )}
        <nav className="space-y-0.5 mb-6">
          {filteredToolsMenu.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) => cn(
                  "flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm font-medium transition-all duration-150 group relative",
                  isActive 
                    ? "bg-gray-100 dark:bg-gray-800 text-orange-600 dark:text-orange-500 before:content-[''] before:absolute before:-left-3 before:top-1/2 before:-translate-y-1/2 before:w-[3px] before:h-5 before:bg-orange-500 before:rounded-r-lg" 
                    : "text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white"
                )}
              >
                <Icon size={16} strokeWidth={1.8} className="shrink-0" />
                {!sidebarCollapsed && <span>{item.name}</span>}
                
                {/* Tooltip for collapsed mode */}
                {sidebarCollapsed && (
                  <div className="absolute left-14 invisible opacity-0 group-hover:visible group-hover:opacity-100 bg-gray-900 text-white text-xs px-2.5 py-1.5 rounded-md shadow-md whitespace-nowrap transition-all z-50">
                    {item.name}
                  </div>
                )}
              </NavLink>
            );
          })}
        </nav>

        
      </div>

      <div className="border-t border-gray-100 dark:border-gray-800 p-3 pt-4">
        {/* Footer Menu */}
        <nav className="space-y-0.5 mb-4">
          {FOOTER_MENU.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) => cn(
                  "flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-sm font-medium transition-all duration-150 group relative",
                  isActive 
                    ? "bg-gray-100 dark:bg-gray-800 text-orange-600 dark:text-orange-500 before:content-[''] before:absolute before:-left-3 before:top-1/2 before:-translate-y-1/2 before:w-[3px] before:h-5 before:bg-orange-500 before:rounded-r-lg" 
                    : "text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white"
                )}
              >
                <Icon size={16} strokeWidth={1.8} className="shrink-0" />
                {!sidebarCollapsed && <span>{item.name}</span>}
                
                {/* Tooltip for collapsed mode */}
                {sidebarCollapsed && (
                  <div className="absolute left-14 invisible opacity-0 group-hover:visible group-hover:opacity-100 bg-gray-900 text-white text-xs px-2.5 py-1.5 rounded-md shadow-md whitespace-nowrap transition-all z-50">
                    {item.name}
                  </div>
                )}
              </NavLink>
            );
          })}
        </nav>


        {/* Profile Section */}
        <div className="mt-4 flex items-center gap-2.5">
          {!sidebarCollapsed && (
            <div className="flex items-center gap-2.5 flex-1 overflow-hidden">
              <div className="h-8 w-8 rounded-full bg-gray-900 dark:bg-orange-500 flex items-center justify-center font-bold text-white shrink-0">
                {user?.prenom?.[0]}{user?.nom?.[0]}
              </div>
              <div className="flex flex-col min-w-0">
                <span className="text-sm font-semibold text-gray-900 dark:text-white truncate">
                  {user?.prenom} {user?.nom}
                </span>
                <span className="text-xs text-gray-400 capitalize truncate">
                  {user?.role?.replace('_', ' ')}
                </span>
              </div>
            </div>
          )}
          {sidebarCollapsed && (
            <div className="h-8 w-8 mx-auto rounded-full bg-gray-900 dark:bg-orange-500 flex items-center justify-center font-bold text-white group relative">
              {user?.prenom?.[0]}{user?.nom?.[0]}
              {/* Profile Hover info */}
              <div className="absolute left-14 invisible opacity-0 group-hover:visible group-hover:opacity-100 bg-gray-900 text-white text-xs p-2 rounded-md shadow-md transition-all whitespace-nowrap z-50">
                <div className="font-semibold">{user?.prenom} {user?.nom}</div>
                <div className="text-gray-400 capitalize">{user?.role?.replace('_', ' ')}</div>
              </div>
            </div>
          )}

          {!sidebarCollapsed && (
            <button 
              onClick={clearAuth}
              className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-400 hover:text-red-500 transition-colors"
              title="Déconnexion"
            >
              <LogOut size={16} />
            </button>
          )}
        </div>
      </div>
    </motion.aside>
    </>
  );
};
