import { usePreferencesStore } from '@/stores/preferencesStore';
import React from 'react';
import {
  useDashboardStats,
  useParcParType,
  useParcParDirection,
  useExpirations
} from '@/hooks/useDashboard';
import { useAssets } from '@/hooks/useAssets';
import { motion } from 'framer-motion';
import {
  Laptop,
  Package,
  AlertTriangle,
  UserCheck,
  Archive,
  ShieldCheck,
  TrendingUp,
  Key,
  Funnel,
  Download
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { KpiCard } from '@/components/common/KpiCard';
import { DonutChart } from '@/components/charts/DonutChart';
import { exportExcel } from '@/api/assets';
import { toast } from 'sonner';

const COLORS = ['var(--accent)', '#FF6B35', '#22C55E', '#EF4444', '#9CA3AF', '#6B7280'];

const DashboardPage: React.FC = () => {
  const { widgets, openWidgets } = usePreferencesStore();
  const kpiIds = ['total', 'stock', 'assigned', 'faulty', 'reformed', 'warranty'];
  const { data: stats, isLoading: statsLoading } = useDashboardStats();
  const { data: typeData } = useParcParType();
  const { data: directionData } = useParcParDirection();
  const [activeTab, setActiveTab] = React.useState<'overview' | 'my-assets' | 'expiring' | 'reports'>('overview');

  const { data: myAssets, isLoading: myAssetsLoading } = useAssets({ statut: 'attribue', page_size: 5 });
  const { data: expirations, isLoading: expirationsLoading } = useExpirations();
  const { data: reformeAssets, isLoading: reformeLoading } = useAssets({ statut: 'reforme', page_size: 5 });

  const handleExport = async () => {
    try {
      const blob = await exportExcel();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `inventaire_actifs_${new Date().toISOString().split('T')[0]}.xlsx`;
      document.body.appendChild(link);
      link.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(link);
      toast.success('Export Excel réussi');
    } catch (err) {
      console.error('Export error:', err);
      toast.error("Erreur lors de l'export");
    }
  };

  const kpis = [
    { 
      label: 'Total Actifs', 
      value: stats?.kpis.total_assets || 0, 
      icon: Laptop, 
      color: 'text-orange-600',
      bg: 'bg-orange-50',
      trend: '+4%',
      up: true
    },
    { 
      label: 'En Stock', 
      value: stats?.kpis.in_stock || 0, 
      icon: Package, 
      color: 'text-blue-600',
      bg: 'bg-blue-50',
      trend: '-2%',
      up: false
    },
    { 
      label: 'Attribués', 
      value: stats?.kpis.assigned || 0, 
      icon: UserCheck, 
      color: 'text-green-600',
      bg: 'bg-green-50',
      trend: '+12%',
      up: true
    },
    { 
      label: 'En Panne', 
      value: stats?.kpis.faulty || 0, 
      icon: AlertTriangle, 
      color: 'text-red-600',
      bg: 'bg-red-50',
      trend: '+1',
      up: true
    },
    { 
      label: 'Réformés', 
      value: stats?.kpis.reformed || 0, 
      icon: Archive, 
      color: 'text-gray-600',
      bg: 'bg-gray-100',
      trend: '0%',
      up: true
    },
    { 
      label: 'Garanties < 30j', 
      value: stats?.kpis.expiring_warranty || 0, 
      icon: ShieldCheck, 
      color: 'text-orange-500',
      bg: 'bg-orange-100',
      trend: 'Alerte',
      up: false
    },
  ];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="space-y-6"
    >
      <div className="flex flex-col space-y-1.5">
        <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Tableau de bord</h1>
        <p className="text-sm lg:text-base text-gray-600 dark:text-gray-400">Analytiques en temps réel du parc informatique du Ministère.</p>
      </div>
      
      {/* Tabs Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center gap-3 sm:gap-4">
        <div className="flex bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-1 shadow-sm overflow-x-auto w-full sm:w-auto">
          {[
            { id: 'overview', label: 'Vue d\'ensemble' },
            { id: 'my-assets', label: 'Mes actifs' },
            { id: 'expiring', label: 'Expirant bientôt' },
            { id: 'reports', label: 'Réforme' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={cn(
                "px-3 sm:px-4 py-2 rounded-md text-xs sm:text-sm font-medium transition-all whitespace-nowrap",
                activeTab === tab.id 
                  ? "bg-gray-900 text-white dark:bg-gray-800" 
                  : "text-gray-500 hover:text-gray-900 hover:bg-gray-50 dark:text-gray-400 dark:hover:text-white dark:hover:bg-gray-800/50"
              )}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2 w-full sm:w-auto">
          <button onClick={() => openWidgets(true)} className="flex items-center gap-2 px-3 sm:px-4 py-2 border border-dashed border-gray-300 dark:border-gray-700 rounded-lg text-xs sm:text-sm font-medium text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800 transition-all">
            <Key size={14} />
            <span className="hidden sm:inline">Ajouter Widget</span>
            <span className="sm:hidden">Ajouter</span>
          </button>
        </div>
        <div className="flex-1 hidden sm:block" />
        <div className="flex items-center gap-2 w-full sm:w-auto justify-end">
          <button className="hidden sm:flex items-center gap-2 px-4 py-2 border border-gray-200 dark:border-gray-700 rounded-lg text-sm font-medium text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800 transition-all">
            <Funnel size={14} />
            <span>Filtrer</span>
          </button>
          <button onClick={handleExport} className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-gray-900 dark:bg-white text-white dark:text-gray-900 rounded-lg text-xs sm:text-sm font-semibold hover:bg-gray-800 dark:hover:bg-gray-100 transition-all cursor-pointer">
            <Download size={14} />
            <span>Exporter</span>
          </button>
        </div>
      </div>

      {/* Overview Tab Content */}
      {activeTab === 'overview' && (
        <div>
          {widgets.length === 0 && <p className="p-5 text-gray-600 dark:text-gray-300">Aucun widget sélectionné. Utilisez « Ajouter Widget » pour personnaliser votre tableau de bord.</p>}
          {/* KPI Bento Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {kpis.filter((_, index) => widgets.includes(kpiIds[index])).map((kpi, i) => (
              <KpiCard
                key={kpi.label}
                label={kpi.label}
                value={kpi.value}
                icon={kpi.icon}
                trend={kpi.trend}
                up={kpi.up}
                delay={i * 0.1}
                loading={statsLoading}
              />
            ))}
          </div>

      
        

        {/* Analytics Bar Chart */}
        {widgets.includes('acquisitions') && <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4, delay: 0.3, ease: "easeOut" }}
          className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-4 lg:p-5 border border-gray-100 dark:border-gray-800"
        >
          <div className="flex items-center justify-between mb-4">
            <span className="text-sm font-semibold text-gray-700 dark:text-gray-200">Acquisitions (12 derniers mois)</span>
            <div className="flex items-center gap-2">
              <button className="border border-gray-200 dark:border-gray-700 rounded-lg px-1.5 py-1 hover:bg-gray-50 dark:hover:bg-gray-800">
                <TrendingUp size={14} className="text-gray-500" />
              </button>
            </div>
          </div>
          <div className="relative h-[140px] sm:h-[160px] lg:h-[180px]">
            <div className="absolute left-0 top-0 bottom-0 flex flex-col justify-between pr-2 pb-5">
              <span className="text-[10px] text-gray-300 dark:text-gray-600">{Math.max(...(stats?.acquisitions_trend?.map(t => t.count) || [0]))}</span>
              <span className="text-[10px] text-gray-300 dark:text-gray-600">{Math.floor(Math.max(...(stats?.acquisitions_trend?.map(t => t.count) || [0])) * 0.75)}</span>
              <span className="text-[10px] text-gray-300 dark:text-gray-600">{Math.floor(Math.max(...(stats?.acquisitions_trend?.map(t => t.count) || [0])) * 0.5)}</span>
              <span className="text-[10px] text-gray-300 dark:text-gray-600">{Math.floor(Math.max(...(stats?.acquisitions_trend?.map(t => t.count) || [0])) * 0.25)}</span>
              <span className="text-[10px] text-gray-300 dark:text-gray-600">0</span>
            </div>
            <div className="ml-8 flex items-end gap-1.5 h-full pb-5">
              {(() => {
                // Generate all 12 months
                const months = [];
                const today = new Date();
                const trendMap = new Map(stats?.acquisitions_trend?.map(t => [t.month, t.count]) || []);

                for (let i = 11; i >= 0; i--) {
                  const date = new Date(today.getFullYear(), today.getMonth() - i, 1);
                  // Format as YYYY-MM to match backend format
                  const year = date.getFullYear();
                  const month = String(date.getMonth() + 1).padStart(2, '0');
                  const monthKey = `${year}-${month}`;
                  const count = trendMap.get(monthKey) || 0;
                  // Use index as part of key to ensure uniqueness
                  months.push({
                    key: `${monthKey}-${i}`,
                    count,
                    monthName: date.toLocaleDateString('fr-FR', { month: 'short' })
                  });
                }

                const maxCount = Math.max(...months.map(m => m.count)) || 1;

                return months.map((item) => {
                  const height = (item.count / maxCount) * 120;
                  return (
                    <div key={item.key} className="flex-1 flex flex-col items-center gap-1">
                      <div
                        className="w-full rounded-t-lg transition-all cursor-pointer hover:opacity-80"
                        style={{
                          height: `${Math.max(height, item.count > 0 ? 4 : 2)}px`,
                          background: item.count > 0 ? 'var(--accent)' : (document.documentElement.classList.contains('dark') ? '#1F2937' : '#F3F4F6')
                        }}
                      />
                      <span className="text-[10px] text-gray-400 dark:text-gray-500 font-medium">{item.monthName}</span>
                    </div>
                  );
                });
              })()}
            </div>
          </div>
        </motion.div>}

          <div className={cn("grid grid-cols-1 gap-3", widgets.includes('directions') && widgets.includes('distribution') && "lg:grid-cols-[1fr_340px]")}>
            {/* Heatmap Card */}
            {widgets.includes('directions') && <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.4, ease: "easeOut" }}
              className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-4 lg:p-5 border border-gray-100 dark:border-gray-800"
            >
              <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-200 mb-1">Répartition par Direction</h3>
              <div className="flex items-center gap-2 text-xs text-gray-400 mb-4">
                <span>Nombre d'actifs par direction</span>
              </div>
              <div className="space-y-3">
                {directionData && directionData.length > 0 ? (
                  directionData.slice(0, 5).map((item) => {
                    const maxCount = Math.max(...directionData.map(d => d.count)) || 1;
                    const percentage = (item.count / maxCount) * 100;
                    const colors = ['#FFE8DF', '#FFD4C2', '#FF8C5A', '#FF6B35', '#FF4D00'];
                    const colorIdx = Math.floor((percentage / 100) * (colors.length - 1));
                    return (
                      <div key={item.direction} className="flex items-center gap-3">
                        <div className="w-24 text-[11px] text-gray-500 dark:text-gray-400 font-medium truncate" title={item.direction}>
                          {item.direction}
                        </div>
                        <div className="flex-1 h-8 rounded-lg bg-gray-100 dark:bg-gray-800 overflow-hidden">
                          <div
                            className="h-full rounded-lg transition-all"
                            style={{
                              width: `${percentage}%`,
                              backgroundColor: 'var(--accent)', opacity: 0.4 + colorIdx * 0.15
                            }}
                          />
                        </div>
                        <div className="w-12 text-xs font-bold text-gray-700 dark:text-gray-300 text-right">{item.count}</div>
                      </div>
                    );
                  })
                ) : (
                  <div className="text-center text-gray-400 text-xs py-8">
                    Aucune donnée disponible
                  </div>
                )}
              </div>
            </motion.div>}

            {/* Total Card with Pie Chart */}
            {widgets.includes('distribution') && <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.5, ease: "easeOut" }}
              className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-4 lg:p-5 border border-gray-100 dark:border-gray-800"
            >
              <div className="flex items-center gap-2 mb-1">
                <TrendingUp size={14} className="text-gray-300 dark:text-gray-600" />
                <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-200">Total Actifs</h3>
              </div>
              <div className="text-3xl font-extrabold tracking-tight mb-1 text-gray-900 dark:text-white">
                {stats?.kpis.total_assets || 0}
              </div>
              <div className="text-xs font-semibold text-green-600 mb-4">
                +12% vs mois dernier
              </div>
              <div className="flex items-center justify-between">
                <div className="flex flex-col gap-2.5">
                  {(typeData || []).slice(0, 4).map((item, index) => (
                    <div key={item.type} className="flex items-center gap-2">
                      <div className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: COLORS[index % COLORS.length] }} />
                      <div className="flex flex-col">
                        <span className="text-[11px] text-gray-500 dark:text-gray-400">{item.label}</span>
                        <span className="text-xs font-bold text-gray-900 dark:text-white">{item.count}</span>
                      </div>
                    </div>
                  ))}
                </div>
                <div className="w-24 h-24">
                  <DonutChart
                    data={(typeData || []).slice(0, 4).map((item, index) => ({
                      label: item.label,
                      value: item.count,
                      color: COLORS[index % COLORS.length]
                    }))}
                    totalValue={stats?.kpis.total_assets || 1}
                  />
                </div>
              </div>
            </motion.div>}
          </div>
        </div>
      )}

      {/* Tab Content */}
      {activeTab === 'my-assets' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-6 border border-gray-100 dark:border-gray-800"
        >
          <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-4">Mes Actifs</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">Les actifs qui vous sont attribués.</p>
          
          {myAssetsLoading ? (
            <div className="flex justify-center p-8">
              <div className="h-8 w-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
            </div>
          ) : myAssets?.results && myAssets.results.length > 0 ? (
            <div className="space-y-4">
              {myAssets.results.map((actif) => (
                <div key={actif.id} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-lg border border-gray-100 dark:border-gray-800">
                  <div className="flex items-center gap-4">
                    <div className="p-2 bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 rounded-lg">
                      <Laptop size={20} />
                    </div>
                    <div>
                      <h4 className="text-sm font-semibold text-gray-900 dark:text-white">{actif.marque} {actif.modele}</h4>
                      <p className="text-xs text-gray-500 dark:text-gray-400">S/N: {actif.numero_serie} • {actif.type_display}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="mt-4 p-8 text-center text-gray-400">
              <Package size={48} className="mx-auto mb-2 opacity-50" />
              <p>Aucun actif attribué</p>
            </div>
          )}
        </motion.div>
      )}

      {activeTab === 'expiring' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-6 border border-gray-100 dark:border-gray-800"
        >
          <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-4">Expirant Bientôt</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">Garanties et licences expirant dans les 30 jours.</p>
          
          {expirationsLoading ? (
            <div className="flex justify-center p-8">
              <div className="h-8 w-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
            </div>
          ) : (expirations?.garanties_expirees?.length || 0) > 0 || (expirations?.licences_expirees?.length || 0) > 0 ? (
            <div className="space-y-4">
              {expirations?.garanties_expirees?.map((garantie) => (
                <div key={garantie.id} className="flex items-center justify-between p-4 bg-orange-50 dark:bg-orange-900/10 rounded-lg border border-orange-100 dark:border-orange-900/30">
                  <div className="flex items-center gap-4">
                    <div className="p-2 bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400 rounded-lg">
                      <ShieldCheck size={20} />
                    </div>
                    <div>
                      <h4 className="text-sm font-semibold text-gray-900 dark:text-white">{garantie.marque} {garantie.modele}</h4>
                      <p className="text-xs text-orange-600 dark:text-orange-400">Garantie expire le {new Date(garantie.fin_garantie).toLocaleDateString()} ({garantie.jours_restants} jours)</p>
                    </div>
                  </div>
                </div>
              ))}
              {expirations?.licences_expirees?.map((licence) => (
                <div key={licence.id} className="flex items-center justify-between p-4 bg-orange-50 dark:bg-orange-900/10 rounded-lg border border-orange-100 dark:border-orange-900/30">
                  <div className="flex items-center gap-4">
                    <div className="p-2 bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400 rounded-lg">
                      <Key size={20} />
                    </div>
                    <div>
                      <h4 className="text-sm font-semibold text-gray-900 dark:text-white">{licence.nom_logiciel}</h4>
                      <p className="text-xs text-orange-600 dark:text-orange-400">Licence expire le {new Date(licence.date_expiration).toLocaleDateString()} ({licence.jours_restants} jours)</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="mt-4 p-8 text-center text-gray-400">
              <ShieldCheck size={48} className="mx-auto mb-2 opacity-50" />
              <p>Aucune garantie ou licence expirant bientôt</p>
            </div>
          )}
        </motion.div>
      )}

      {activeTab === 'reports' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-6 border border-gray-100 dark:border-gray-800"
        >
          <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-4">Actifs Réformés</h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">Liste des actifs mis en réforme.</p>
          
          {reformeLoading ? (
            <div className="flex justify-center p-8">
              <div className="h-8 w-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
            </div>
          ) : reformeAssets?.results && reformeAssets.results.length > 0 ? (
            <div className="space-y-4">
              {reformeAssets.results.map((actif) => (
                <div key={actif.id} className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800/50 rounded-lg border border-gray-100 dark:border-gray-800">
                  <div className="flex items-center gap-4">
                    <div className="p-2 bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-gray-300 rounded-lg">
                      <Archive size={20} />
                    </div>
                    <div>
                      <h4 className="text-sm font-semibold text-gray-900 dark:text-white">{actif.marque} {actif.modele}</h4>
                      <p className="text-xs text-gray-500 dark:text-gray-400">S/N: {actif.numero_serie} • Réformé</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="mt-4 p-8 text-center text-gray-400">
              <Archive size={48} className="mx-auto mb-2 opacity-50" />
              <p>Aucun actif réformé</p>
            </div>
          )}
        </motion.div>
      )}
    </motion.div>
  );
};

export default DashboardPage;
