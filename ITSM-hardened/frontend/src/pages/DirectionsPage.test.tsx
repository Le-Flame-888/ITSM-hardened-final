// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import DirectionsPage from './DirectionsPage';
import { createDirection, updateDirection, deleteDirection } from '@/api/organizations';

const state = vi.hoisted(() => ({ role: 'super_admin', loading: false, failed: false, items: [{ id: '1', nom: 'Direction RH', responsable: 'A B', created_at: '' }] }));
vi.mock('@/stores/authStore', () => ({ useAuthStore: (selector: (state: unknown) => unknown) => selector({ user: { role: state.role } }) }));
vi.mock('@/hooks/useOrganizations', () => ({ useDirections: () => ({ data: state.items, isLoading: state.loading, isError: state.failed, refetch: vi.fn() }) }));
vi.mock('@/api/organizations', () => ({ createDirection: vi.fn(), updateDirection: vi.fn(), deleteDirection: vi.fn() }));
function show() { return render(<QueryClientProvider client={new QueryClient({ defaultOptions: { mutations: { retry: false } } })}><DirectionsPage /></QueryClientProvider>); }
beforeEach(() => { vi.clearAllMocks(); state.role = 'super_admin'; state.loading = false; state.failed = false; state.items = [{ id: '1', nom: 'Direction RH', responsable: 'A B', created_at: '' }]; });
afterEach(cleanup);
describe('Directions management', () => {
  it('lists, views, creates and edits directions', async () => {
    show();
    fireEvent.click(screen.getByText('Voir'));
    expect(screen.getByText('Responsable : A B')).toBeTruthy();
    fireEvent.click(screen.getByText('Nouvelle direction'));
    fireEvent.change(screen.getByLabelText('Nom'), { target: { value: 'Direction IT' } });
    fireEvent.click(screen.getByText('Enregistrer'));
    await screen.findByRole('status');
    expect(createDirection).toHaveBeenCalledWith({ nom: 'Direction IT', responsable: '' });
    fireEvent.click(screen.getByLabelText('Modifier Direction RH'));
    fireEvent.change(screen.getByLabelText('Responsable'), { target: { value: 'C D' } });
    fireEvent.click(screen.getByText('Enregistrer'));
    await waitFor(() => expect(updateDirection).toHaveBeenCalledWith('1', { nom: 'Direction RH', responsable: 'C D' }));
  });
  it('confirms deletion and displays protected deletion errors', async () => {
    vi.mocked(deleteDirection).mockRejectedValue({ response: { data: { detail: 'Direction utilisée.' } } });
    show(); fireEvent.click(screen.getByLabelText('Supprimer Direction RH'));
    expect(deleteDirection).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Confirmer la suppression'));
    expect((await screen.findByRole('alert')).textContent).toContain('Direction utilisée.');
    vi.mocked(deleteDirection).mockResolvedValue(undefined);
    fireEvent.click(screen.getByText('Confirmer la suppression'));
    await screen.findByRole('status');
    expect(deleteDirection).toHaveBeenCalledWith('1');
  });
  it('shows server validation errors without indicating success', async () => {
    vi.mocked(createDirection).mockRejectedValue({ response: { data: { nom: ['Nom déjà utilisé.'] } } });
    show(); fireEvent.click(screen.getByText('Nouvelle direction'));
    fireEvent.change(screen.getByLabelText('Nom'), { target: { value: 'Duplicate' } });
    fireEvent.click(screen.getByText('Enregistrer'));
    expect((await screen.findByRole('alert')).textContent).toContain('Nom déjà utilisé.');
    expect(screen.queryByRole('status')).toBeNull();
  });
  it('keeps non-super administrators read-only', () => {
    state.role = 'it_admin'; show();
    expect(screen.queryByText('Nouvelle direction')).toBeNull();
    expect(screen.queryByText('Modifier')).toBeNull();
    expect(screen.getByText('Voir')).toBeTruthy();
  });
  it('handles loading, empty and failed requests', () => {
    state.loading = true; const view = show(); expect(screen.getByRole('status').textContent).toContain('Chargement');
    state.loading = false; state.items = []; view.rerender(<QueryClientProvider client={new QueryClient()}><DirectionsPage /></QueryClientProvider>);
    expect(screen.getByText('Aucune direction enregistrée.')).toBeTruthy();
    state.failed = true; view.rerender(<QueryClientProvider client={new QueryClient()}><DirectionsPage /></QueryClientProvider>);
    expect(screen.getByRole('alert')).toBeTruthy();
  });
});
