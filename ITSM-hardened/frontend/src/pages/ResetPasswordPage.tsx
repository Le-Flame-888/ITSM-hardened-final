import { useEffect, useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { passwordResetApi } from '@/api/passwordReset';
import { useAuthStore } from '@/stores/authStore';
import { useQueryClient } from '@tanstack/react-query';

export default function ResetPasswordPage() {
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get('token') || '');
  const [password, setPassword] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const queryClient = useQueryClient();
  useEffect(() => { window.history.replaceState(null, '', window.location.pathname); }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (password !== confirmation) { setError('Les mots de passe ne correspondent pas.'); return; }
    setBusy(true);
    setError('');
    try {
      await passwordResetApi.post('auth/password-reset/confirm/', {
        token, new_password: password, confirm_password: confirmation,
      });
      useAuthStore.getState().clearAuth();
      queryClient.clear();
      setPassword('');
      setConfirmation('');
      setDone(true);
    } catch (failure: unknown) {
      const response = (failure as { response?: { status?: number; data?: { error?: string | string[] } } }).response;
      const detail = response?.data?.error;
      setError(response?.status === 429 ? 'Trop de tentatives. Réessayez plus tard.' :
        Array.isArray(detail) ? detail.join(' ') : detail || 'Lien invalide ou expiré. Demandez un nouveau lien.');
    } finally { setBusy(false); }
  }

  return <main className="min-h-screen flex items-center justify-center bg-gray-100 dark:bg-gray-950 p-4">
    <section className="w-full max-w-md rounded-xl bg-white dark:bg-gray-900 p-8 shadow-xl space-y-5">
      <h1 className="text-2xl font-bold">Réinitialiser le mot de passe</h1>
      {done ? <><p role="status">Mot de passe réinitialisé.</p><Link to="/login">Se connecter</Link></> :
        token.length !== 43 ? <><p role="alert">Lien invalide ou incomplet.</p><Link to="/forgot-password">Demander un nouveau lien</Link></> :
        <form onSubmit={submit} className="space-y-4">
          <p>Au moins 12 caractères, une majuscule, une minuscule, un chiffre et un caractère spécial.</p>
          <label className="block">Nouveau mot de passe<input className="form-input" type="password"
            autoComplete="new-password" minLength={12} maxLength={256} required value={password}
            onChange={e => setPassword(e.target.value)} /></label>
          <label className="block">Confirmer le mot de passe<input className="form-input" type="password"
            autoComplete="new-password" minLength={12} maxLength={256} required value={confirmation}
            onChange={e => setConfirmation(e.target.value)} /></label>
          {error && <p role="alert" className="text-red-600">{error}</p>}
          <button disabled={busy} className="w-full rounded-lg bg-orange-500 text-white p-3 disabled:opacity-50">
            {busy ? 'En cours…' : 'Enregistrer le mot de passe'}</button>
          <Link className="block" to="/forgot-password">Demander un nouveau lien</Link>
        </form>}
    </section>
  </main>;
}
