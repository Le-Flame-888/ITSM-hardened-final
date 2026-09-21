import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useUIStore } from '@/stores/uiStore';
import { 
  Search, 
  LayoutDashboard, 
  Laptop, 
  UserCheck, 
  Key, 
  Users, 
  History, 
  Settings,
  X
} from 'lucide-react';
import { cn } from '@/lib/utils';

interface CommandItem {
  id: string;
  label: string;
  icon: React.ElementType;
  path: string;
  category: string;
  shortcut?: string;
}

const COMMANDS: CommandItem[] = [
  { id: 'dashboard', label: 'Tableau de bord', icon: LayoutDashboard, path: '/dashboard', category: 'Navigation', shortcut: 'D' },
  { id: 'actifs', label: 'Gestion des actifs', icon: Laptop, path: '/actifs', category: 'Navigation', shortcut: 'A' },
  { id: 'attributions', label: 'Attributions', icon: UserCheck, path: '/attributions', category: 'Navigation', shortcut: 'T' },
  { id: 'licences', label: 'Licences logicielles', icon: Key, path: '/licences', category: 'Navigation', shortcut: 'L' },
  { id: 'users', label: 'Utilisateurs', icon: Users, path: '/users', category: 'Navigation', shortcut: 'U' },
  { id: 'audit', label: 'Journal d\'audit', icon: History, path: '/audit-logs', category: 'Navigation', shortcut: 'J' },
  { id: 'settings', label: 'Paramètres', icon: Settings, path: '/settings', category: 'Navigation', shortcut: 'P' },
  { id: 'new-asset', label: 'Nouvel actif', icon: Laptop, path: '/actifs/new', category: 'Actions', shortcut: 'N' },
];

export const CommandPalette: React.FC = () => {
  const { commandPaletteOpen, setCommandPaletteOpen } = useUIStore();
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);

  const filteredCommands = COMMANDS.filter(cmd =>
    cmd.label.toLowerCase().includes(searchQuery.toLowerCase()) ||
    cmd.category.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      setCommandPaletteOpen(true);
    }
    if (e.key === 'Escape') {
      setCommandPaletteOpen(false);
    }
    if (commandPaletteOpen) {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        setSelectedIndex((prev) => (prev + 1) % filteredCommands.length);
      }
      if (e.key === 'ArrowUp') {
        e.preventDefault();
        setSelectedIndex((prev) => (prev - 1 + filteredCommands.length) % filteredCommands.length);
      }
      if (e.key === 'Enter' && filteredCommands.length > 0) {
        e.preventDefault();
        navigate(filteredCommands[selectedIndex].path);
        setCommandPaletteOpen(false);
      }
    }
  }, [commandPaletteOpen, filteredCommands, selectedIndex, navigate, setCommandPaletteOpen]);

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  useEffect(() => {
    if (commandPaletteOpen) {
      setSearchQuery('');
      setSelectedIndex(0);
    }
  }, [commandPaletteOpen]);

  const handleSelect = (command: CommandItem) => {
    navigate(command.path);
    setCommandPaletteOpen(false);
  };

  if (!commandPaletteOpen) return null;

  const categories = [...new Set(filteredCommands.map(cmd => cmd.category))];

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-[20vh]">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/50 backdrop-blur-sm animate-fade-in"
        onClick={() => setCommandPaletteOpen(false)}
      />
      
      {/* Command Palette */}
      <div className="relative w-full max-w-2xl mx-4 bg-white dark:bg-gray-900 rounded-2xl shadow-2xl border border-gray-200 dark:border-gray-800 overflow-hidden animate-fade-in">
        {/* Header */}
        <div className="flex items-center px-4 py-3 border-b border-gray-200 dark:border-gray-800">
          <Search size={18} className="text-gray-400 mr-3" />
          <input
            type="text"
            placeholder="Rechercher une commande..."
            className="flex-1 bg-transparent outline-none text-gray-900 dark:text-white placeholder-gray-400"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            autoFocus
          />
          <kbd className="hidden sm:inline-flex items-center gap-1 px-2 py-1 text-xs font-mono text-gray-400 dark:text-gray-500 bg-gray-100 dark:bg-gray-800 rounded">
            ESC
          </kbd>
        </div>

        {/* Results */}
        <div className="max-h-[400px] overflow-y-auto p-2">
          {filteredCommands.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-gray-500 dark:text-gray-400">
              <Search size={32} className="opacity-20 mb-2" />
              <p className="text-sm">Aucune commande trouvée</p>
            </div>
          ) : (
            categories.map((category) => (
              <div key={category}>
                <div className="px-3 py-2 text-xs font-bold text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  {category}
                </div>
                {filteredCommands
                  .filter(cmd => cmd.category === category)
                  .map((command) => {
                    const globalIndex = filteredCommands.indexOf(command);
                    const Icon = command.icon;
                    return (
                      <button
                        key={command.id}
                        onClick={() => handleSelect(command)}
                        className={cn(
                          "w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all",
                          globalIndex === selectedIndex
                            ? "bg-orange-50 dark:bg-orange-900/20 text-orange-600 dark:text-orange-400"
                            : "hover:bg-gray-50 dark:hover:bg-gray-800/50 text-gray-900 dark:text-white"
                        )}
                      >
                        <div className={cn(
                          "p-2 rounded-lg",
                          globalIndex === selectedIndex ? "bg-orange-100 dark:bg-orange-900/40" : "bg-gray-100 dark:bg-gray-800"
                        )}>
                          <Icon size={16} />
                        </div>
                        <div className="flex-1">
                          <span className="text-sm font-medium">{command.label}</span>
                        </div>
                        {command.shortcut && (
                          <kbd className="hidden sm:inline-flex items-center gap-1 px-2 py-1 text-xs font-mono text-gray-400 dark:text-gray-500 bg-gray-100 dark:bg-gray-800 rounded">
                            {command.shortcut}
                          </kbd>
                        )}
                      </button>
                    );
                  })}
              </div>
            ))
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between px-4 py-2 border-t border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50">
          <div className="flex items-center gap-4 text-xs text-gray-500 dark:text-gray-400">
            <div className="flex items-center gap-1">
              <kbd className="px-1.5 py-0.5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded">↑↓</kbd>
              <span>Navigation</span>
            </div>
            <div className="flex items-center gap-1">
              <kbd className="px-1.5 py-0.5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded">↵</kbd>
              <span>Sélectionner</span>
            </div>
            <div className="flex items-center gap-1">
              <kbd className="px-1.5 py-0.5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded">ESC</kbd>
              <span>Fermer</span>
            </div>
          </div>
          <button
            onClick={() => setCommandPaletteOpen(false)}
            className="p-1 rounded hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 transition-colors"
          >
            <X size={16} />
          </button>
        </div>
      </div>
    </div>
  );
};
