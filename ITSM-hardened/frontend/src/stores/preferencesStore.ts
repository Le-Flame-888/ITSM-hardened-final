import { create } from 'zustand';

export const PALETTES = [
  { id: '#0F172A', label: 'Marine', accent: '#334155', text: '#475569', darkText: '#cbd5e1' },
  { id: '#1E293B', label: 'Ardoise', accent: '#475569', text: '#475569', darkText: '#cbd5e1' },
  { id: '#F97316', label: 'Orange', accent: '#c2410c', text: '#c2410c', darkText: '#fdba74' },
  { id: '#3B82F6', label: 'Bleu', accent: '#1d4ed8', text: '#1d4ed8', darkText: '#93c5fd' },
  { id: '#10B981', label: 'Vert', accent: '#047857', text: '#047857', darkText: '#6ee7b7' },
  { id: '#8B5CF6', label: 'Violet', accent: '#6d28d9', text: '#6d28d9', darkText: '#c4b5fd' },
];
export const WIDGETS = [
  { id: 'total', label: 'Total Actifs' }, { id: 'stock', label: 'En Stock' },
  { id: 'assigned', label: 'Attribués' }, { id: 'faulty', label: 'En Panne' },
  { id: 'reformed', label: 'Réformés' }, { id: 'warranty', label: 'Garanties < 30j' },
  { id: 'acquisitions', label: 'Acquisitions' }, { id: 'directions', label: 'Répartition par Direction' },
  { id: 'distribution', label: 'Répartition par Type' },
];
const defaults = ['total', 'stock', 'assigned', 'faulty', 'acquisitions', 'directions', 'distribution'];
function applyColor(color: string) {
  const palette = PALETTES.find(p => p.id === color) ?? PALETTES[2];
  const style = document.documentElement.style;
  style.setProperty('--accent', palette.accent);
  style.setProperty('--accent-text', palette.text);
  style.setProperty('--accent-dark-text', palette.darkText);
}
interface Preferences {
  account: string | null;
  darkMode: boolean;
  color: string;
  widgets: string[];
  widgetDialog: boolean;
  load: (account: string | null) => void;
  previewColor: (color: string) => void;
  toggleDarkMode: (value?: boolean) => void;
  saveAppearance: () => void;
  saveWidgets: (widgets: string[]) => void;
  openWidgets: (open: boolean) => void;
}
function systemDarkMode() {
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ?? false;
}
function applyDarkMode(darkMode: boolean) {
  document.documentElement.classList.toggle('dark', darkMode);
}
function read(account: string) {
  try {
    const value = JSON.parse(localStorage.getItem(`sigai.preferences.${account}`) || '{}');
    return value && typeof value === 'object' && !Array.isArray(value) ? value : {};
  }
  catch { return {}; }
}
export const usePreferencesStore = create<Preferences>((set, get) => ({
  account: null, darkMode: systemDarkMode(), color: PALETTES[2].id, widgets: [...defaults], widgetDialog: false,
  load: account => {
    const saved = account ? read(account) : {};
    let darkMode = typeof saved.darkMode === 'boolean' ? saved.darkMode : systemDarkMode();
    // Claim the old browser-wide preference for the first signed-in account only.
    if (account) {
      try {
        const legacy = localStorage.getItem('darkMode');
        if (typeof saved.darkMode !== 'boolean' && (legacy === 'true' || legacy === 'false')) {
          localStorage.setItem(`sigai.preferences.${account}`, JSON.stringify({ ...saved, darkMode: legacy === 'true' }));
          darkMode = legacy === 'true';
        }
        localStorage.removeItem('darkMode');
      } catch { /* Unavailable storage leaves the system default or saved account choice. */ }
    }
    const color = PALETTES.some(p => p.id === saved.color) ? saved.color : PALETTES[2].id;
    applyColor(color);
    applyDarkMode(darkMode);
    set({ account, darkMode, color, widgetDialog: false, widgets: Array.isArray(saved.widgets)
      ? [...new Set<string>(saved.widgets.filter((id: string) => WIDGETS.some(w => w.id === id)))] : [...defaults] });
  },
  previewColor: color => { if (PALETTES.some(p => p.id === color)) { applyColor(color); set({ color }); } },
  toggleDarkMode: value => {
    const { account, darkMode: current } = get();
    const darkMode = value ?? !current;
    if (!account) throw new Error('Compte requis');
    // Persist only mode here: an unsaved palette preview must remain unsaved.
    localStorage.setItem(`sigai.preferences.${account}`, JSON.stringify({ ...read(account), darkMode }));
    applyDarkMode(darkMode);
    set({ darkMode });
  },
  saveAppearance: () => {
    const { account, color, darkMode } = get();
    if (!account) throw new Error('Compte requis');
    localStorage.setItem(`sigai.preferences.${account}`, JSON.stringify({ ...read(account), color, darkMode }));
  },
  saveWidgets: widgets => {
    const { account } = get();
    if (!account) throw new Error('Compte requis');
    const valid = [...new Set(widgets.filter(id => WIDGETS.some(w => w.id === id)))];
    localStorage.setItem(`sigai.preferences.${account}`, JSON.stringify({ ...read(account), widgets: valid }));
    set({ widgets: valid });
  },
  openWidgets: widgetDialog => set({ widgetDialog }),
}));
applyDarkMode(usePreferencesStore.getState().darkMode);
