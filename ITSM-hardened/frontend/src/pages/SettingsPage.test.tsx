// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import SettingsPage from './SettingsPage';
import { usePreferencesStore as store } from '@/stores/preferencesStore';
import { updateUser, setupMFA, verifyMFA } from '@/api/users';
import { Topbar } from '@/components/layout/Topbar';
import { MemoryRouter } from 'react-router-dom';
import { toast } from 'sonner';

vi.mock('@/stores/authStore', () => ({ useAuthStore: () => ({ user: { id: 'user', nom: 'Test', prenom: 'User', role: 'super_admin' }, updateUser: vi.fn() }) }));
vi.mock('@/stores/uiStore', () => ({ useUIStore: () => ({ setMobileMenuOpen: vi.fn() }) }));
vi.mock('@/components/common/NotificationCenter', () => ({ NotificationCenter: () => null }));
vi.mock('@/api/users', () => ({ updateUser: vi.fn(), changePassword: vi.fn(), setupMFA: vi.fn(), verifyMFA: vi.fn(), disableMFA: vi.fn() }));
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }));
beforeEach(() => { localStorage.clear(); vi.clearAllMocks(); store.getState().load('user'); });
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
it('previews the palette and saves appearance without calling the profile API', () => {
  render(<SettingsPage />); fireEvent.click(screen.getByRole('button', { name: 'Apparence' }));
  fireEvent.click(screen.getByRole('button', { name: 'Bleu' }));
  expect(store.getState().color).toBe('#3B82F6');
  fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }));
  expect(toast.success).toHaveBeenCalledWith('Apparence enregistrée');
  expect(updateUser).not.toHaveBeenCalled();
  expect((screen.getByRole('button', { name: 'Enregistré !' }) as HTMLButtonElement).disabled).toBe(false);
  store.getState().load('user'); expect(store.getState().color).toBe('#3B82F6');
});
it('reports failed saves and allows retry without falsely showing success', () => {
  render(<SettingsPage />); fireEvent.click(screen.getByRole('button', { name: 'Apparence' }));
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('Storage full'); });
  fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }));
  expect(toast.error).toHaveBeenCalled(); expect(toast.success).not.toHaveBeenCalled();
  expect((screen.getByRole('button', { name: 'Enregistrer' }) as HTMLButtonElement).disabled).toBe(false);
});
it('shares mode between header and settings and restores each account on reload', () => {
  render(<MemoryRouter initialEntries={['/settings']}><Topbar /><SettingsPage /></MemoryRouter>);
  fireEvent.click(screen.getByRole('button', { name: 'Apparence' }));
  fireEvent.click(screen.getByRole('button', { name: 'Changer le mode clair ou sombre' }));
  expect(screen.getByRole('switch', { name: 'Mode sombre' }).getAttribute('aria-checked')).toBe('true');
  fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }));
  fireEvent.click(screen.getByRole('switch', { name: 'Mode sombre' }));
  expect(store.getState().darkMode).toBe(false);
  store.getState().load('user');
  expect(store.getState().darkMode).toBe(false);
});
it('uses only an inline QR image and clears the setup secret on cancellation', async () => {
  const secret = 'TESTSECRET';
  vi.mocked(setupMFA).mockResolvedValue({ secret, qr_code: 'data:image/svg+xml;base64,PHN2Zy8+' });
  render(<SettingsPage />);
  fireEvent.click(screen.getByRole('button', { name: 'Sécurité' }));
  fireEvent.click(screen.getByRole('button', { name: 'Configurer le 2FA' }));
  const image = await screen.findByAltText('MFA QR Code');
  expect(image.getAttribute('src')).toBe('data:image/svg+xml;base64,PHN2Zy8+');
  expect(document.body.innerHTML).not.toContain('qrserver');
  expect(JSON.stringify(localStorage)).not.toContain(secret);
  fireEvent.click(screen.getByRole('button', { name: 'Annuler' }));
  expect(screen.queryByText(secret)).toBeNull();
  expect(screen.queryByAltText('MFA QR Code')).toBeNull();
});
it('preserves verification and clears enrollment data after successful activation', async () => {
  vi.mocked(setupMFA).mockResolvedValue({ secret: 'TESTSECRET', qr_code: 'data:image/svg+xml;base64,PHN2Zy8+' });
  vi.mocked(verifyMFA).mockResolvedValue({ message: 'Enabled' });
  render(<SettingsPage />);
  fireEvent.click(screen.getByRole('button', { name: 'Sécurité' }));
  fireEvent.click(screen.getByRole('button', { name: 'Configurer le 2FA' }));
  await screen.findByAltText('MFA QR Code');
  fireEvent.change(screen.getByPlaceholderText('000000'), { target: { value: '123456' } });
  fireEvent.click(screen.getByRole('button', { name: 'Valider & Activer' }));
  await screen.findByRole('button', { name: 'Configurer le 2FA' });
  expect(verifyMFA).toHaveBeenCalledWith('123456');
  expect(screen.queryByText('TESTSECRET')).toBeNull();
});

it.each(['cancel', 'leave'])('ignores a setup response after %s while pending', async boundary => {
  let resolve!: (value: Awaited<ReturnType<typeof setupMFA>>) => void;
  vi.mocked(setupMFA).mockReturnValue(new Promise(done => { resolve = done; }));
  render(<SettingsPage />);
  fireEvent.click(screen.getByRole('button', { name: 'S\u00e9curit\u00e9' }));
  fireEvent.click(screen.getByRole('button', { name: 'Configurer le 2FA' }));
  fireEvent.click(screen.getByRole('button', { name: boundary === 'cancel' ? 'Annuler la configuration' : 'Apparence' }));
  await act(async () => { resolve({ secret: 'LATESECRET', qr_code: 'data:image/svg+xml;base64,PHN2Zy8+' }); });
  if (boundary === 'leave') fireEvent.click(screen.getByRole('button', { name: 'S\u00e9curit\u00e9' }));
  expect(screen.queryByAltText('MFA QR Code')).toBeNull();
  expect(screen.queryByText('LATESECRET')).toBeNull();
  expect(screen.getByRole('button', { name: 'Configurer le 2FA' })).toBeTruthy();
});
