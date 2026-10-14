// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import DashboardPage from './DashboardPage';
import { Topbar } from '@/components/layout/Topbar';
import { WidgetPicker } from '@/components/common/WidgetPicker';
import { usePreferencesStore as store } from '@/stores/preferencesStore';

vi.mock('@/hooks/useDashboard', () => ({ useDashboardStats: () => ({}), useParcParType: () => ({}), useParcParDirection: () => ({}), useExpirations: () => ({}) }));
vi.mock('@/hooks/useAssets', () => ({ useAssets: () => ({}) }));
vi.mock('@/api/assets', () => ({ exportExcel: vi.fn() }));
vi.mock('@/stores/authStore', () => ({ useAuthStore: () => ({ user: { prenom: 'Test', nom: 'User' }, clearAuth: vi.fn() }) }));
vi.mock('@/stores/uiStore', () => ({ useUIStore: () => ({ darkMode: false, toggleDarkMode: vi.fn(), setMobileMenuOpen: vi.fn() }) }));
vi.mock('@/components/common/NotificationCenter', () => ({ NotificationCenter: () => <button>Notifications</button> }));
vi.mock('@/components/common/KpiCard', () => ({ KpiCard: ({ label }: { label: string }) => <div data-testid="kpi">{label}</div> }));
vi.mock('@/components/charts/DonutChart', () => ({ DonutChart: () => null }));
beforeEach(() => {
  localStorage.clear(); store.getState().load('user');
  HTMLDialogElement.prototype.showModal = vi.fn(function (this: HTMLDialogElement) { this.setAttribute('open', ''); });
  HTMLDialogElement.prototype.close = vi.fn(function (this: HTMLDialogElement) { this.removeAttribute('open'); });
});
afterEach(cleanup);
it('adds and removes dashboard widgets through both controls, retaining essential header actions', () => {
  render(<MemoryRouter initialEntries={['/dashboard']}><Topbar /><DashboardPage /><WidgetPicker /></MemoryRouter>);
  expect(screen.getAllByTestId('kpi')).toHaveLength(4);
  expect(screen.getByRole('button', { name: 'Notifications' })).toBeTruthy();
  expect(screen.getByRole('button', { name: 'Menu du compte' })).toBeTruthy();
  expect(screen.getByRole('button', { name: 'Changer le mode clair ou sombre' })).toBeTruthy();
  expect(screen.queryByText('JD')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: /Ajouter Widget/ }));
  fireEvent.click(screen.getByLabelText('Garanties < 30j'));
  fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }));
  expect(screen.getAllByTestId('kpi')).toHaveLength(5);
  fireEvent.click(screen.getByRole('button', { name: /Personnaliser Widget/ }));
  fireEvent.click(screen.getByLabelText('En Stock'));
  fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }));
  expect(screen.getAllByTestId('kpi')).toHaveLength(4);
  expect(store.getState().widgets).not.toContain('stock');
});
