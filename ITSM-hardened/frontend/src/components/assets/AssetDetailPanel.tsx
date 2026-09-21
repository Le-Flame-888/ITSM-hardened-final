import React, { useState } from 'react';
import { Sheet } from '@/components/ui/Sheet';
import { useAsset, useReformAsset } from '@/hooks/useAssets';
import { useAuditLogs } from '@/hooks/useAudit';
import { useAttributions } from '@/hooks/useAttributions';
import { AttributionForm } from '@/components/forms/AttributionForm';
import {
  Laptop,
  History,
  Key,
  User as UserIcon,
  Calendar,
  MapPin,
  ShieldCheck,
  AlertTriangle,
  Edit,
  UserPlus,
  Info,
  Archive
} from 'lucide-react';
import { format } from 'date-fns';
import { fr } from 'date-fns/locale';
import { StatusBadge } from '@/components/common/StatusBadge';
import { LifecycleTimeline } from '@/components/common/LifecycleTimeline';
import { cn } from '@/lib/utils';
import { useNavigate } from 'react-router-dom';

interface AssetDetailPanelProps {
  assetId: string | null;
  isOpen: boolean;
  onClose: () => void;
}

export const AssetDetailPanel: React.FC<AssetDetailPanelProps> = ({
  assetId,
  isOpen,
  onClose
}) => {
  const [activeTab, setActiveTab] = useState<'details' | 'history' | 'licenses'>('details');
  const [isAssigning, setIsAssigning] = useState(false);
  const navigate = useNavigate();
  const { data: asset, isLoading } = useAsset(assetId as string);
  const { data: auditLogs } = useAuditLogs({ entity_id: assetId as string });
  const { data: attributions } = useAttributions({ actif: assetId as string });
  const reformMutation = useReformAsset();

  if (!assetId) return null;

  const currentAttribution = Array.isArray((attributions as any)?.results) 
    ? (attributions as any).results.find((a: any) => !a.date_fin)
    : Array.isArray(attributions)
      ? attributions.find((a: any) => !a.date_fin)
      : null;

  const handleReform = () => {
    if (window.confirm("Êtes-vous sûr de vouloir mettre cet actif en réforme ? Cette action est irréversible.")) {
      reformMutation.mutate({ id: assetId, notes: "Mise en réforme via le panneau de détails." });
    }
  };

  const handleEdit = () => {
    onClose();
    navigate(`/actifs/${assetId}/edit`);
  };

  return (
    <Sheet
      isOpen={isOpen}
      onClose={onClose}
      title={asset?.marque ? `${asset.marque} ${asset.modele}` : "Détails de l'actif"}
      description={asset?.numero_serie ? `S/N: ${asset.numero_serie}` : "Chargement..."}
      width="max-w-2xl"
      footer={
        <div className="flex space-x-3 justify-end">
          <button
            className="flex items-center space-x-2 px-4 py-2 text-sm font-semibold border border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
            onClick={handleEdit}
          >
            <Edit size={16} />
            <span>Modifier</span>
          </button>
          {asset?.statut !== 'reforme' && (
            <>
              <button 
                className="flex items-center space-x-2 px-4 py-2 text-sm font-semibold bg-orange-500 hover:bg-orange-600 text-white rounded-lg transition-colors shadow-sm"
                onClick={() => setIsAssigning(true)}
              >
                <UserPlus size={16} />
                <span>Attribuer</span>
              </button>
              <button 
                className="flex items-center space-x-2 px-4 py-2 text-sm font-semibold text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 border border-transparent hover:border-red-200 dark:hover:border-red-800 rounded-lg transition-colors"
                onClick={handleReform}
              >
                <Archive size={16} />
                <span>Réformer</span>
              </button>
            </>
          )}
        </div>
      }
    >
      {isLoading ? (
        <div className="flex flex-col items-center justify-center h-64 space-y-4">
          <div className="h-10 w-10 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
          <p className="text-gray-500 dark:text-gray-400 text-sm font-medium">Récupération des données...</p>
        </div>
      ) : asset ? (
        <div className="space-y-8 relative">

          {/* Attribution Form Overlay */}
          {isAssigning && (
            <div className="absolute inset-0 z-20 bg-white/95 dark:bg-gray-900/95 backdrop-blur-sm animate-fade-in -m-6 p-6">
              <AttributionForm
                assetId={assetId}
                onSuccess={() => setIsAssigning(false)}
                onCancel={() => setIsAssigning(false)}
              />
            </div>
          )}

          {/* Status Header Badge */}
          <div className="flex items-center justify-between bg-gray-50 dark:bg-gray-800/50 p-4 rounded-xl border border-gray-200 dark:border-gray-800">
            <div className="flex items-center space-x-3">
              <div className="h-12 w-12 rounded-lg bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-white flex items-center justify-center">
                <Laptop size={24} />
              </div>
              <div>
                <p className="text-xs font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">{asset.type_display}</p>
                <p className="font-bold text-gray-900 dark:text-white">{asset.marque} {asset.modele}</p>
              </div>
            </div>
            <StatusBadge statut={asset.statut} display={asset.statut_display} className="text-xs px-3 py-1" />
          </div>

          {/* Tabs */}
          <div className="flex border-b border-gray-200 dark:border-gray-800">
            {[
              { id: 'details', label: 'Détails', icon: Info },
              { id: 'history', label: 'Historique', icon: History },
              { id: 'licenses', label: 'Licences', icon: Key },
            ].map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={cn(
                    "flex items-center space-x-2 px-6 py-3 text-sm font-medium border-b-2 transition-all",
                    activeTab === tab.id 
                      ? "border-orange-500 text-orange-600 dark:text-orange-400 bg-orange-50 dark:bg-orange-900/10" 
                      : "border-transparent text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800/50"
                  )}
                >
                  <Icon size={16} />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>

          {/* Tab Content: Details */}
          {activeTab === 'details' && (
            <div className="space-y-6 animate-fade-in text-gray-900 dark:text-gray-100">
              <section className="grid grid-cols-2 gap-y-6 gap-x-12">
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Numéro de série</p>
                  <p className="font-mono text-sm font-semibold">{asset.numero_serie}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Numéro d'inventaire</p>
                  <p className="font-mono text-sm font-semibold">{asset.numero_inventaire || '---'}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Direction</p>
                  <p className="font-semibold">{asset.direction_detail?.nom}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Affectation 1 (Pôle)</p>
                  <p className="font-semibold">{asset.affectation_1 || '---'}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Entité</p>
                  <p className="font-semibold">{asset.entite || '---'}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Marché / BC</p>
                  <p className="font-semibold">{asset.marche_bc || '---'}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Origine / Fournisseur</p>
                  <p className="font-semibold">
                    {asset.origine || '---'} {asset.fournisseur_detail ? `(${asset.fournisseur_detail.nom})` : ''}
                  </p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">Direction</p>
                  <p className="font-semibold">{asset.direction_detail?.nom}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest flex items-center">
                    <Calendar size={10} className="mr-1" /> Date d'achat
                  </p>
                  <p className="font-semibold">{asset.date_achat}</p>
                </div>
                <div className="space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest flex items-center">
                    <ShieldCheck size={10} className="mr-1" /> Fin garantie
                  </p>
                  <p className="font-semibold">{asset.fin_garantie}</p>
                </div>
                <div className="col-span-2 space-y-1">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest flex items-center">
                    <MapPin size={10} className="mr-1" /> Localisation
                  </p>
                  <p className="font-semibold">{asset.localisation || 'Non définie'}</p>
                </div>
              </section>

              {asset.notes && (
                <section className="bg-gray-50 dark:bg-gray-800/50 p-4 rounded-xl border border-gray-200 dark:border-gray-800">
                  <p className="text-[10px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest mb-2">Notes</p>
                  <p className="text-sm leading-relaxed">{asset.notes}</p>
                </section>
              )}

              {/* Détenteur actuel card */}
              <div className="flex items-start space-x-3 p-4 bg-orange-50 dark:bg-orange-900/10 border border-orange-200 dark:border-orange-900/30 rounded-xl">
                <div className="p-2 rounded-lg bg-orange-100 dark:bg-orange-900/30 text-orange-600 dark:text-orange-400">
                  <UserIcon size={18} />
                </div>
                <div>
                  <p className="text-xs font-bold text-orange-600 dark:text-orange-400 uppercase">Détenteur actuel</p>
                  <p className="text-sm font-semibold">
                    {currentAttribution 
                      ? `${currentAttribution.user_detail?.prenom} ${currentAttribution.user_detail?.nom}`
                      : "Non attribué (En Stock)"
                    }
                  </p>
                  {currentAttribution && (
                     <p className="text-[10px] text-gray-500 dark:text-gray-400 mt-0.5">
                      Depuis le {format(new Date(currentAttribution.date_debut), 'dd MMMM yyyy', { locale: fr })}
                    </p>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Tab Content: History (Timeline) */}
          {activeTab === 'history' && (
            <LifecycleTimeline 
              attributions={attributions} 
              asset={asset} 
              auditLogs={auditLogs} 
            />
          )}

          {/* Tab Content: Licenses */}
          {activeTab === 'licenses' && (
            <div className="space-y-4 animate-fade-in">
              <div className="text-center py-12 text-gray-500 dark:text-gray-400 italic border border-dashed border-gray-200 dark:border-gray-800 rounded-xl">
                <AlertTriangle className="mx-auto mb-2 opacity-20" size={32} />
                <p>Aucune licence logicielle associée à cet actif.</p>
              </div>
              <button className="w-full py-3 border-2 border-dashed border-gray-200 dark:border-gray-800 rounded-xl text-sm font-medium text-gray-500 dark:text-gray-400 hover:text-orange-600 dark:hover:text-orange-400 hover:border-orange-300 dark:hover:border-orange-800 hover:bg-orange-50 dark:hover:bg-orange-900/10 transition-all">
                + Associer une licence
              </button>
            </div>
          )}
        </div>
      ) : (
        <div className="text-center py-12 text-gray-500 dark:text-gray-400 italic">
          Impossible de charger les détails de l'actif.
        </div>
      )}
    </Sheet>
  );
};
