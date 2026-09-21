import React, { useEffect, useState } from 'react';
import { getAssets } from '@/api/assets';
import type { Actif } from '@/types/index';
import api from '@/api/axios';
import { RefreshCw, FileText, Upload, Download, Search, CheckCircle, AlertCircle } from 'lucide-react';
import { useImportExcel, useExportPVGarantieExcel, useExportPVGarantiePdf } from '@/hooks/useAssets';
import { toast } from 'sonner';

interface PieceJointe {
  id: string;
  nom_original: string;
  taille: number;
  actif: string;
  date_upload: string;
}

export const PVGarantiePage: React.FC = () => {
  const [assets, setAssets] = useState<Actif[]>([]);
  const [attachments, setAttachments] = useState<PieceJointe[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  
  // Upload states
  const [selectedAssetId, setSelectedAssetId] = useState('');
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  const importMutation = useImportExcel();
  const exportExcelMutation = useExportPVGarantieExcel();
  const exportPdfMutation = useExportPVGarantiePdf();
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
      const assetsRes = await getAssets({ page_size: 1000 });
      setAssets(assetsRes.results);

      // Fetch pieces jointes
      const attachmentsRes = await api.get<{ results: PieceJointe[] }>('pieces-jointes/?page_size=1000');
      setAttachments(attachmentsRes.data.results || []);
    } catch (error) {
      console.error('Error fetching warranties & PV:', error);
      setAttachments([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedAssetId || !uploadFile) {
      toast.error('Veuillez sélectionner un matériel et un fichier.');
      return;
    }

    setUploading(true);
    const formData = new FormData();
    formData.append('fichier', uploadFile);
    formData.append('actif', selectedAssetId);

    try {
      await api.post('pieces-jointes/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      toast.success('Document PV importé et associé avec succès !');
      setUploadFile(null);
      setSelectedAssetId('');
      fetchData();
    } catch (error) {
      console.error('Error uploading PV:', error);
      toast.error("Erreur lors de l'importation du PV.");
    } finally {
      setUploading(false);
    }
  };

  const calculateWarrantyStatus = (finGarantieStr: string) => {
    if (!finGarantieStr) return { status: 'none', text: 'N/A', class: 'text-gray-400' };
    const finGarantie = new Date(finGarantieStr);
    const today = new Date();
    
    if (finGarantie < today) {
      return { status: 'expired', text: 'Expirée', class: 'bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300' };
    }
    
    const diffTime = Math.abs(finGarantie.getTime() - today.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays <= 30) {
      return { status: 'warning', text: `Expire dans ${diffDays} j`, class: 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300' };
    }
    
    return { status: 'valid', text: 'Active', class: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300' };
  };

  const getAttachmentsForAsset = (assetId: string) => {
    if (!Array.isArray(attachments)) return [];
    return attachments.filter(a => a.actif === assetId);
  };

  const handleDownloadAttachment = async (file: PieceJointe) => {
    let objectUrl: string | null = null;
    try {
      // Attachments require the authenticated API client (JWT is sent via
      // the Authorization header, which a plain <a href> navigation would
      // not include) — same blob-download pattern used for PDF/Excel
      // exports elsewhere in this app. The backend enforces the same
      // per-direction authorization on this endpoint as on every other
      // asset endpoint, so a user cannot fetch a file outside their scope
      // by guessing/reusing its id.
      const response = await api.get(`pieces-jointes/${file.id}/download/`, {
        responseType: 'blob',
      });

      objectUrl = window.URL.createObjectURL(response.data);
      const link = document.createElement('a');
      link.href = objectUrl;
      // Strip any path separators/control characters from the stored name
      // before using it as the local save-as filename (defense in depth —
      // the backend already validates/sanitizes it on upload).
      link.download = (file.nom_original || 'document').replace(/[/\\?%*:|"<>\r\n]/g, '_');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err: any) {
      const status = err?.response?.status;
      if (status === 401) {
        toast.error('Session expirée. Veuillez vous reconnecter.');
      } else if (status === 403) {
        toast.error("Vous n'êtes pas autorisé à télécharger ce document.");
      } else if (status === 404) {
        toast.error('Document introuvable.');
      } else {
        console.error('Attachment download error:', err);
        toast.error('Impossible de télécharger le document.');
      }
    } finally {
      // Revoke after the click has been dispatched; deferred slightly so
      // the browser has started reading the blob before the URL is freed.
      if (objectUrl) {
        const urlToRevoke = objectUrl;
        setTimeout(() => window.URL.revokeObjectURL(urlToRevoke), 0);
      }
    }
  };

  const filteredAssets = assets.filter(item => 
    item.marque.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.modele.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (item.numero_serie && item.numero_serie.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Garanties & PV de Réception</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Associez les procès-verbaux (PV) aux matériels et suivez l'échéance des garanties.</p>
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
        {/* Upload Form */}
        <div className="lg:col-span-1 bg-white dark:bg-gray-900 p-5 rounded-xl border border-gray-100 dark:border-gray-800 flex flex-col justify-between">
          <form onSubmit={handleUploadSubmit} className="space-y-4">
            <div>
              <h2 className="text-base font-bold text-gray-900 dark:text-white flex items-center gap-1.5">
                <Upload size={18} className="text-orange-500" />
                Uploader un Document / PV
              </h2>
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                Joignez un procès-verbal de réception, d'installation, de décharge ou de garantie.
              </p>
            </div>

            <div className="space-y-3 pt-2">
              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1">
                  Matériel concerné
                </label>
                <select
                  className="form-input"
                  value={selectedAssetId}
                  onChange={(e) => setSelectedAssetId(e.target.value)}
                  disabled={loading}
                >
                  <option value="">-- Choisir un matériel --</option>
                  {assets.map(asset => (
                    <option key={asset.id} value={asset.id}>
                      {asset.marque} {asset.modele} ({asset.numero_serie})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 dark:text-gray-300 mb-1">
                  Fichier (PDF, Image, etc.)
                </label>
                <input
                  type="file"
                  className="form-input text-xs"
                  onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={uploading || !selectedAssetId || !uploadFile}
              className="w-full bg-orange-500 hover:bg-orange-600 disabled:bg-gray-350 text-white py-2 rounded-lg text-sm font-semibold transition-colors cursor-pointer"
            >
              {uploading ? 'Téléversement...' : 'Associer le Document'}
            </button>
          </form>
        </div>

        {/* Main List */}
        <div className="lg:col-span-2 bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 overflow-hidden flex flex-col">
          <div className="p-4 border-b border-gray-100 dark:border-gray-800 flex flex-col sm:flex-row gap-3 justify-between items-center">
            <div className="relative w-full max-w-sm">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={14} />
              <input
                type="text"
                placeholder="Rechercher par marque, modèle..."
                className="form-input pl-9"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            <span className="text-xs text-gray-500 font-semibold">
              {filteredAssets.length} actif(s) affiché(s)
            </span>
          </div>

          <div className="flex-1 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 font-semibold text-xs border-b border-gray-100 dark:border-gray-850 uppercase">
                <tr>
                  <th className="px-4 py-3">Équipement</th>
                  <th className="px-4 py-3">Fin Garantie</th>
                  <th className="px-4 py-3">État Garantie</th>
                  <th className="px-4 py-3 text-right">Documents PV</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {loading ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-gray-400">
                      Chargement des données...
                    </td>
                  </tr>
                ) : filteredAssets.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-gray-400">
                      Aucun équipement trouvé.
                    </td>
                  </tr>
                ) : (
                  filteredAssets.map(item => {
                    const warranty = calculateWarrantyStatus(item.fin_garantie);
                    const assetFiles = getAttachmentsForAsset(item.id);
                    
                    return (
                      <tr key={item.id} className="hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
                        <td className="px-4 py-3.5">
                          <p className="font-semibold text-gray-900 dark:text-white">{item.marque} {item.modele}</p>
                          <p className="text-[10px] text-gray-400 font-mono mt-0.5">S/N: {item.numero_serie}</p>
                        </td>
                        <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300">
                          {item.fin_garantie ? new Date(item.fin_garantie).toLocaleDateString('fr-FR') : 'N/A'}
                        </td>
                        <td className="px-4 py-3.5">
                          <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold ${warranty.class}`}>
                            {warranty.status === 'valid' && <CheckCircle size={10} />}
                            {warranty.status === 'warning' && <AlertCircle size={10} />}
                            {warranty.text}
                          </span>
                        </td>
                        <td className="px-4 py-3.5 text-right">
                          {assetFiles.length === 0 ? (
                            <span className="text-xs text-gray-450 italic">Aucun document</span>
                          ) : (
                            <div className="flex flex-col gap-1 items-end">
                              {assetFiles.map(file => (
                                <button
                                  key={file.id}
                                  type="button"
                                  onClick={() => handleDownloadAttachment(file)}
                                  className="inline-flex items-center gap-1 text-xs text-orange-600 hover:text-orange-700 dark:text-orange-400 dark:hover:text-orange-500 font-medium"
                                >
                                  <FileText size={12} />
                                  <span className="max-w-[120px] truncate">{file.nom_original}</span>
                                  <Download size={10} />
                                </button>
                              ))}
                            </div>
                          )}
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PVGarantiePage;
