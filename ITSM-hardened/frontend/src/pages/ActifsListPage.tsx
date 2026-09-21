import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAssets, useImportExcel, useExportPdf } from '@/hooks/useAssets';
import type { ActifType, ActifStatut } from '@/types/index';
import { Search, Filter, Plus, ChevronLeft, ChevronRight, Laptop, Eye, Download, Upload } from 'lucide-react';
import { AssetDetailPanel } from '@/components/assets/AssetDetailPanel';
import { StatusBadge } from '@/components/common/StatusBadge';
import { exportExcel } from '@/api/assets';

const ActifsListPage: React.FC = () => {
  const [selectedAssetId, setSelectedAssetId] = useState<string | null>(null);
  const [isPanelOpen, setIsPanelOpen] = useState(false);
  const [params, setParams] = useState({
    page: 1,
    search: '',
    type: '' as ActifType | '',
    statut: '' as ActifStatut | '',
  });

  const { data, isLoading, isError, error } = useAssets(params);
  const importMutation = useImportExcel();
  const pdfExportMutation = useExportPdf();
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const handleSearch = (e: React.ChangeEvent<HTMLInputElement>) => {
    setParams(prev => ({ ...prev, search: e.target.value, page: 1 }));
  };

  const handleTypeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setParams(prev => ({ ...prev, type: e.target.value as ActifType | '', page: 1 }));
  };

  const handleStatutChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setParams(prev => ({ ...prev, statut: e.target.value as ActifStatut | '', page: 1 }));
  };

  const handlePageChange = (newPage: number) => {
    setParams(prev => ({ ...prev, page: newPage }));
  };

  const handleExport = async () => {
    try {
      const blob = await exportExcel();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `actifs_export_${new Date().toISOString().split('T')[0]}.xlsx`;
      document.body.appendChild(link);
      link.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(link);
    } catch (err) {
      console.error('Export error:', err);
    }
  };

  const handleExportPdf = () => {
    pdfExportMutation.mutate(undefined);
  };

  const handleImportClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      importMutation.mutate(file);
      // Reset input so the same file can be selected again if needed
      e.target.value = '';
    }
  };

  const openDetails = (id: string) => {
    setSelectedAssetId(id);
    setIsPanelOpen(true);
  };

  const closeDetails = () => {
    setIsPanelOpen(false);
    // Delay clearing ID for smooth closing animation
    setTimeout(() => setSelectedAssetId(null), 300);
  };

  if (isError) {
    return (
      <div className="p-8 text-center bg-red-50 dark:bg-red-900/20 rounded-2xl border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400">
        <p className="font-semibold">Erreur lors du chargement des actifs</p>
        <p className="text-sm">{(error as any)?.message || 'Vérifiez votre connexion au serveur.'}</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-end gap-4">
        <div className="space-y-1.5">
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Gestion des Actifs</h1>
          <p className="text-sm lg:text-base text-gray-600 dark:text-gray-400">Consultez et gérez l'ensemble du parc informatique ({data?.count || 0} total).</p>
        </div>
        <Link to="/actifs/new" className="flex items-center justify-center space-x-2 bg-orange-500 hover:bg-orange-600 text-white px-4 py-2.5 rounded-lg text-sm font-semibold transition-all shadow-sm">
          <Plus size={18} />
          <span>Nouvel Actif</span>
        </Link>
      </div>
      
      <div className="bg-white dark:bg-gray-900 rounded-xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
        {/* Toolbar */}
        <div className="p-3 sm:p-4 border-b border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50 flex flex-col gap-3 sm:flex-row sm:gap-4 items-stretch sm:items-center justify-between">
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 w-full sm:w-auto">
            <div className="relative grow sm:max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
              <input 
                type="text" 
                placeholder="Rechercher par S/N, Marque, Modèle..." 
                className="form-input pl-10"
                value={params.search}
                onChange={handleSearch}
              />
            </div>
            <div className="flex items-center space-x-2">
              <Filter size={16} className="text-gray-400" />
              <select 
                className="form-input w-full sm:w-44"
                value={params.type}
                onChange={handleTypeChange}
              >
                <option value="">Tous les types</option>
                <option value="PC">Ordinateur</option>
                <option value="serveur">Serveur</option>
                <option value="imprimante">Imprimante</option>
                <option value="scanner">Scanner</option>
                <option value="routeur">Routeur</option>
                <option value="switch">Switch</option>
                <option value="autre">Autre</option>
              </select>
              <select 
                className="form-input w-full sm:w-44"
                value={params.statut}
                onChange={handleStatutChange}
              >
                <option value="">Tous les statuts</option>
                <option value="en_stock">En stock</option>
                <option value="attribue">Attribué</option>
                <option value="en_panne">En panne</option>
                <option value="en_reparation">En réparation</option>
                <option value="hors_service">Hors service</option>
                <option value="reforme">Réformé</option>
                <option value="perdu">Perdu</option>
                <option value="vole">Volé</option>
              </select>
            </div>
          </div>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              accept=".csv, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, application/vnd.ms-excel"
              onChange={handleFileChange}
            />
            <button
              onClick={handleImportClick}
              disabled={importMutation.isPending}
              className="flex items-center justify-center space-x-2 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 border border-gray-300 dark:border-gray-700 px-4 py-2 rounded-lg text-sm font-semibold hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors shadow-sm disabled:opacity-50 cursor-pointer"
            >
              <Upload size={16} />
              <span className="hidden sm:inline">{importMutation.isPending ? 'Import...' : 'Importer'}</span>
            </button>
            <button
              onClick={handleExport}
              disabled={!data?.results || data.results.length === 0}
              className="flex items-center justify-center space-x-2 bg-gray-900 dark:bg-gray-700 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-gray-800 dark:hover:bg-gray-600 transition-colors shadow-sm disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
            >
              <Download size={16} />
              <span className="hidden sm:inline">Excel</span>
              <span className="sm:hidden">Excel</span>
            </button>
            <button
              onClick={handleExportPdf}
              disabled={!data?.results || data.results.length === 0}
              className="flex items-center justify-center space-x-2 bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-red-700 transition-colors shadow-sm disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer"
            >
              <Download size={16} />
              <span className="hidden sm:inline">PDF</span>
              <span className="sm:hidden">PDF</span>
            </button>
          </div>
        
        {/* Table */}
        <div className="overflow-x-auto min-h-[400px] relative">
          {isLoading && (
            <div className="absolute inset-0 bg-white/50 dark:bg-black/50 backdrop-blur-[1px] z-10 flex items-center justify-center">
              <div className="flex flex-col items-center space-y-2">
                <div className="h-8 w-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
                <span className="text-xs font-medium text-gray-500 dark:text-gray-400">Chargement...</span>
              </div>
            </div>
          )}

          <table className="w-full text-left text-xs sm:text-sm min-w-[600px]">
            <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 dark:text-gray-400 uppercase text-[10px] font-bold tracking-wider">
              <tr>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Désignation</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">N° de Série</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Type</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Direction</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Statut</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-800">
              {data?.results.map((actif) => (
                <tr key={actif.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors group">
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <div className="flex flex-col">
                      <span className="font-semibold text-gray-900 dark:text-white text-xs sm:text-sm">{actif.marque} {actif.modele}</span>
                      <span className="text-[10px] text-gray-500 dark:text-gray-400 uppercase">{actif.localisation || 'Localisation non définie'}</span>
                    </div>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <span className="font-mono text-[10px] sm:text-xs bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded border border-gray-200 dark:border-gray-700">
                      {actif.numero_serie}
                    </span>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <div className="flex items-center space-x-2">
                      <Laptop size={14} className="text-gray-400 dark:text-gray-500" />
                      <span className="text-xs sm:text-sm dark:text-gray-300">{actif.type_display}</span>
                    </div>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <span className="font-medium text-xs sm:text-sm dark:text-gray-300">{actif.direction_detail?.nom}</span>
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4">
                    <StatusBadge statut={actif.statut} display={actif.statut_display} />
                  </td>
                  <td className="px-4 sm:px-6 py-3 sm:py-4 text-right">
                    <button 
                      onClick={() => openDetails(actif.id)}
                      className="inline-flex items-center space-x-1 text-orange-600 hover:text-orange-700 font-semibold transition-colors"
                    >
                      <Eye size={14} />
                      <span className="hidden sm:inline">Détails</span>
                      <span className="sm:hidden">Voir</span>
                    </button>
                  </td>
                </tr>
              ))}

              {!isLoading && data?.results.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-4 sm:px-6 py-8 sm:py-12 text-center text-gray-500 dark:text-gray-400">
                    <div className="flex flex-col items-center space-y-2">
                      <Laptop size={32} className="text-gray-300 dark:text-gray-600 sm:hidden" />
                      <Laptop size={48} className="text-gray-300 dark:text-gray-600 hidden sm:block" />
                      <span className="font-semibold text-sm sm:text-base dark:text-gray-300">Aucun actif trouvé</span>
                      <span className="text-xs sm:text-sm dark:text-gray-400">Essayez de modifier les filtres de recherche</span>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        
        {/* Pagination */}
        {data && data.count > 0 && (
          <div className="p-4 border-t border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50 flex flex-col sm:flex-row justify-between items-center gap-3">
            <span className="text-xs sm:text-sm text-gray-500 dark:text-gray-400">
              Affichage de {data.results.length} sur {data.count} actifs
            </span>
            <div className="flex items-center space-x-1">
              <button
                onClick={() => handlePageChange(params.page - 1)}
                disabled={!data.previous}
                className="p-1.5 rounded-md hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-30 disabled:hover:bg-transparent transition-colors"
              >
                <ChevronLeft size={16} />
              </button>
              <span className="px-3 text-sm font-medium dark:text-gray-300">Page {params.page}</span>
              <button
                onClick={() => handlePageChange(params.page + 1)}
                disabled={!data.next}
                className="p-1.5 rounded-md hover:bg-gray-200 dark:hover:bg-gray-700 disabled:opacity-30 disabled:hover:bg-transparent transition-colors"
              >
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
        )}
      </div>

      <AssetDetailPanel 
        assetId={selectedAssetId}
        isOpen={isPanelOpen}
        onClose={closeDetails}
      />
    </div>
  );
};

export default ActifsListPage;
