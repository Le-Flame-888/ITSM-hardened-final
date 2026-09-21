import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, Laptop, Key, FileText, Check, CheckCheck, Settings, X } from 'lucide-react';
import { useExpirations } from '@/hooks/useDashboard';
import { useNotifications, useMarkAsRead, useMarkAllAsRead, useUnreadCount, useNotificationPreferences, useUpdateNotificationPreferences } from '@/hooks/useNotifications';
import { getContratAlerts } from '@/api/advanced_assets';
import type { ContratAlert } from '@/api/advanced_assets';
import type { NotificationPreferences } from '@/api/notifications';

interface NotificationCenterProps {
  isOpen: boolean;
  onClose: () => void;
  onToggle: () => void;
}

export const NotificationCenter: React.FC<NotificationCenterProps> = ({ isOpen, onClose, onToggle }) => {
  const { data: expirations } = useExpirations();
  const { data: notifications } = useNotifications();
  const { data: unreadCount } = useUnreadCount();
  const { data: preferences } = useNotificationPreferences();
  const updatePreferences = useUpdateNotificationPreferences();
  const markAsRead = useMarkAsRead();
  const markAllAsRead = useMarkAllAsRead();
  const [contractAlerts, setContractAlerts] = useState<ContratAlert[]>([]);
  const [filter, setFilter] = useState<'all' | 'unread'>('all');
  const [showPreferences, setShowPreferences] = useState(false);

  useEffect(() => {
    const fetchContracts = async () => {
      try {
        const alerts = await getContratAlerts();
        setContractAlerts(alerts);
      } catch (err) {
        console.error('Error loading contract alerts:', err);
      }
    };
    fetchContracts();
  }, [isOpen]);

  const warranties = expirations?.garanties_expirees || [];
  const licences = expirations?.licences_expirees || [];
  
  const systemAlerts = contractAlerts.length + warranties.length + licences.length;
  const backendNotifications = notifications?.filter(n => 
    filter === 'unread' ? n.status === 'unread' : true
  ) || [];
  
  const totalAlerts = systemAlerts + (unreadCount?.count || 0);

  const handleMarkAsRead = (notificationId: string) => {
    markAsRead.mutate(notificationId);
  };

  const handleMarkAllAsRead = () => {
    markAllAsRead.mutate();
  };

  const handleTogglePreferences = () => {
    setShowPreferences(!showPreferences);
  };

  const handlePreferenceChange = (key: keyof NotificationPreferences, value: boolean) => {
    if (preferences) {
      updatePreferences.mutate({ ...preferences, [key]: value });
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'urgent':
        return <FileText size={16} className="text-red-500" />;
      case 'high':
        return <FileText size={16} className="text-orange-500" />;
      case 'medium':
        return <FileText size={16} className="text-blue-500" />;
      default:
        return <FileText size={16} className="text-gray-500" />;
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'urgent':
        return 'border-l-red-500';
      case 'high':
        return 'border-l-orange-500';
      case 'medium':
        return 'border-l-blue-500';
      default:
        return 'border-l-gray-500';
    }
  };

  return (
    <div className="relative">
      <button
        onClick={onToggle}
        className="h-9 w-9 rounded-lg border border-gray-200 dark:border-gray-700 flex items-center justify-center hover:bg-gray-50 dark:hover:bg-gray-800 hover:border-orange-300 dark:hover:border-orange-500 transition-all duration-200 relative"
      >
        <Bell size={16} className="text-gray-500 dark:text-gray-400 hover:text-orange-600 dark:hover:text-orange-400" />
        {totalAlerts > 0 && (
          <span className="absolute -top-1 -right-1 h-4 w-4 rounded-full bg-red-500 text-white text-[9px] font-bold flex items-center justify-center">
            {totalAlerts > 9 ? '9+' : totalAlerts}
          </span>
        )}
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: -10, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -10, scale: 0.95 }}
            transition={{ duration: 0.2, ease: "easeInOut" }}
            className="absolute right-0 left-auto sm:left-auto sm:right-0 mt-2 w-[calc(100vw-2rem)] sm:w-80 md:w-96 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl shadow-lg py-2 z-50 overflow-hidden"
          >
            <div className="px-4 py-3 border-b border-gray-100 dark:border-gray-800 flex items-center justify-between">
              <span className="font-bold text-sm text-gray-900 dark:text-white tracking-tight">Centre de Notifications</span>
              <div className="flex items-center gap-2">
                {unreadCount && unreadCount.count > 0 && (
                  <button
                    onClick={handleMarkAllAsRead}
                    disabled={markAllAsRead.isPending}
                    className="p-1 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors disabled:opacity-50"
                    title="Mark all as read"
                  >
                    <CheckCheck size={14} className="text-gray-600 dark:text-gray-400" />
                  </button>
                )}
                {totalAlerts > 0 && (
                  <span className="px-2 py-0.5 rounded-full bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400 text-[10px] font-bold">
                    {totalAlerts} alerte{totalAlerts > 1 ? 's' : ''}
                  </span>
                )}
              </div>
            </div>
            
            {/* Filter */}
            <div className="p-2 border-b border-gray-100 dark:border-gray-800 flex gap-2">
              <button
                onClick={() => setFilter('all')}
                className={`px-3 py-1 rounded-lg text-xs font-medium transition-colors ${
                  filter === 'all'
                    ? 'bg-orange-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                All
              </button>
              <button
                onClick={() => setFilter('unread')}
                className={`px-3 py-1 rounded-lg text-xs font-medium transition-colors ${
                  filter === 'unread'
                    ? 'bg-orange-500 text-white'
                    : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
              >
                Unread
              </button>
            </div>
            
            <div className="max-h-96 overflow-y-auto divide-y divide-gray-50 dark:divide-gray-800">
              {totalAlerts === 0 ? (
                <div className="px-4 py-8 text-center flex flex-col items-center justify-center">
                  <div className="h-12 w-12 rounded-full bg-gray-50 dark:bg-gray-800 flex items-center justify-center mb-2">
                    <Bell size={20} className="text-gray-300 dark:text-gray-600" />
                  </div>
                  <p className="text-sm font-medium text-gray-600 dark:text-gray-400">Aucune notification</p>
                  <p className="text-xs text-gray-400 dark:text-gray-500 mt-0.5">Vous êtes à jour !</p>
                </div>
              ) : (
                <div className="flex flex-col">
                  {/* Backend Notifications */}
                  {backendNotifications.map((notification) => (
                    <motion.div
                      key={notification.id}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className={`p-3 hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors border-l-4 ${getPriorityColor(notification.priority)} ${
                        notification.status === 'unread' ? 'bg-blue-50/50 dark:bg-blue-900/10' : ''
                      }`}>
                        <div className="flex items-start gap-3">
                          <div className="mt-0.5">{getPriorityIcon(notification.priority)}</div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-start justify-between gap-2">
                              <h4 className="font-semibold text-sm text-gray-900 dark:text-white">
                                {notification.title}
                              </h4>
                              {notification.status === 'unread' && (
                                <button
                                  onClick={() => handleMarkAsRead(notification.id)}
                                  disabled={markAsRead.isPending}
                                  className="shrink-0 p-1 hover:bg-gray-200 dark:hover:bg-gray-700 rounded transition-colors disabled:opacity-50"
                                >
                                  <Check size={12} className="text-gray-500" />
                                </button>
                              )}
                            </div>
                            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1 line-clamp-2">
                              {notification.message}
                            </p>
                            <p className="text-xs text-gray-400 mt-2">
                              {new Date(notification.created_at).toLocaleString('fr-FR', {
                                day: '2-digit',
                                month: 'short',
                                hour: '2-digit',
                                minute: '2-digit'
                              })}
                            </p>
                          </div>
                        </div>
                      </div>
                    </motion.div>
                  ))}

                  {/* Contract Alerts */}
                  {contractAlerts.map((contract) => (
                    <motion.div
                      key={`contract-${contract.id}`}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="flex items-start space-x-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors">
                        <div className="h-8 w-8 rounded-lg bg-red-105 dark:bg-red-950/40 text-red-650 dark:text-red-400 flex items-center justify-center shrink-0 mt-0.5">
                          <FileText size={16} />
                        </div>
                        <div className="flex flex-col">
                          <span className="text-sm font-semibold text-gray-900 dark:text-white leading-snug">
                            Contrat arrivant à terme !
                          </span>
                          <span className="text-xs text-gray-600 dark:text-gray-400 mt-0.5">
                            Contrat N° {contract.numero_contrat} ({contract.fournisseur_nom})
                          </span>
                          <span className="text-[10px] font-bold text-red-650 dark:text-red-400 mt-1">
                            Expire dans {contract.days_left} jour{contract.days_left > 1 ? 's' : ''} (le {new Date(contract.date_fin).toLocaleDateString('fr-FR')})
                          </span>
                        </div>
                      </div>
                    </motion.div>
                  ))}

                  {/* Warranties Alerts */}
                  {warranties.map((warranty) => (
                    <motion.div
                      key={`warranty-${warranty.id}`}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.15 }}
                    >
                      <Link
                        to={`/actifs?search=${warranty.numero_serie}`}
                        onClick={onClose}
                        className="flex items-start space-x-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
                      >
                        <div className="h-8 w-8 rounded-lg bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400 flex items-center justify-center shrink-0 mt-0.5">
                          <Laptop size={16} />
                        </div>
                        <div className="flex flex-col">
                          <span className="text-sm font-semibold text-gray-900 dark:text-white leading-snug">
                            Garantie expirant bientôt
                          </span>
                          <span className="text-xs text-gray-600 dark:text-gray-400 mt-0.5">
                            {warranty.marque} {warranty.modele} (S/N: {warranty.numero_serie})
                          </span>
                          <span className="text-[10px] font-bold text-orange-600 dark:text-orange-400 mt-1">
                            {warranty.jours_restants} jour{warranty.jours_restants > 1 ? 's' : ''} restant{warranty.jours_restants > 1 ? 's' : ''}
                          </span>
                        </div>
                      </Link>
                    </motion.div>
                  ))}

                  {/* License Alerts */}
                  {licences.map((licence) => (
                    <motion.div
                      key={`licence-${licence.id}`}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.15 }}
                    >
                      <Link
                        to={`/licences?search=${licence.cle_licence}`}
                        onClick={onClose}
                        className="flex items-start space-x-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
                      >
                        <div className="h-8 w-8 rounded-lg bg-violet-100 dark:bg-violet-900/30 text-violet-600 dark:text-violet-400 flex items-center justify-center shrink-0 mt-0.5">
                          <Key size={16} />
                        </div>
                        <div className="flex flex-col">
                          <span className="text-sm font-semibold text-gray-900 dark:text-white leading-snug">
                            Licence {licence.jours_restants < 0 ? 'expirée' : 'expirant bientôt'}
                          </span>
                          <span className="text-xs text-gray-600 dark:text-gray-400 mt-0.5">
                            {licence.nom_logiciel} par {licence.editeur}
                          </span>
                          <span className={`text-[10px] font-bold mt-1 ${licence.jours_restants < 0 ? 'text-red-600 dark:text-red-400' : 'text-orange-600 dark:text-orange-400'}`}>
                            {licence.jours_restants < 0 
                              ? `Expirée depuis ${Math.abs(licence.jours_restants)} jour${Math.abs(licence.jours_restants) > 1 ? 's' : ''}`
                              : `${licence.jours_restants} jour${licence.jours_restants > 1 ? 's' : ''} restant${licence.jours_restants > 1 ? 's' : ''}`
                            }
                          </span>
                        </div>
                      </Link>
                    </motion.div>
                  ))}
                </div>
              )}
            </div>
            <div className="p-2 bg-gray-50 dark:bg-gray-800/50 flex gap-2">
              <button 
                onClick={onClose}
                className="flex-1 py-1.5 text-xs font-semibold text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors"
              >
                Fermer
              </button>
              <button 
                onClick={handleTogglePreferences}
                className="flex items-center gap-1 px-3 py-1.5 text-xs font-semibold text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors"
              >
                <Settings size={12} />
                Préférences
              </button>
            </div>
            
            {/* Preferences Panel */}
            <AnimatePresence>
              {showPreferences && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="border-t border-gray-200 dark:border-gray-800 p-4 bg-white dark:bg-gray-900"
                >
                  <div className="flex items-center justify-between mb-4">
                    <h4 className="font-semibold text-sm text-gray-900 dark:text-white">Préférences de Notification</h4>
                    <button
                      onClick={() => setShowPreferences(false)}
                      className="p-1 hover:bg-gray-100 dark:hover:bg-gray-800 rounded transition-colors"
                    >
                      <X size={16} className="text-gray-500" />
                    </button>
                  </div>
                  
                  {preferences ? (
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Activer les emails</label>
                        <input
                          type="checkbox"
                          checked={preferences.email_enabled}
                          onChange={(e) => handlePreferenceChange('email_enabled', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Alertes contrats</label>
                        <input
                          type="checkbox"
                          checked={preferences.contract_alerts}
                          onChange={(e) => handlePreferenceChange('contract_alerts', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Expiration garanties</label>
                        <input
                          type="checkbox"
                          checked={preferences.warranty_expiration}
                          onChange={(e) => handlePreferenceChange('warranty_expiration', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Attributions d'équipement</label>
                        <input
                          type="checkbox"
                          checked={preferences.asset_assignments}
                          onChange={(e) => handlePreferenceChange('asset_assignments', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Réformes d'équipement</label>
                        <input
                          type="checkbox"
                          checked={preferences.asset_reforms}
                          onChange={(e) => handlePreferenceChange('asset_reforms', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Mises à jour système</label>
                        <input
                          type="checkbox"
                          checked={preferences.system_updates}
                          onChange={(e) => handlePreferenceChange('system_updates', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Rappels maintenance</label>
                        <input
                          type="checkbox"
                          checked={preferences.maintenance_reminders}
                          onChange={(e) => handlePreferenceChange('maintenance_reminders', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Résumé quotidien</label>
                        <input
                          type="checkbox"
                          checked={preferences.daily_digest}
                          onChange={(e) => handlePreferenceChange('daily_digest', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <label className="text-sm text-gray-700 dark:text-gray-300">Résumé hebdomadaire</label>
                        <input
                          type="checkbox"
                          checked={preferences.weekly_digest}
                          onChange={(e) => handlePreferenceChange('weekly_digest', e.target.checked)}
                          className="w-4 h-4 text-orange-500 rounded focus:ring-orange-500"
                        />
                      </div>
                    </div>
                  ) : (
                    <p className="text-sm text-gray-500">Chargement des préférences...</p>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
