import { create } from 'zustand';

interface UIState {
  sidebarCollapsed: boolean;
  commandPaletteOpen: boolean;
  mobileMenuOpen: boolean;
  toggleSidebar: () => void;
  setCommandPaletteOpen: (open: boolean) => void;
  setMobileMenuOpen: (open: boolean) => void;
}

export const useUIStore = create<UIState>((set) => {
  return {
    sidebarCollapsed: false,
    commandPaletteOpen: false,
    mobileMenuOpen: false,
    
    toggleSidebar: () => set((state) => ({ 
      sidebarCollapsed: !state.sidebarCollapsed 
    })),
    
    setCommandPaletteOpen: (open: boolean) => set({ 
      commandPaletteOpen: open 
    }),
    
    setMobileMenuOpen: (open: boolean) => set({ 
      mobileMenuOpen: open 
    }),
  };
});
