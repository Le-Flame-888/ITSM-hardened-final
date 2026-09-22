// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import ResetPasswordPage from './ResetPasswordPage';
import ForgotPasswordPage from './ForgotPasswordPage';
import { passwordResetApi } from '@/api/passwordReset';
import { useAuthStore } from '@/stores/authStore';

vi.mock('@/api/passwordReset', () => ({ passwordResetApi: { post: vi.fn() } }));
vi.mock('@/stores/authStore', () => ({ useAuthStore: { getState: () => ({ clearAuth: clearAuth }) } }));
const { clearAuth } = vi.hoisted(() => ({ clearAuth: vi.fn() }));
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }));

function show(page = <ResetPasswordPage />) {
  const client = new QueryClient();
  return render(<QueryClientProvider client={client}><MemoryRouter>{page}</MemoryRouter></QueryClientProvider>);
}

function fill(password = 'NewSecurePass123!') {
  fireEvent.change(screen.getByLabelText('Nouveau mot de passe'), { target: { value: password } });
  fireEvent.change(screen.getByLabelText('Confirmer le mot de passe'), { target: { value: password } });
}

beforeEach(() => {
  vi.clearAllMocks();
  window.history.replaceState(null, '', '/reset-password#token=' + 'a'.repeat(43));
});
afterEach(cleanup);

describe('password recovery UI', () => {
  it('removes the bearer token from browser history and submits it in the body', async () => {
    vi.mocked(passwordResetApi.post).mockResolvedValue({ data: {} });
    show();
    expect(window.location.hash).toBe('');
    fill();
    fireEvent.click(screen.getByRole('button', { name: 'Enregistrer le mot de passe' }));
    await screen.findByRole('status');
    expect(passwordResetApi.post).toHaveBeenCalledWith('auth/password-reset/confirm/', {
      token: 'a'.repeat(43), new_password: 'NewSecurePass123!', confirm_password: 'NewSecurePass123!',
    });
    expect(useAuthStore.getState().clearAuth).toHaveBeenCalledOnce();
    expect(screen.getByRole('link', { name: 'Se connecter' }).getAttribute('href')).toBe('/login');
  });

  it('shows missing-token recovery without a password form', () => {
    window.history.replaceState(null, '', '/reset-password');
    show();
    expect(screen.getByRole('alert').textContent).toContain('invalide');
    expect(screen.queryByRole('button')).toBeNull();
    expect(passwordResetApi.post).not.toHaveBeenCalled();
  });

  it('blocks mismatched passwords', async () => {
    show();
    fill();
    fireEvent.change(screen.getByLabelText('Confirmer le mot de passe'), { target: { value: 'Different123!' } });
    fireEvent.click(screen.getByRole('button'));
    expect((await screen.findByRole('alert')).textContent).toContain('correspondent pas');
    expect(passwordResetApi.post).not.toHaveBeenCalled();
  });

  it('renders expired-token errors and allows requesting another link', async () => {
    vi.mocked(passwordResetApi.post).mockRejectedValue({ response: { status: 400, data: { error: ['Lien expiré.'] } } });
    show();
    fill();
    fireEvent.click(screen.getByRole('button'));
    expect((await screen.findByRole('alert')).textContent).toBe('Lien expiré.');
    expect(screen.getByRole('link').getAttribute('href')).toBe('/forgot-password');
  });

  it('renders rate-limit errors without claiming success', async () => {
    vi.mocked(passwordResetApi.post).mockRejectedValue({ response: { status: 429 } });
    show();
    fill();
    fireEvent.click(screen.getByRole('button'));
    expect((await screen.findByRole('alert')).textContent).toContain('Trop de tentatives');
    expect(screen.queryByRole('status')).toBeNull();
  });

  it('normalizes recovery email and displays a generic acknowledgement', async () => {
    vi.mocked(passwordResetApi.post).mockResolvedValue({ data: {} });
    show(<ForgotPasswordPage />);
    fireEvent.change(screen.getByLabelText('Email professionnel'), { target: { value: 'Person@Example.test' } });
    fireEvent.submit(screen.getByRole('button').closest('form')!);
    await waitFor(() => expect(passwordResetApi.post).toHaveBeenCalledWith('auth/password-reset/', { email: 'person@example.test' }));
    expect((await screen.findByText(/Si un compte existe/)).textContent).toContain('Si un compte existe');
  });
});
