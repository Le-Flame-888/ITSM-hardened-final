import React, { useEffect, useState } from 'react';
import { getAssets, reformAsset } from '@/api/assets';
import type { Actif } from '@/types/index';
import { ShieldAlert, RefreshCw, Search, Trash2, Upload, Download } from 'lucide-react';
import { useImportExcel, useExportReformeExcel, useExportReformePdf } from '@/hooks/useAssets';
import { toast } from 'sonner';

export const ReformePage: React.FC = () => {
  const [reformedAssets, setReformedAssets] = useState<Actif[]>([]);
  const [activeAssets, setActiveAssets] = useState<Actif[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  
  // States for the decommission form
  const [selectedAssetId, setSelectedAssetId] = useState('');
  const [reformNotes, setReformNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const importMutation = useImportExcel();
  const exportExcelMutation = useExportReformeExcel();
  const exportPdfMutation = useExportReformePdf();
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const handleExportExcel = () => {
    exportExcelMutation.mutate();
  };

  const handleExportPdf = () => {
    exportPdfMutation.mutate();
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

  const fetchData = async () => {
    setLoading(true);
    try {
      const reformedRes = await getAssets({ statut: 'reforme', page_size: 500 });
      setReformedAssets(reformedRes.results);

      // Fetch active stock items to permit decommissioning
      const stockRes = await getAssets({ statut: 'en_stock', page_size: 500 });
      setActiveAssets(stockRes.results);
    } catch (error) {
      console.error('Error fetching reform assets:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleReformSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedAssetId) {
      toast.error('Veuillez sélectionner un matériel à réformer');
      return;
    }
    setSubmitting(true);
    try {
      await reformAsset(selectedAssetId, reformNotes);
      toast.success("Matériel mis en réforme avec succès !");
      setSelectedAssetId('');
      setReformNotes('');
      fetchData();
    } catch (error: any) {
      console.error('Error reforming asset:', error);
      const errMsg = error.response?.data?.error || "Erreur lors de la mise en réforme";
      toast.error(errMsg);
    } finally {
      setSubmitting(false);
    }
  };

  const filteredReformed = reformedAssets.filter(item => 
    item.marque.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.modele.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (item.numero_serie && item.numero_serie.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Gestion des Réformes</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Déclarez les matériels hors service et consultez l'historique des réformes.</p>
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
            onClick={fetchData}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 rounded-lg text-sm hover:bg-gray-200 transition-colors"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
            <span className="hidden sm:inline">Actualiser</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Decommission Action Panel */}
        <div className="lg:col-span-1 bg-white dark:bg-gray-900 p-5 rounded-xl border border-gray-100 dark:border-gray-800 flex flex-col justify-between">
          <form onSubmit={handleReformSubmit} className="space-y-4">
            <div>
              <h2 className="text-base font-bold text-gray-900 dark:text-white flex items-center gap-1.5">
                <Trash2 size={18} className="text-red-500" />
                Mettre un matériel en réforme
              </h2>
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                Seuls les actifs actuellement "En stock" peuvent être réformés.
              </p>
            </div>

            <div className="space-y-3 pt-2">
              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1">
                  Sélectionner l'équipement
                </label>
                <select
                  className="form-input"
                  value={selectedAssetId}
                  onChange={(e) => setSelectedAssetId(e.target.value)}
                  disabled={loading}
                >
                  <option value="">-- Choisir un actif disponible --</option>
                  {activeAssets.map(asset => (
                    <option key={asset.id} value={asset.id}>
                      {asset.marque} {asset.modele} ({asset.numero_serie})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1">
                  Motif / Remarques de réforme
                </label>
                <textarea
                  className="form-input min-h-[80px]"
                  placeholder="Expliquez la raison (matériel obsolète, panne non réparable, etc.)..."
                  value={reformNotes}
                  onChange={(e) => setReformNotes(e.target.value)}
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting || !selectedAssetId}
              className="w-full bg-red-600 hover:bg-red-700 disabled:bg-gray-350 text-white py-2 rounded-lg text-sm font-semibold transition-colors cursor-pointer"
            >
              {submitting ? 'Traitement...' : 'Déclarer Réformé'}
            </button>
          </form>
        </div>

        {/* Reformed Assets Table */}
        <div className="lg:col-span-2 bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 overflow-hidden flex flex-col">
          <div className="p-4 border-b border-gray-100 dark:border-gray-800 flex flex-col sm:flex-row gap-3 justify-between items-center">
            <div className="relative w-full max-w-sm">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={14} />
              <input
                type="text"
                placeholder="Rechercher dans les réformes..."
                className="form-input pl-9"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            <span className="text-xs text-gray-500 font-semibold">
              {filteredReformed.length} équipement(s) réformé(s)
            </span>
          </div>

          <div className="flex-1 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 font-semibold text-xs border-b border-gray-100 dark:border-gray-850 uppercase">
                <tr>
                  <th className="px-4 py-3">Matériel</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Date d'achat</th>
                  <th className="px-4 py-3 text-right">État</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {loading ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-gray-400">
                      Chargement des données...
                    </td>
                  </tr>
                ) : filteredReformed.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-gray-400">
                      Aucun matériel réformé pour le moment.
                    </td>
                  </tr>
                ) : (
                  filteredReformed.map(item => (
                    <tr key={item.id} className="hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
                      <td className="px-4 py-3.5 flex items-center space-x-3">
                        <div className="h-8 w-8 rounded bg-red-100 text-red-600 flex items-center justify-center shrink-0">
                          <ShieldAlert size={16} />
                        </div>
                        <div>
                          <p className="font-semibold text-gray-900 dark:text-white">{item.marque} {item.modele}</p>
                          <p className="text-[10px] text-gray-400 font-mono mt-0.5">S/N: {item.numero_serie}</p>
                        </div>
                      </td>
                      <td className="px-4 py-3.5 capitalize text-gray-600 dark:text-gray-300">{item.type}</td>
                      <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300">
                        {item.date_achat ? new Date(item.date_achat).toLocaleDateString('fr-FR') : 'N/A'}
                      </td>
                      <td className="px-4 py-3.5 text-right">
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-semibold bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300">
                          Réformé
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
    </div>
  );
};

export default ReformePage;
