import React, { useState } from 'react';
import { useAttributions, useCreateAttribution, useCloseAttribution } from '@/hooks/useAttributions';
import { useAssets } from '@/hooks/useAssets';
import { useUsers } from '@/hooks/useUsers';
import { UserCheck, Plus, X, Search, Calendar, CheckCircle2, Clock, AlertTriangle } from 'lucide-react';
import { cn } from '@/lib/utils';

const AttributionsPage: React.FC = () => {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState<'all' | 'active' | 'closed'>('all');

  const { data: attributions, isLoading, isError } = useAttributions();
  const createAttribution = useCreateAttribution();
  const closeAttribution = useCloseAttribution();

  // Form state
  const [formData, setFormData] = useState({
    actif: '',
    user: '',
    date_debut: new Date().toISOString().split('T')[0],
    notes: '',
  });

  // Data for dropdowns
  const { data: assetsData } = useAssets({ statut: 'en_stock' as any });
  const { data: users } = useUsers();

  const usersArray = Array.isArray(users) 
    ? users 
    : (users as any)?.results || [];

  const attributionsArray = Array.isArray(attributions) 
    ? attributions 
    : (attributions as any)?.results || [];

  const filteredAttributions = attributionsArray.filter((attr: any) => {
    const matchesSearch = searchTerm === '' ||
      attr.actif_detail?.marque?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      attr.actif_detail?.modele?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      attr.actif_detail?.numero_serie?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      attr.user_detail?.nom?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      attr.user_detail?.prenom?.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesFilter = filterStatus === 'all' ||
      (filterStatus === 'active' && !attr.date_fin) ||
      (filterStatus === 'closed' && !!attr.date_fin);

    return matchesSearch && matchesFilter;
  });

  const activeCount = attributionsArray.filter((a: any) => !a.date_fin).length;
  const closedCount = attributionsArray.filter((a: any) => !!a.date_fin).length;

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await createAttribution.mutateAsync(formData);
    setShowCreateModal(false);
    setFormData({ actif: '', user: '', date_debut: new Date().toISOString().split('T')[0], notes: '' });
  };

  const handleClose = async (id: string) => {
    if (window.confirm('Êtes-vous sûr de vouloir clôturer cette attribution ?')) {
      await closeAttribution.mutateAsync({ id, date_fin: new Date().toISOString().split('T')[0] });
    }
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' });
  };

  if (isError) {
    return (
      <div className="p-8 text-center bg-red-50 dark:bg-red-900/20 rounded-2xl border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400">
        <AlertTriangle size={32} className="mx-auto mb-2" />
        <p className="font-semibold">Erreur lors du chargement des attributions</p>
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
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-orange-500 to-amber-500 flex items-center justify-center shadow-lg shadow-orange-500/20">
              <UserCheck size={20} className="text-white" />
            </div>
            <div>
              <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Gestion des Attributions</h1>
              <p className="text-sm text-gray-500 dark:text-gray-400">Consultez et gérez les attributions d'équipements aux utilisateurs.</p>
            </div>
          </div>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="flex items-center justify-center space-x-2 bg-orange-500 hover:bg-orange-600 text-white px-4 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-sm hover:shadow-md"
        >
          <Plus size={18} />
          <span>Nouvelle Attribution</span>
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Total</p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white mt-1">{attributionsArray.length}</p>
            </div>
            <div className="h-10 w-10 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center">
              <UserCheck size={20} className="text-gray-600 dark:text-gray-400" />
            </div>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-green-100 dark:border-green-900 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-green-600 dark:text-green-400 uppercase tracking-wider">Actives</p>
              <p className="text-2xl font-bold text-green-700 dark:text-green-400 mt-1">{activeCount}</p>
            </div>
            <div className="h-10 w-10 rounded-lg bg-green-50 dark:bg-green-900/30 flex items-center justify-center">
              <CheckCircle2 size={20} className="text-green-600 dark:text-green-400" />
            </div>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">Clôturées</p>
              <p className="text-2xl font-bold text-gray-600 dark:text-gray-300 mt-1">{closedCount}</p>
            </div>
            <div className="h-10 w-10 rounded-lg bg-gray-100 dark:bg-gray-800 flex items-center justify-center">
              <Clock size={20} className="text-gray-500 dark:text-gray-400" />
            </div>
          </div>
        </div>
      </div>

      {/* Table Card */}
      <div className="bg-white dark:bg-gray-900 rounded-xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
        {/* Toolbar */}
        <div className="p-3 sm:p-4 border-b border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50 flex flex-col gap-3 sm:flex-row sm:gap-4 items-stretch sm:items-center justify-between">
          <div className="relative grow sm:max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
            <input
              type="text"
              placeholder="Rechercher par nom, équipement, N° série..."
              className="form-input pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <div className="flex items-center space-x-1 bg-gray-100 dark:bg-gray-800 rounded-lg p-0.5">
            {(['all', 'active', 'closed'] as const).map((status) => (
              <button
                key={status}
                onClick={() => setFilterStatus(status)}
                className={cn(
                  "px-3 py-1.5 rounded-md text-xs font-semibold transition-all",
                  filterStatus === status
                    ? "bg-white dark:bg-gray-700 text-gray-900 dark:text-white shadow-sm"
                    : "text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200"
                )}
              >
                {status === 'all' ? 'Toutes' : status === 'active' ? 'Actives' : 'Clôturées'}
              </button>
            ))}
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto min-h-[300px] relative">
          {isLoading && (
            <div className="absolute inset-0 bg-white/50 dark:bg-black/50 backdrop-blur-[1px] z-10 flex items-center justify-center">
              <div className="flex flex-col items-center space-y-2">
                <div className="h-8 w-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
                <span className="text-xs font-medium text-gray-500 dark:text-gray-400">Chargement...</span>
              </div>
            </div>
          )}

          <table className="w-full text-left text-xs sm:text-sm min-w-[700px]">
            <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 dark:text-gray-400 uppercase text-[10px] font-bold tracking-wider">
              <tr>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Équipement</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Attribué à</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Date début</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Date fin</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Statut</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-800">
              {filteredAttributions.map((attr: any) => (
                <tr key={attr.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <div className="flex flex-col">
                      <span className="font-semibold text-gray-900 dark:text-white">
                        {attr.actif_detail?.marque} {attr.actif_detail?.modele}
                      </span>
                      <span className="text-[10px] font-mono text-gray-500 dark:text-gray-400">
                        S/N: {attr.actif_detail?.numero_serie}
                      </span>
                    </div>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <div className="flex items-center space-x-2">
                      <div className="h-7 w-7 rounded-full bg-gradient-to-br from-blue-500 to-indigo-500 flex items-center justify-center text-white text-[10px] font-bold">
                        {attr.user_detail?.prenom?.[0]}{attr.user_detail?.nom?.[0]}
                      </div>
                      <div className="flex flex-col">
                        <span className="text-sm font-medium text-gray-900 dark:text-white">
                          {attr.user_detail?.prenom} {attr.user_detail?.nom}
                        </span>
                        <span className="text-[10px] text-gray-500 dark:text-gray-400">{attr.user_detail?.email}</span>
                      </div>
                    </div>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <div className="flex items-center space-x-1.5 text-gray-600 dark:text-gray-400">
                      <Calendar size={12} />
                      <span className="text-xs">{formatDate(attr.date_debut)}</span>
                    </div>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    {attr.date_fin ? (
                      <div className="flex items-center space-x-1.5 text-gray-500 dark:text-gray-400">
                        <Calendar size={12} />
                        <span className="text-xs">{formatDate(attr.date_fin)}</span>
                      </div>
                    ) : (
                      <span className="text-xs text-gray-400 dark:text-gray-500 italic">En cours</span>
                    )}
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <span className={cn(
                      "px-2.5 py-1 rounded-full text-[10px] font-bold",
                      !attr.date_fin
                        ? "bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400"
                        : "bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400"
                    )}>
                      {!attr.date_fin ? 'Active' : 'Clôturée'}
                    </span>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4 text-right">
                    {!attr.date_fin && (
                      <button
                        onClick={() => handleClose(attr.id)}
                        disabled={closeAttribution.isPending}
                        className="inline-flex items-center space-x-1 text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 font-semibold text-xs transition-colors disabled:opacity-50"
                      >
                        <X size={14} />
                        <span>Clôturer</span>
                      </button>
                    )}
                  </td>
                </tr>
              ))}

              {!isLoading && filteredAttributions.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-gray-500 dark:text-gray-400">
                    <div className="flex flex-col items-center space-y-2">
                      <UserCheck size={48} className="text-gray-300 dark:text-gray-600" />
                      <span className="font-semibold">Aucune attribution trouvée</span>
                      <span className="text-sm">Modifiez vos filtres ou créez une nouvelle attribution</span>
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
                <h2 className="text-lg font-bold text-gray-900 dark:text-white">Nouvelle Attribution</h2>
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
                >
                  <X size={20} className="text-gray-500 dark:text-gray-400" />
                </button>
              </div>
            </div>
            <form onSubmit={handleCreate} className="p-6 space-y-5">
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Équipement *</label>
                <select
                  required
                  className="form-input"
                  value={formData.actif}
                  onChange={(e) => setFormData(prev => ({ ...prev, actif: e.target.value }))}
                >
                  <option value="">Sélectionner un équipement disponible</option>
                  {assetsData?.results?.map(asset => (
                    <option key={asset.id} value={asset.id}>
                      {asset.marque} {asset.modele} — {asset.numero_serie}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Utilisateur *</label>
                <select
                  required
                  className="form-input"
                  value={formData.user}
                  onChange={(e) => setFormData(prev => ({ ...prev, user: e.target.value }))}
                >
                  <option value="">Sélectionner un utilisateur</option>
                  {usersArray.map((user: any) => (
                    <option key={user.id} value={user.id}>
                      {user.prenom} {user.nom} — {user.email}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Date de début *</label>
                <input
                  type="date"
                  required
                  className="form-input"
                  value={formData.date_debut}
                  onChange={(e) => setFormData(prev => ({ ...prev, date_debut: e.target.value }))}
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1.5">Notes</label>
                <textarea
                  rows={3}
                  className="form-input"
                  placeholder="Notes optionnelles sur cette attribution..."
                  value={formData.notes}
                  onChange={(e) => setFormData(prev => ({ ...prev, notes: e.target.value }))}
                />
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
                  disabled={createAttribution.isPending}
                  className="px-4 py-2 text-sm font-semibold text-white bg-orange-500 hover:bg-orange-600 rounded-lg transition-colors shadow-sm disabled:opacity-50"
                >
                  {createAttribution.isPending ? 'Création...' : 'Attribuer'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default AttributionsPage;
