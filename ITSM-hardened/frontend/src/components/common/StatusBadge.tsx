import React from 'react';
import { cn } from '@/lib/utils';
import type { ActifStatut } from '@/types/index';

interface StatusBadgeProps {
  statut: ActifStatut | string;
  display?: string;
  className?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ statut, display, className }) => {
  const getDisplay = () => {
    if (display) return display;
    switch (statut) {
      case 'en_stock': return 'En stock';
      case 'attribue': return 'Attribué';
      case 'en_panne': return 'En panne';
      case 'en_reparation': return 'En réparation';
      case 'hors_service': return 'Hors service';
      case 'reforme': return 'Réformé';
      case 'perdu': return 'Perdu';
      case 'vole': return 'Volé';
      default: return statut;
    }
  };

  return (
    <span className={cn(
      "px-2 py-0.5 sm:px-2.5 sm:py-1 rounded-full text-[10px] font-bold",
      statut === 'en_stock' && "bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400",
      statut === 'attribue' && "bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400",
      statut === 'en_panne' && "bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400",
      statut === 'en_reparation' && "bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-400",
      statut === 'hors_service' && "bg-gray-200 dark:bg-gray-800 text-gray-700 dark:text-gray-300",
      statut === 'reforme' && "bg-gray-100 dark:bg-gray-800/80 text-gray-600 dark:text-gray-400",
      statut === 'perdu' && "bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400",
      statut === 'vole' && "bg-red-200 dark:bg-red-900/40 text-red-800 dark:text-red-400",
      className
    )}>
      {getDisplay()}
    </span>
  );
};
