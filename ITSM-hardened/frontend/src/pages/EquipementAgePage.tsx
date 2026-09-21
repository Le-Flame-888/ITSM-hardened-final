import React, { useEffect, useState } from 'react';
import { getAssets } from '@/api/assets';
import type { Actif } from '@/types/index';
import { Hourglass, RefreshCw, AlertTriangle, ShieldAlert, CheckCircle, Upload, Download } from 'lucide-react';
import { useImportExcel, useExportEquipmentAgeExcel, useExportEquipmentAgePdf } from '@/hooks/useAssets';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export const EquipementAgePage: React.FC = () => {
  const [assets, setAssets] = useState<Actif[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  const importMutation = useImportExcel();
  const exportExcelMutation = useExportEquipmentAgeExcel();
  const exportPdfMutation = useExportEquipmentAgePdf();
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
      // Get a large page size to analyze equipment
      const data = await getAssets({ page_size: 1000 });
      setAssets(data.results);
    } catch (error) {
      console.error('Error fetching assets:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const calculateAge = (dateStr: string) => {
    if (!dateStr) return { years: 0, months: 0, totalMonths: 0, text: 'N/A' };
    const purchaseDate = new Date(dateStr);
    const today = new Date();
    
    let years = today.getFullYear() - purchaseDate.getFullYear();
    let months = today.getMonth() - purchaseDate.getMonth();
    
    if (months < 0) {
      years--;
      months += 12;
    }
    
    const totalMonths = years * 12 + months;
    const text = years > 0 
      ? `${years} an${years > 1 ? 's' : ''} ${months > 0 ? `et ${months} mois` : ''}`
      : `${months} mois`;
      
    return { years, months, totalMonths, text };
  };

  // Calculations
  const assetsWithAge = assets.map(asset => ({
    ...asset,
    age: calculateAge(asset.date_achat)
  }));

  const totalAgeMonths = assetsWithAge.reduce((sum, item) => sum + (item.age.totalMonths || 0), 0);
  const averageAgeMonths = assetsWithAge.length > 0 ? Math.round(totalAgeMonths / assetsWithAge.length) : 0;
  const averageAgeText = averageAgeMonths > 0
    ? `${Math.floor(averageAgeMonths / 12)} ans et ${averageAgeMonths % 12} mois`
    : 'N/A';

  const criticalRenewalCount = assetsWithAge.filter(item => item.age.years >= 5).length;
  const warningRenewalCount = assetsWithAge.filter(item => item.age.years >= 3 && item.age.years < 5).length;
  const goodCount = assetsWithAge.filter(item => item.age.years < 3).length;

  const chartData = [
    { name: '< 3 ans (Récent)', count: goodCount, fill: '#10B981' },
    { name: '3 - 5 ans (Moyen)', count: warningRenewalCount, fill: '#F59E0B' },
    { name: '>= 5 ans (Obsolète)', count: criticalRenewalCount, fill: '#EF4444' },
  ];

  const filteredAssets = assetsWithAge.filter(item => 
    item.marque.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.modele.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (item.numero_serie && item.numero_serie.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Âge des Équipements</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Analysez l'obsolescence et prévoyez le renouvellement du parc informatique.</p>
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

      {/* Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white dark:bg-gray-900 p-5 rounded-xl border border-gray-100 dark:border-gray-800 flex items-center space-x-4">
          <div className="h-12 w-12 rounded-lg bg-blue-500/10 flex items-center justify-center text-blue-500 shrink-0">
            <Hourglass size={24} />
          </div>
          <div>
            <p className="text-xs text-gray-400 font-semibold">Âge Moyen du Parc</p>
            <p className="text-lg font-bold text-gray-900 dark:text-white mt-0.5">{averageAgeText}</p>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-900 p-5 rounded-xl border border-gray-100 dark:border-gray-800 flex items-center space-x-4">
          <div className="h-12 w-12 rounded-lg bg-amber-500/10 flex items-center justify-center text-amber-500 shrink-0">
            <AlertTriangle size={24} />
          </div>
          <div>
            <p className="text-xs text-gray-400 font-semibold">À renouveler (3 - 5 ans)</p>
            <p className="text-lg font-bold text-gray-900 dark:text-white mt-0.5">{warningRenewalCount} équipement(s)</p>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-900 p-5 rounded-xl border border-gray-100 dark:border-gray-800 flex items-center space-x-4">
          <div className="h-12 w-12 rounded-lg bg-red-500/10 flex items-center justify-center text-red-500 shrink-0">
            <ShieldAlert size={24} />
          </div>
          <div>
            <p className="text-xs text-gray-400 font-semibold">Critique / Obsolète (&gt;= 5 ans)</p>
            <p className="text-lg font-bold text-gray-900 dark:text-white mt-0.5">{criticalRenewalCount} équipement(s)</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Chart Card */}
        <div className="lg:col-span-1 bg-white dark:bg-gray-900 p-5 rounded-xl border border-gray-100 dark:border-gray-800 flex flex-col justify-between">
          <div>
            <h2 className="text-base font-bold text-gray-900 dark:text-white">Distribution des âges</h2>
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">Répartition par niveau d'usure.</p>
          </div>
          <div className="h-48 mt-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" className="dark:stroke-gray-800" />
                <XAxis dataKey="name" tick={{ fontSize: 9 }} stroke="#94A3B8" />
                <YAxis tick={{ fontSize: 10 }} stroke="#94A3B8" />
                <Tooltip />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {chartData.map((entry, index) => (
                    <rect key={`rect-${index}`} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Assets List Table */}
        <div className="lg:col-span-2 bg-white dark:bg-gray-900 rounded-xl border border-gray-100 dark:border-gray-800 overflow-hidden flex flex-col">
          <div className="p-4 border-b border-gray-100 dark:border-gray-800 flex flex-col sm:flex-row gap-3 justify-between items-center">
            <input
              type="text"
              placeholder="Filtrer par marque, modèle, n° série..."
              className="form-input max-w-sm"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <span className="text-xs text-gray-500 font-semibold">
              {filteredAssets.length} actif(s) affiché(s)
            </span>
          </div>

          <div className="flex-1 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 font-semibold text-xs border-b border-gray-100 dark:border-gray-850 uppercase">
                <tr>
                  <th className="px-4 py-3">Actif</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Date d'achat</th>
                  <th className="px-4 py-3">Âge actuel</th>
                  <th className="px-4 py-3 text-right">Statut Obsolescence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                {loading ? (
                  <tr>
                    <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                      Chargement des données...
                    </td>
                  </tr>
                ) : filteredAssets.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-4 py-8 text-center text-gray-400">
                      Aucun actif trouvé.
                    </td>
                  </tr>
                ) : (
                  filteredAssets.map(item => {
                    const isObsolete = item.age.years >= 5;
                    const isMedium = item.age.years >= 3 && item.age.years < 5;
                    
                    return (
                      <tr key={item.id} className="hover:bg-gray-50/50 dark:hover:bg-gray-800/30 transition-colors">
                        <td className="px-4 py-3.5">
                          <p className="font-semibold text-gray-900 dark:text-white">{item.marque} {item.modele}</p>
                          <p className="text-[10px] text-gray-400 font-mono mt-0.5">S/N: {item.numero_serie}</p>
                        </td>
                        <td className="px-4 py-3.5 capitalize text-gray-600 dark:text-gray-300">{item.type}</td>
                        <td className="px-4 py-3.5 text-gray-600 dark:text-gray-300">
                          {item.date_achat ? new Date(item.date_achat).toLocaleDateString('fr-FR') : 'N/A'}
                        </td>
                        <td className="px-4 py-3.5 text-gray-800 dark:text-gray-200 font-medium">{item.age.text}</td>
                        <td className="px-4 py-3.5 text-right">
                          <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-semibold ${
                            isObsolete 
                              ? 'bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300'
                              : isMedium
                              ? 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
                              : 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                          }`}>
                            {isObsolete ? (
                              <><ShieldAlert size={10} /> Obsolète</>
                            ) : isMedium ? (
                              <><AlertTriangle size={10} /> Moyen</>
                            ) : (
                              <><CheckCircle size={10} /> Récent</>
                            )}
                          </span>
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

export default EquipementAgePage;
