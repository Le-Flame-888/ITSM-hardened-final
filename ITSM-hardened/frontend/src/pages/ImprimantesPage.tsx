import React, { useEffect, useState } from 'react';
import { getAssets } from '@/api/assets';
import type { Actif } from '@/types/index';
import { Printer, RefreshCw, Plus, Search, Upload, Download } from 'lucide-react';
import { useImportExcel, useExportPrintersExcel, useExportPrintersPdf } from '@/hooks/useAssets';
import { useNavigate } from 'react-router-dom';

export const ImprimantesPage: React.FC = () => {
  const [printers, setPrinters] = useState<Actif[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const navigate = useNavigate();

  const importMutation = useImportExcel();
  const exportExcelMutation = useExportPrintersExcel();
  const exportPdfMutation = useExportPrintersPdf();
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

  const fetchPrinters = async () => {
    setLoading(true);
    try {
      const res = await getAssets({ type: 'imprimante', page_size: 1000 });
      setPrinters(res.results);
    } catch (error) {
      console.error('Error fetching printers:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPrinters();
  }, []);

  const filteredPrinters = printers.filter(item => {
    const matchesSearch = 
      item.marque.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.modele.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (item.numero_serie && item.numero_serie.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (item.localisation && item.localisation.toLowerCase().includes(searchTerm.toLowerCase()));
      
    const matchesStatus = statusFilter === '' || item.statut === statusFilter;
    
    return matchesSearch && matchesStatus;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Gestion des Imprimantes</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Gérez le parc d'imprimantes, de scanners et consommables associés.</p>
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
            onClick={() => navigate('/actifs/new?type=imprimante')}
            className="flex items-center gap-2 px-4 py-2 bg-orange-500 hover:bg-orange-600 text-white rounded-lg text-sm font-semibold transition-colors cursor-pointer hidden sm:flex"
          >
            <Plus size={16} />
            Ajouter
          </button>
          <button
            onClick={fetchPrinters}
            className="flex items-center gap-2 px-3 py-2 bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 rounded-lg text-sm hover:bg-gray-200 transition-colors"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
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
                placeholder="Rechercher une imprimante (marque, n° série, local)..."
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
                <option value="">Tous les statuts</option>
                <option value="en_stock">En Stock</option>
                <option value="attribue">Attribuée</option>
                <option value="en_panne">En Panne</option>
                <option value="en_reparation">En Réparation</option>
                <option value="hors_service">Hors service</option>
              </select>
            </div>
          </div>
          <span className="text-xs text-gray-500 font-semibold whitespace-nowrap">
            {filteredPrinters.length} imprimante(s) trouvée(s)
          </span>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 font-semibold text-xs border-b border-gray-100 dark:border-gray-850 uppercase">
              <tr>
                <th className="px-4 py-3">Modèle / Marque</th>
                <th className="px-4 py-3">N° Série</th>
                <th className="px-4 py-3">Localisation</th>
                <th className="px-4 py-3">Statut</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {loading ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                    Chargement des imprimantes...
                  </td>
                </tr>
              ) : filteredPrinters.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                    Aucune imprimante correspondante.
                  </td>
                </tr>
              ) : (
                filteredPrinters.map(printer => (
                  <tr key={printer.id} className="hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
                    <td className="px-4 py-3.5 flex items-center space-x-3">
                      <div className="h-9 w-9 rounded-lg bg-orange-500/10 flex items-center justify-center text-orange-500 shrink-0">
                        <Printer size={18} />
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900 dark:text-white">{printer.marque} {printer.modele}</p>
                        <p className="text-[10px] text-gray-400 font-mono mt-0.5">Inv: {printer.numero_inventaire || 'N/A'}</p>
                      </div>
                    </td>
                    <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300 font-mono text-xs">{printer.numero_serie}</td>
                    <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300">{printer.localisation || 'N/A'}</td>
                    <td className="px-4 py-3.5">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                        printer.statut === 'en_stock'
                          ? 'bg-orange-100 text-orange-850 dark:bg-orange-950 dark:text-orange-300'
                          : printer.statut === 'attribue'
                          ? 'bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-300'
                          : 'bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300'
                      }`}>
                        {printer.statut.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-right">
                      <button
                        onClick={() => navigate(`/actifs/${printer.id}/edit`)}
                        className="px-3 py-1 bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 rounded text-xs font-semibold transition-colors cursor-pointer"
                      >
                        Gérer / Modifier
                      </button>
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

export default ImprimantesPage;
