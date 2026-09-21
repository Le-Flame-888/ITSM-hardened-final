import React, { useEffect, useState } from 'react';
import { getAssets } from '@/api/assets';
import type { Actif } from '@/types/index';
import { Archive, RefreshCw, Search, Upload, Download } from 'lucide-react';
import { useImportExcel, useExportArchiveExcel, useExportArchivePdf } from '@/hooks/useAssets';

export const ArchivePage: React.FC = () => {
  const [archivedAssets, setArchivedAssets] = useState<Actif[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const importMutation = useImportExcel();
  const exportExcelMutation = useExportArchiveExcel();
  const exportPdfMutation = useExportArchivePdf();
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const handleExportExcel = () => {
    exportExcelMutation.mutate(statusFilter || undefined);
  };

  const handleExportPdf = () => {
    exportPdfMutation.mutate(statusFilter || undefined);
  };

  const handleImportClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      importMutation.mutate(file);
      e.target.value = '';
    }
  };

  const fetchArchives = async () => {
    setLoading(true);
    try {
      const res = await getAssets({ page_size: 1000 });
      // Filter for inactive historical states
      const inactive = res.results.filter(item => 
        ['reforme', 'perdu', 'vole', 'hors_service'].includes(item.statut)
      );
      setArchivedAssets(inactive);
    } catch (error) {
      console.error('Error fetching archived assets:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchArchives();
  }, []);

  const filteredArchives = archivedAssets.filter(item => {
    const matchesSearch = 
      item.marque.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.modele.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (item.numero_serie && item.numero_serie.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (item.marche_bc && item.marche_bc.toLowerCase().includes(searchTerm.toLowerCase()));
      
    const matchesStatus = statusFilter === '' || item.statut === statusFilter;
    
    return matchesSearch && matchesStatus;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Archives du Parc</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Consultez l'historique complet des matériels réformés, perdus, volés ou hors service.</p>
        </div>
        <div className="flex gap-2">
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
            className="flex items-center gap-2 px-3 py-2 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 border border-gray-300 dark:border-gray-700 rounded-lg text-sm hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors shadow-sm disabled:opacity-50"
          >
            <Upload size={14} />
            <span className="hidden sm:inline">{importMutation.isPending ? 'Import...' : 'Importer'}</span>
          </button>
          <button
            onClick={handleExportExcel}
            disabled={exportExcelMutation.isPending}
            className="flex items-center gap-2 px-3 py-2 bg-gray-900 dark:bg-gray-700 text-white rounded-lg text-sm hover:bg-gray-800 dark:hover:bg-gray-600 transition-colors shadow-sm disabled:opacity-50"
          >
            <Download size={14} />
            <span className="hidden sm:inline">Excel</span>
          </button>
          <button
            onClick={handleExportPdf}
            disabled={exportPdfMutation.isPending}
            className="flex items-center gap-2 px-3 py-2 bg-red-600 text-white rounded-lg text-sm hover:bg-red-700 transition-colors shadow-sm disabled:opacity-50"
          >
            <Download size={14} />
            <span className="hidden sm:inline">PDF</span>
          </button>
          <button
            onClick={fetchArchives}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 rounded-lg text-sm hover:bg-gray-200 transition-colors"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
            <span className="hidden sm:inline">Actualiser</span>
          </button>
        </div>
      </div>

      {/* Main Table Card */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 overflow-hidden flex flex-col">
        {/* Filters */}
        <div className="p-4 border-b border-gray-100 dark:border-gray-800 flex flex-col sm:flex-row gap-4 justify-between items-center">
          <div className="flex flex-1 gap-2 w-full max-w-lg">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
              <input
                type="text"
                placeholder="Rechercher par marque, série, marché/BC..."
                className="form-input pl-9 w-full"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            <div className="relative">
              <select
                className="form-input pr-8"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              >
                <option value="">Tous les états archivés</option>
                <option value="reforme">Réformé</option>
                <option value="hors_service">Hors service</option>
                <option value="perdu">Perdu</option>
                <option value="vole">Volé</option>
              </select>
            </div>
          </div>
          <span className="text-xs text-gray-500 font-semibold whitespace-nowrap">
            {filteredArchives.length} élément(s) archivé(s)
          </span>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 font-semibold text-xs border-b border-gray-100 dark:border-gray-850 uppercase">
              <tr>
                <th className="px-4 py-3">Matériel</th>
                <th className="px-4 py-3">Numéro Série / Inv</th>
                <th className="px-4 py-3">Marché / BC</th>
                <th className="px-4 py-3">Date d'achat</th>
                <th className="px-4 py-3 text-right">État Historique</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {loading ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                    Chargement des archives...
                  </td>
                </tr>
              ) : filteredArchives.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                    Aucune archive correspondante.
                  </td>
                </tr>
              ) : (
                filteredArchives.map(item => (
                  <tr key={item.id} className="hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
                    <td className="px-4 py-3.5 flex items-center space-x-3">
                      <div className="h-9 w-9 rounded-lg bg-gray-500/10 flex items-center justify-center text-gray-500 shrink-0">
                        <Archive size={18} />
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900 dark:text-white">{item.marque} {item.modele}</p>
                        <p className="text-[10px] text-gray-400 capitalize">{item.type}</p>
                      </div>
                    </td>
                    <td className="px-4 py-3.5">
                      <p className="text-gray-900 dark:text-white font-mono text-xs">{item.numero_serie}</p>
                      <p className="text-[10px] text-gray-400 font-mono mt-0.5">Inv: {item.numero_inventaire || '-'}</p>
                    </td>
                    <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300">{item.marche_bc || 'N/A'}</td>
                    <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300">
                      {item.date_achat ? new Date(item.date_achat).toLocaleDateString('fr-FR') : 'N/A'}
                    </td>
                    <td className="px-4 py-3.5 text-right">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                        item.statut === 'reforme'
                          ? 'bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300'
                          : item.statut === 'hors_service'
                          ? 'bg-gray-150 text-gray-800 dark:bg-gray-800 dark:text-gray-300'
                          : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
                      }`}>
                        {item.statut === 'reforme' ? 'Réformé' : item.statut === 'hors_service' ? 'Hors Service' : item.statut === 'perdu' ? 'Perdu' : 'Volé'}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default ArchivePage;
