import { create } from 'zustand';

interface UIState {
  sidebarCollapsed: boolean;
  darkMode: boolean;
  commandPaletteOpen: boolean;
  mobileMenuOpen: boolean;
  toggleSidebar: () => void;
  toggleDarkMode: (value?: boolean) => void;
  setCommandPaletteOpen: (open: boolean) => void;
  setMobileMenuOpen: (open: boolean) => void;
}

export const useUIStore = create<UIState>((set) => {
  // Initialize dark mode from localStorage or system preference
  const savedDarkMode = localStorage.getItem('darkMode');
  const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const initialDarkMode = savedDarkMode !== null ? savedDarkMode === 'true' : systemPrefersDark;
  
  // Apply initial dark mode state
  if (initialDarkMode) {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }

  return {
    sidebarCollapsed: false,
    darkMode: initialDarkMode,
    commandPaletteOpen: false,
    mobileMenuOpen: false,
    
    toggleSidebar: () => set((state) => ({ 
      sidebarCollapsed: !state.sidebarCollapsed 
    })),
    
    toggleDarkMode: (value?: boolean) => set((state) => {
      const newDarkMode = value !== undefined ? value : !state.darkMode;
      localStorage.setItem('darkMode', String(newDarkMode));
      
      if (newDarkMode) {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
      
      console.log('Dark mode toggled:', newDarkMode, 'HTML class:', document.documentElement.classList.contains('dark'));
      
      return { darkMode: newDarkMode };
    }),
    
    setCommandPaletteOpen: (open: boolean) => set({ 
      commandPaletteOpen: open 
    }),
    
    setMobileMenuOpen: (open: boolean) => set({ 
      mobileMenuOpen: open 
    }),
  };
});
