import React from 'react';
import { UserCheck, Archive, History } from 'lucide-react';
import { cn } from '@/lib/utils';
import { format } from 'date-fns';
import { fr } from 'date-fns/locale';

interface LifecycleTimelineProps {
  attributions: any;
  asset: any;
  auditLogs?: any[];
}

export const LifecycleTimeline: React.FC<LifecycleTimelineProps> = ({ 
  attributions, 
  asset, 
  auditLogs 
}) => {
  const renderAttributions = () => {
    const attrs = Array.isArray(attributions?.results) 
      ? attributions.results 
      : Array.isArray(attributions) 
        ? attributions 
        : [];

    return attrs.map((attr: any) => (
      <div key={attr.id} className="relative">
        <div className={cn(
          "absolute -left-[45px] top-1 h-8 w-8 rounded-full border-4 border-white dark:border-gray-900 flex items-center justify-center text-white",
          attr.date_fin ? "bg-gray-400 dark:bg-gray-600" : "bg-green-500 shadow-lg shadow-green-500/20"
        )}>
          <UserCheck size={14} />
        </div>
        <div className="space-y-1">
          <div className="flex items-center justify-between">
            <p className="font-bold text-gray-900 dark:text-white">
              {attr.date_fin ? "Fin d'attribution" : "Attribution active"}
            </p>
            <span className="text-[10px] font-mono text-gray-500 dark:text-gray-400 uppercase">
              {attr.date_fin || attr.date_debut}
            </span>
          </div>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {attr.user_detail?.prenom} {attr.user_detail?.nom} ({attr.user_detail?.role.replace('_', ' ')})
          </p>
        </div>
      </div>
    ));
  };

  return (
    <div className="space-y-6 animate-fade-in py-2">
      <div className="relative border-l-2 border-gray-200 dark:border-gray-800 ml-3 space-y-8 pl-8">
        {/* Real Attribution Events */}
        {renderAttributions()}

        {/* Base Events */}
        <div className="relative">
          <div className="absolute -left-[45px] top-1 h-8 w-8 rounded-full border-4 border-white dark:border-gray-900 bg-blue-500 flex items-center justify-center text-white">
            <Archive size={14} />
          </div>
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <p className="font-bold text-gray-900 dark:text-white">Mise en inventaire</p>
              <span className="text-[10px] font-mono text-gray-500 dark:text-gray-400 uppercase">{asset?.date_achat}</span>
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400">Entrée initiale en stock</p>
          </div>
        </div>
      </div>

      {auditLogs && auditLogs.length > 0 && (
        <div className="mt-8 border-t border-gray-200 dark:border-gray-800 pt-6">
          <h4 className="text-xs font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest mb-4 flex items-center">
            <History size={12} className="mr-1" /> Traces d'audit système
          </h4>
          <div className="space-y-3">
            {auditLogs.slice(0, 8).map((log) => (
              <div key={log.id} className="text-xs flex justify-between p-2 hover:bg-gray-50 dark:hover:bg-gray-800/50 rounded transition-colors group">
                <div className="flex flex-col">
                  <span className="text-gray-900 dark:text-white font-bold">{log.action}</span>
                  <span className="text-gray-500 dark:text-gray-400 opacity-0 group-hover:opacity-100 transition-opacity">
                    par {log.user_email || 'Système'}
                  </span>
                </div>
                <span className="text-gray-500 dark:text-gray-400 italic">
                  {format(new Date(log.created_at), 'dd MMM HH:mm', { locale: fr })}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
