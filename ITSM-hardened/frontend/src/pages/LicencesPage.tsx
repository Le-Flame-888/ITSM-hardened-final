import React, { useState, useMemo } from 'react';
import { useLicences, useCreateLicence, useDeleteLicence } from '@/hooks/useLicences';
import { useAssets } from '@/hooks/useAssets';
import { Key, Plus, X, Search, AlertTriangle, Trash2, Clock, ShieldAlert, CalendarClock } from 'lucide-react';
import { cn } from '@/lib/utils';

const LicencesPage: React.FC = () => {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const { data: licences, isLoading, isError } = useLicences();
  const createLicence = useCreateLicence();
  const deleteLicence = useDeleteLicence();
  const { data: assetsData } = useAssets();

  const [formData, setFormData] = useState({
    nom_logiciel: '',
    editeur: '',
    nb_postes: 1,
    date_expiration: '',
    cle_licence: '',
    actif: '',
  });

  const licencesArray = useMemo(() => {
    return Array.isArray(licences) ? licences : (licences as any)?.results || [];
  }, [licences]);

  const filteredLicences = useMemo(() => {
    return licencesArray.filter((lic: any) =>
      searchTerm === '' ||
      lic.nom_logiciel.toLowerCase().includes(searchTerm.toLowerCase()) ||
      lic.editeur.toLowerCase().includes(searchTerm.toLowerCase()) ||
      lic.cle_licence.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [licencesArray, searchTerm]);

  // Compute days remaining for each licence
  const getDaysRemaining = (dateStr: string) => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const expiry = new Date(dateStr);
    expiry.setHours(0, 0, 0, 0);
    return Math.ceil((expiry.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
  };

  // Count alerts
  const expiringCount = useMemo(() => {
    return licencesArray.filter((l: any) => {
      const days = getDaysRemaining(l.date_expiration);
      return days >= 0 && days <= 30;
    }).length;
  }, [licencesArray]);

  const expiredCount = useMemo(() => {
    return licencesArray.filter((l: any) => getDaysRemaining(l.date_expiration) < 0).length;
  }, [licencesArray]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const payload = { ...formData, nb_postes: Number(formData.nb_postes) };
    if (!payload.actif) delete (payload as any).actif;
    await createLicence.mutateAsync(payload);
    setShowCreateModal(false);
    setFormData({ nom_logiciel: '', editeur: '', nb_postes: 1, date_expiration: '', cle_licence: '', actif: '' });
  };

  const handleDelete = async (id: string) => {
    if (window.confirm('Supprimer cette licence ? Cette action est irréversible.')) {
      await deleteLicence.mutateAsync(id);
    }
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' });
  };

  if (isError) {
    return (
      <div className="p-8 text-center bg-red-50 dark:bg-red-900/20 rounded-2xl border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400">
        <AlertTriangle size={32} className="mx-auto mb-2" />
        <p className="font-semibold">Erreur lors du chargement des licences</p>
        <p className="text-sm">Vérifiez votre connexion au serveur.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-end gap-4">
        <div className="space-y-1.5">
          <div className="flex items-center space-x-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 flex items-center justify-center shadow-lg shadow-violet-500/20">
              <Key size={20} className="text-white" />
            </div>
            <div>
              <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Gestion des Licences</h1>
              <p className="text-sm text-gray-500 dark:text-gray-400">Consultez et gérez les licences logicielles du parc informatique.</p>
            </div>
          </div>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="flex items-center justify-center space-x-2 bg-violet-600 hover:bg-violet-700 text-white px-4 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-sm hover:shadow-md"
        >
          <Plus size={18} />
          <span>Nouvelle Licence</span>
        </button>
      </div>

      {/* Expiration Alert Banner */}
      {(expiringCount > 0 || expiredCount > 0) && (
        <div className={cn(
          "rounded-xl border p-4 flex items-start space-x-3",
          expiredCount > 0
            ? "bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800"
            : "bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800"
        )}>
          <ShieldAlert size={20} className={expiredCount > 0 ? "text-red-600 dark:text-red-400 mt-0.5" : "text-amber-600 dark:text-amber-400 mt-0.5"} />
          <div>
            <p className={cn("font-semibold text-sm", expiredCount > 0 ? "text-red-800 dark:text-red-400" : "text-amber-800 dark:text-amber-400")}>
              Attention — Licences nécessitant votre attention
            </p>
            <p className={cn("text-xs mt-0.5", expiredCount > 0 ? "text-red-600 dark:text-red-400" : "text-amber-600 dark:text-amber-400")}>
              {expiredCount > 0 && <span className="font-bold">{expiredCount} licence(s) expirée(s)</span>}
              {expiredCount > 0 && expiringCount > 0 && ' · '}
              {expiringCount > 0 && <span>{expiringCount} licence(s) expirant dans les 30 jours</span>}
            </p>
          </div>
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Total Licences</p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{licencesArray.length}</p>
            </div>
            <div className="h-10 w-10 rounded-lg bg-violet-50 dark:bg-violet-900/30 flex items-center justify-center">
              <Key size={20} className="text-violet-600 dark:text-violet-400" />
            </div>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-amber-100 dark:border-amber-900 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-amber-600 dark:text-amber-400 uppercase tracking-wider">Expirent bientôt</p>
              <p className="text-2xl font-bold text-amber-700 dark:text-amber-400 mt-1">{expiringCount}</p>
            </div>
            <div className="h-10 w-10 rounded-lg bg-amber-50 dark:bg-amber-900/30 flex items-center justify-center">
              <CalendarClock size={20} className="text-amber-600 dark:text-amber-400" />
            </div>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-red-100 dark:border-red-900 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-red-600 dark:text-red-400 uppercase tracking-wider">Expirées</p>
              <p className="text-2xl font-bold text-red-700 dark:text-red-400 mt-1">{expiredCount}</p>
            </div>
            <div className="h-10 w-10 rounded-lg bg-red-50 dark:bg-red-900/30 flex items-center justify-center">
              <AlertTriangle size={20} className="text-red-600 dark:text-red-400" />
            </div>
          </div>
        </div>
      </div>

      {/* Table Card */}
      <div className="bg-white dark:bg-gray-900 rounded-xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
        {/* Toolbar */}
        <div className="p-3 sm:p-4 border-b border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50">
          <div className="relative max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
            <input
              type="text"
              placeholder="Rechercher par logiciel, éditeur, clé..."
              className="form-input pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto min-h-[300px] relative">
          {isLoading && (
            <div className="absolute inset-0 bg-white/50 dark:bg-black/50 backdrop-blur-[1px] z-10 flex items-center justify-center">
              <div className="flex flex-col items-center space-y-2">
                <div className="h-8 w-8 border-4 border-violet-500 border-t-transparent rounded-full animate-spin"></div>
                <span className="text-xs font-medium text-gray-500 dark:text-gray-400">Chargement...</span>
              </div>
            </div>
          )}

          <table className="w-full text-left text-xs sm:text-sm min-w-[800px]">
            <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 dark:text-gray-400 uppercase text-[10px] font-bold tracking-wider">
              <tr>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Logiciel</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Éditeur</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Postes</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Clé de Licence</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Expiration</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Statut</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-800">
              {filteredLicences.map((lic: any) => {
                const daysRemaining = getDaysRemaining(lic.date_expiration);
                return (
                  <tr key={lic.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                    <td className="px-4 sm:px-6 py-3 sm:py-4">
                      <span className="font-semibold text-gray-900 dark:text-white">{lic.nom_logiciel}</span>
                    </td>
                    <td className="px-4 sm:px-6 py-3 sm:py-4 text-gray-600 dark:text-gray-400">{lic.editeur}</td>
                    <td className="px-4 sm:px-6 py-3 sm:py-4">
                      <span className="bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 px-2 py-0.5 rounded text-xs font-bold">
                        {lic.nb_postes}
                      </span>
                    </td>
                    <td className="px-4 sm:px-6 py-3 sm:py-4">
                      <span className="font-mono text-[10px] sm:text-xs bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-400">
                        {lic.cle_licence.substring(0, 8)}****
                      </span>
                    </td>
                    <td className="px-4 sm:px-6 py-3 sm:py-4">
                      <span className="text-xs text-gray-600 dark:text-gray-400">{formatDate(lic.date_expiration)}</span>
                    </td>
                    <td className="px-4 sm:px-6 py-3 sm:py-4">
                      {daysRemaining < 0 ? (
                        <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400 flex items-center w-fit space-x-1">
                          <AlertTriangle size={10} />
                          <span>Expirée</span>
                        </span>
                      ) : daysRemaining <= 30 ? (
                        <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400 flex items-center w-fit space-x-1">
                          <Clock size={10} />
                          <span>{daysRemaining}j restants</span>
                        </span>
                      ) : (
                        <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400">
                          Valide
                        </span>
                      )}
                    </td>
                    <td className="px-4 sm:px-6 py-3 sm:py-4 text-right">
                      <button
                        onClick={() => handleDelete(lic.id)}
                        disabled={deleteLicence.isPending}
                        className="inline-flex items-center space-x-1 text-red-500 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 font-semibold text-xs transition-colors disabled:opacity-50"
                      >
                        <Trash2 size={14} />
                        <span className="hidden sm:inline">Supprimer</span>
                      </button>
                    </td>
                  </tr>
                );
              })}

              {!isLoading && filteredLicences.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-gray-500 dark:text-gray-400">
                    <div className="flex flex-col items-center space-y-2">
                      <Key size={48} className="text-gray-300 dark:text-gray-600" />
                      <span className="font-semibold">Aucune licence trouvée</span>
                      <span className="text-sm">Ajoutez une licence logicielle à votre inventaire</span>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-gray-900 rounded-2xl shadow-2xl max-w-lg w-full max-h-[90vh] overflow-y-auto animate-in fade-in zoom-in-95 duration-200 border border-transparent dark:border-gray-800">
            <div className="p-6 border-b border-gray-200 dark:border-gray-800">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-bold text-gray-900 dark:text-white">Nouvelle Licence</h2>
                <button onClick={() => setShowCreateModal(false)} className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors">
                  <X size={20} className="text-gray-500 dark:text-gray-400" />
                </button>
              </div>
            </div>
            <form onSubmit={handleCreate} className="p-6 space-y-5">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Logiciel *</label>
                  <input
                    type="text"
                    required
                    className="form-input"
                    placeholder="Microsoft Office"
                    value={formData.nom_logiciel}
                    onChange={(e) => setFormData(prev => ({ ...prev, nom_logiciel: e.target.value }))}
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Éditeur *</label>
                  <input
                    type="text"
                    required
                    className="form-input"
                    placeholder="Microsoft"
                    value={formData.editeur}
                    onChange={(e) => setFormData(prev => ({ ...prev, editeur: e.target.value }))}
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Nombre de postes *</label>
                  <input
                    type="number"
                    required
                    min={1}
                    className="form-input"
                    value={formData.nb_postes}
                    onChange={(e) => setFormData(prev => ({ ...prev, nb_postes: parseInt(e.target.value) || 1 }))}
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Date d'expiration *</label>
                  <input
                    type="date"
                    required
                    className="form-input"
                    value={formData.date_expiration}
                    onChange={(e) => setFormData(prev => ({ ...prev, date_expiration: e.target.value }))}
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Clé de licence *</label>
                <input
                  type="text"
                  required
                  className="form-input font-mono"
                  placeholder="XXXXX-XXXXX-XXXXX-XXXXX"
                  value={formData.cle_licence}
                  onChange={(e) => setFormData(prev => ({ ...prev, cle_licence: e.target.value }))}
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Actif associé (optionnel)</label>
                <select
                  className="form-input"
                  value={formData.actif}
                  onChange={(e) => setFormData(prev => ({ ...prev, actif: e.target.value }))}
                >
                  <option value="">Aucun actif associé</option>
                  {assetsData?.results?.map(asset => (
                    <option key={asset.id} value={asset.id}>
                      {asset.marque} {asset.modele} — {asset.numero_serie}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex items-center justify-end space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 text-sm font-semibold text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  disabled={createLicence.isPending}
                  className="px-4 py-2 text-sm font-semibold text-white bg-violet-600 hover:bg-violet-700 rounded-lg transition-colors shadow-sm disabled:opacity-50"
                >
                  {createLicence.isPending ? 'Création...' : 'Enregistrer'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default LicencesPage;
