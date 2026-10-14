import { useEffect, useRef, useState } from 'react';
import { usePreferencesStore, WIDGETS } from '@/stores/preferencesStore';

export function WidgetPicker() {
  const widgetDialog = usePreferencesStore(state => state.widgetDialog);
  return widgetDialog ? <WidgetDialog /> : null;
}
function WidgetDialog() {
  const { widgets, openWidgets, saveWidgets } = usePreferencesStore();
  const [draft, setDraft] = useState(widgets);
  const [error, setError] = useState('');
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const element = dialog.current;
    element?.showModal();
    return () => element?.close();
  }, []);
  return <dialog ref={dialog} onCancel={() => openWidgets(false)} aria-labelledby="widget-title" className="m-auto w-[min(95vw,32rem)] rounded-xl p-6 bg-white dark:bg-gray-900 dark:text-white backdrop:bg-black/50">
    <h2 id="widget-title" className="text-xl font-bold">Personnaliser les widgets</h2>
    <p className="my-3">Choisissez les widgets à afficher sur votre tableau de bord.</p>
    <div className="space-y-3">{WIDGETS.map(widget => <label key={widget.id} className="flex gap-3 items-center">
      <input type="checkbox" checked={draft.includes(widget.id)} onChange={e => setDraft(e.target.checked ? [...draft, widget.id] : draft.filter(id => id !== widget.id))} />{widget.label}
    </label>)}</div>
    {error && <p role="alert" className="text-red-600 mt-3">{error}</p>}
    <div className="flex justify-end gap-3 mt-5"><button onClick={() => openWidgets(false)}>Annuler</button>
      <button className="accent-button rounded-lg px-4 py-2" onClick={() => {
        try { saveWidgets(draft); openWidgets(false); }
        catch { setError('Impossible d’enregistrer les widgets dans ce navigateur.'); }
      }}>Enregistrer</button></div>
  </dialog>;
}
