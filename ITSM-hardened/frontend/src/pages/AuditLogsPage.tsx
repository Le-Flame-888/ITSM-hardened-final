import React, { useState, useMemo } from 'react';
import { useAuditLogs } from '@/hooks/useAudit';
import { History, Search, Download, Filter, AlertTriangle, ChevronDown, ChevronUp, User, Clock, FileText } from 'lucide-react';
import { cn } from '@/lib/utils';

const ACTION_COLORS: Record<string, { bg: string; text: string }> = {
  CREATE: { bg: 'bg-green-100 dark:bg-green-900/30', text: 'text-green-700 dark:text-green-400' },
  UPDATE: { bg: 'bg-blue-100 dark:bg-blue-900/30', text: 'text-blue-700 dark:text-blue-400' },
  DELETE: { bg: 'bg-red-100 dark:bg-red-900/30', text: 'text-red-700 dark:text-red-400' },
  LOGIN: { bg: 'bg-purple-100 dark:bg-purple-900/30', text: 'text-purple-700 dark:text-purple-400' },
  LOGOUT: { bg: 'bg-gray-100 dark:bg-gray-800', text: 'text-gray-600 dark:text-gray-400' },
  REFORM: { bg: 'bg-amber-100 dark:bg-amber-900/30', text: 'text-amber-700 dark:text-amber-400' },
  ASSIGN: { bg: 'bg-orange-100 dark:bg-orange-900/30', text: 'text-orange-700 dark:text-orange-400' },
  CLOSE: { bg: 'bg-teal-100 dark:bg-teal-900/30', text: 'text-teal-700 dark:text-teal-400' },
};

const AuditLogsPage: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [actionFilter, setActionFilter] = useState('');
  const [entityFilter, setEntityFilter] = useState('');
  const [expandedRow, setExpandedRow] = useState<string | null>(null);

  const { data: logs, isLoading, isError } = useAuditLogs();

  const logsArray = useMemo(() => {
    return Array.isArray(logs) ? logs : (logs as any)?.results || [];
  }, [logs]);

  const filteredLogs = useMemo(() => {
    return logsArray.filter((log: any) => {
      const matchesSearch = searchTerm === '' ||
        log.user_email?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        log.entity?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        log.entity_id?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        log.action?.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesAction = actionFilter === '' || log.action === actionFilter;
      const matchesEntity = entityFilter === '' || log.entity === entityFilter;
      return matchesSearch && matchesAction && matchesEntity;
    });
  }, [logsArray, searchTerm, actionFilter, entityFilter]);

  // Get unique values for filters
  const uniqueActions = useMemo(() => {
    return [...new Set(logsArray.map((l: any) => l.action))].sort() as string[];
  }, [logsArray]);

  const uniqueEntities = useMemo(() => {
    return [...new Set(logsArray.map((l: any) => l.entity))].sort() as string[];
  }, [logsArray]);

  const formatDateTime = (dateStr: string) => {
    const d = new Date(dateStr);
    return d.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' }) +
      ' à ' + d.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  };

  const handleExport = () => {
    if (!filteredLogs.length) return;
    const headers = ['Date', 'Utilisateur', 'Action', 'Entité', 'ID Entité', 'IP'];
    const csvContent = [
      headers.join(','),
      ...filteredLogs.map((log: any) => [
        log.created_at,
        log.user_email || '',
        log.action,
        log.entity,
        log.entity_id,
        log.ip_address || ''
      ].map(v => `"${v}"`).join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `audit_logs_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const renderJsonDiff = (label: string, data: Record<string, any> | undefined) => {
    if (!data || Object.keys(data).length === 0) return null;
    return (
      <div>
        <p className="text-[10px] font-bold uppercase tracking-wider text-gray-500 dark:text-gray-400 mb-1">{label}</p>
        <div className="bg-gray-900 dark:bg-black rounded-lg p-3 overflow-x-auto">
          <pre className="text-[11px] text-green-400 font-mono whitespace-pre-wrap">
            {JSON.stringify(data, null, 2)}
          </pre>
        </div>
      </div>
    );
  };

  if (isError) {
    return (
      <div className="p-8 text-center bg-red-50 dark:bg-red-900/20 rounded-2xl border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400">
        <AlertTriangle size={32} className="mx-auto mb-2" />
        <p className="font-semibold">Erreur lors du chargement des journaux d'audit</p>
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
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg shadow-emerald-500/20">
              <History size={20} className="text-white" />
            </div>
            <div>
              <h1 className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">Journal d'Audit</h1>
              <p className="text-sm text-gray-500 dark:text-gray-400">{logsArray.length} entrées enregistrées — Historique complet des actions du système.</p>
            </div>
          </div>
        </div>
        <button
          onClick={handleExport}
          disabled={filteredLogs.length === 0}
          className="flex items-center justify-center space-x-2 bg-gray-900 dark:bg-gray-700 text-white px-4 py-2.5 rounded-lg text-sm font-semibold hover:bg-gray-800 dark:hover:bg-gray-600 transition-colors shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Download size={16} />
          <span>Exporter CSV</span>
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-gray-900 rounded-xl shadow-sm border border-gray-100 dark:border-gray-800 overflow-hidden">
        <div className="p-3 sm:p-4 border-b border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50 flex flex-col gap-3 sm:flex-row sm:gap-4 items-stretch sm:items-center">
          <div className="relative grow sm:max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={16} />
            <input
              type="text"
              placeholder="Rechercher par utilisateur, entité, action..."
              className="form-input pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <div className="flex items-center space-x-2">
            <Filter size={16} className="text-gray-400 hidden sm:block" />
            <select
              className="form-input w-full sm:w-40"
              value={actionFilter}
              onChange={(e) => setActionFilter(e.target.value)}
            >
              <option value="">Toutes actions</option>
              {uniqueActions.map(action => (
                <option key={action} value={action}>{action}</option>
              ))}
            </select>
            <select
              className="form-input w-full sm:w-40"
              value={entityFilter}
              onChange={(e) => setEntityFilter(e.target.value)}
            >
              <option value="">Toutes entités</option>
              {uniqueEntities.map(entity => (
                <option key={entity} value={entity}>{entity}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto min-h-[300px] relative">
          {isLoading && (
            <div className="absolute inset-0 bg-white/50 dark:bg-black/50 backdrop-blur-[1px] z-10 flex items-center justify-center">
              <div className="flex flex-col items-center space-y-2">
                <div className="h-8 w-8 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin"></div>
                <span className="text-xs font-medium text-gray-500 dark:text-gray-400">Chargement...</span>
              </div>
            </div>
          )}

          <table className="w-full text-left text-xs sm:text-sm min-w-[800px]">
            <thead className="bg-gray-50 dark:bg-gray-800/50 text-gray-500 dark:text-gray-400 uppercase text-[10px] font-bold tracking-wider">
              <tr>
                <th className="px-4 sm:px-6 py-3 sm:py-4 w-8"></th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Date & Heure</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Utilisateur</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Action</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">Entité</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">ID</th>
                <th className="px-4 sm:px-6 py-3 sm:py-4">IP</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 dark:divide-gray-800">
              {filteredLogs.map((log: any) => {
                const actionColor = ACTION_COLORS[log.action] || ACTION_COLORS.UPDATE;
                const isExpanded = expandedRow === log.id;
                const hasDetails = log.old_state || log.new_state;

                return (
                  <React.Fragment key={log.id}>
                    <tr
                      className={cn(
                        "hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors",
                        hasDetails && "cursor-pointer",
                        isExpanded && "bg-gray-50 dark:bg-gray-800/50"
                      )}
                      onClick={() => hasDetails && setExpandedRow(isExpanded ? null : log.id)}
                    >
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        {hasDetails && (
                          isExpanded ? <ChevronUp size={14} className="text-gray-400" /> : <ChevronDown size={14} className="text-gray-400" />
                        )}
                      </td>
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        <div className="flex items-center space-x-1.5">
                          <Clock size={12} className="text-gray-400" />
                          <span className="text-xs text-gray-600 dark:text-gray-400 whitespace-nowrap">{formatDateTime(log.created_at)}</span>
                        </div>
                      </td>
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        <div className="flex items-center space-x-2">
                          <div className="h-6 w-6 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center">
                            <User size={10} className="text-gray-500 dark:text-gray-400" />
                          </div>
                          <span className="text-xs font-medium text-gray-700 dark:text-gray-300 truncate max-w-[150px]">
                            {log.user_email || 'Système'}
                          </span>
                        </div>
                      </td>
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        <span className={cn("px-2.5 py-1 rounded-full text-[10px] font-bold", actionColor.bg, actionColor.text)}>
                          {log.action}
                        </span>
                      </td>
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        <div className="flex items-center space-x-1.5">
                          <FileText size={12} className="text-gray-400" />
                          <span className="text-xs font-medium text-gray-700 dark:text-gray-300">{log.entity}</span>
                        </div>
                      </td>
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        <span className="font-mono text-[10px] bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-400">
                          {log.entity_id?.substring(0, 8)}...
                        </span>
                      </td>
                      <td className="px-4 sm:px-6 py-3 sm:py-4">
                        <span className="text-xs text-gray-500 dark:text-gray-400">{log.ip_address || '—'}</span>
                      </td>
                    </tr>

                    {/* Expanded Detail Row */}
                    {isExpanded && hasDetails && (
                      <tr>
                        <td colSpan={7} className="px-6 py-4 bg-gray-50 dark:bg-gray-800/50">
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-w-4xl">
                            {renderJsonDiff('État Précédent', log.old_state)}
                            {renderJsonDiff('Nouvel État', log.new_state)}
                          </div>
                          {log.user_agent && (
                            <p className="text-[10px] text-gray-400 mt-3 truncate">
                              User-Agent: {log.user_agent}
                            </p>
                          )}
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}

              {!isLoading && filteredLogs.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-gray-500 dark:text-gray-400">
                    <div className="flex flex-col items-center space-y-2">
                      <History size={48} className="text-gray-300 dark:text-gray-600" />
                      <span className="font-semibold">Aucune entrée d'audit trouvée</span>
                      <span className="text-sm">Modifiez vos filtres de recherche</span>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Footer */}
        {filteredLogs.length > 0 && (
          <div className="p-4 border-t border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/50">
            <span className="text-xs text-gray-500 dark:text-gray-400">
              Affichage de {filteredLogs.length} sur {logsArray.length} entrées
            </span>
          </div>
        )}
      </div>
    </div>
  );
};

export default AuditLogsPage;
