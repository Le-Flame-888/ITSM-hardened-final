// @vitest-environment jsdom
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { PALETTES, usePreferencesStore as store } from './preferencesStore';

beforeEach(() => { localStorage.clear(); vi.restoreAllMocks(); store.getState().load('user-a'); });
describe('account preferences', () => {
  it('previews every palette and restores saved appearance after signing in', () => {
    for (const palette of PALETTES) {
      store.getState().previewColor(palette.id);
      expect(document.documentElement.style.getPropertyValue('--accent')).toBe(palette.accent);
    }
    store.getState().toggleDarkMode(true);
    store.getState().saveAppearance();
    store.getState().load(null);
    store.getState().load('user-a');
    expect(store.getState().color).toBe(PALETTES[5].id);
    expect(document.documentElement.classList.contains('dark')).toBe(true);
  });
  it('persists supported widgets and isolates accounts', () => {
    store.getState().saveWidgets(['warranty', 'warranty', 'unknown']);
    store.getState().load('user-b');
    expect(store.getState().widgets).not.toContain('warranty');
    store.getState().load('user-a');
    expect(store.getState().widgets).toEqual(['warranty']);
  });
  it('does not apply failed widget saves and propagates appearance storage failures', () => {
    const before = store.getState().widgets;
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('Storage full'); });
    expect(() => store.getState().saveWidgets(['warranty'])).toThrow();
    expect(store.getState().widgets).toEqual(before);
    expect(() => store.getState().saveAppearance()).toThrow();
  });
  it('recovers safely from malformed stored preferences', () => {
    for (const value of ['bad json', 'null', '{"widgets":["bad"],"color":"bad"}']) {
      localStorage.setItem('sigai.preferences.user-a', value);
      expect(() => store.getState().load('user-a')).not.toThrow();
      expect(store.getState().color).toBe(PALETTES[2].id);
    }
  });
  it('restores the latest mode toggle after appearance save and reload', () => {
    store.getState().toggleDarkMode(true);
    store.getState().saveAppearance();
    store.getState().toggleDarkMode(false);
    store.getState().load('user-a');
    expect(store.getState().darkMode).toBe(false);
    expect(document.documentElement.classList.contains('dark')).toBe(false);
    expect(localStorage.getItem('darkMode')).toBeNull();
  });
  it('uses the system default for an unsaved account rather than inheriting another account', () => {
    vi.stubGlobal('matchMedia', undefined);
    store.getState().toggleDarkMode(true);
    store.getState().previewColor(PALETTES[5].id);
    store.getState().saveAppearance();
    store.getState().load('user-b');
    expect(store.getState().darkMode).toBe(false);
    expect(store.getState().color).toBe(PALETTES[2].id);
    store.getState().toggleDarkMode(false);
    store.getState().load('user-a');
    expect(store.getState().darkMode).toBe(true);
    expect(store.getState().color).toBe(PALETTES[5].id);
    vi.unstubAllGlobals();
  });
  it('migrates the legacy key once, without giving it to a second account', () => {
    localStorage.setItem('darkMode', 'true');
    store.getState().load('user-a');
    expect(store.getState().darkMode).toBe(true);
    expect(localStorage.getItem('darkMode')).toBeNull();
    store.getState().load('user-b');
    expect(store.getState().darkMode).toBe(false);
  });
  it('does not save an unsaved palette when mode alone changes', () => {
    store.getState().previewColor(PALETTES[5].id);
    store.getState().toggleDarkMode(true);
    store.getState().load('user-a');
    expect(store.getState().darkMode).toBe(true);
    expect(store.getState().color).toBe(PALETTES[2].id);
  });
});
