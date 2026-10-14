import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useDirections } from '@/hooks/useOrganizations';
import { createDirection, updateDirection, deleteDirection } from '@/api/organizations';
import { useAuthStore } from '@/stores/authStore';
import type { Direction } from '@/types';

function message(error: unknown): string {
  const data = (error as { response?: { data?: Record<string, unknown> } }).response?.data;
  return data ? Object.entries(data).map(([key, value]) => `${key === 'detail' ? '' : key + ' : '}${Array.isArray(value) ? value.join(' ') : String(value)}`).join(' ') : 'Impossible de contacter le serveur.';
}
export default function DirectionsPage() {
  const { data: directions, isLoading, isError, refetch } = useDirections();
  const canWrite = useAuthStore(state => state.user?.role === 'super_admin');
  const client = useQueryClient();
  const [editing, setEditing] = useState<Direction | null>(null);
  const [formOpen, setFormOpen] = useState(false);
  const [nom, setNom] = useState('');
  const [responsable, setResponsable] = useState('');
  const [viewing, setViewing] = useState<Direction | null>(null);
  const [deleting, setDeleting] = useState<Direction | null>(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const mutation = useMutation({
    mutationFn: async (action: 'save' | 'delete') => {
      if (action === 'delete' && deleting) return deleteDirection(deleting.id);
      return editing ? updateDirection(editing.id, { nom, responsable }) : createDirection({ nom, responsable });
    },
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ['directions'] });
      setFormOpen(false); setDeleting(null); setError(''); setSuccess('Direction mise à jour avec succès.');
    },
    onError: error => { setSuccess(''); setError(message(error)); },
  });
  function edit(direction: Direction | null) {
    setEditing(direction); setNom(direction?.nom ?? ''); setResponsable(direction?.responsable ?? '');
    setFormOpen(true); setError(''); setSuccess(''); setDeleting(null); setViewing(null);
  }
  return <div className="space-y-5 text-gray-900 dark:text-white">
    <div className="flex flex-wrap justify-between gap-3"><h1 className="text-2xl font-bold">Directions</h1>
      {canWrite && <button className="accent-button px-4 py-2 rounded-lg" onClick={() => edit(null)}>Nouvelle direction</button>}</div>
    {error && <p role="alert" className="text-red-600 dark:text-red-400">{error}</p>}
    {success && <p role="status">{success}</p>}
    {isLoading ? <p role="status">Chargement des directions…</p> : isError ? <div role="alert">Erreur lors du chargement des directions. <button onClick={() => void refetch()}>Réessayer</button></div> :
      <div className="overflow-x-auto rounded-xl border border-gray-200 dark:border-gray-700"><table className="w-full text-left"><thead><tr><th className="p-3">Nom</th><th>Responsable</th><th>Actions</th></tr></thead>
        <tbody>{directions?.map(direction => <tr key={direction.id} className="border-t border-gray-200 dark:border-gray-700"><td className="p-3">{direction.nom}</td><td>{direction.responsable || 'Non renseigné'}</td><td className="p-3"><div className="flex flex-wrap gap-3">
          <button onClick={() => { setViewing(direction); setFormOpen(false); }}>Voir</button>
          {canWrite && <><button aria-label={`Modifier ${direction.nom}`} onClick={() => edit(direction)}>Modifier</button><button aria-label={`Supprimer ${direction.nom}`} onClick={() => { setDeleting(direction); setFormOpen(false); setError(''); }}>Supprimer</button></>}
        </div></td></tr>)}</tbody></table>{directions?.length === 0 && <p className="p-5">Aucune direction enregistrée.</p>}</div>}
    {viewing && <section className="p-4 rounded-xl border border-gray-300 dark:border-gray-700" aria-label="Détail de la direction"><h2 className="font-bold">{viewing.nom}</h2><p>Responsable : {viewing.responsable || 'Non renseigné'}</p><button onClick={() => setViewing(null)}>Fermer</button></section>}
    {canWrite && formOpen && <form className="p-5 space-y-4 rounded-xl bg-white dark:bg-gray-800" aria-label={editing ? 'Modifier la direction' : 'Créer une direction'} onSubmit={e => { e.preventDefault(); setError(''); setSuccess(''); mutation.mutate('save'); }}>
      <h2 className="font-bold">{editing ? 'Modifier la direction' : 'Créer une direction'}</h2>
      <label className="block">Nom<input autoFocus className="form-input mt-1" required maxLength={150} value={nom} onChange={e => setNom(e.target.value)} /></label>
      <label className="block">Responsable<input className="form-input mt-1" maxLength={150} value={responsable} onChange={e => setResponsable(e.target.value)} /></label>
      <div className="flex gap-3"><button disabled={mutation.isPending} className="accent-button px-4 py-2 rounded-lg">{mutation.isPending ? 'Enregistrement…' : 'Enregistrer'}</button><button type="button" disabled={mutation.isPending} onClick={() => setFormOpen(false)}>Annuler</button></div>
    </form>}
    {canWrite && deleting && <section className="p-5 space-y-3 border rounded-xl" aria-label="Confirmer la suppression"><p>Supprimer la direction « {deleting.nom} » ? Les directions utilisées ne peuvent pas être supprimées.</p><div className="flex gap-4"><button disabled={mutation.isPending} onClick={() => mutation.mutate('delete')}>Confirmer la suppression</button><button disabled={mutation.isPending} onClick={() => setDeleting(null)}>Annuler</button></div></section>}
  </div>;
}
