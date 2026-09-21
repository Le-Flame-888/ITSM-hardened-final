import React from 'react';
import { motion } from 'framer-motion';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { cn } from '@/lib/utils';

interface KpiCardProps {
  label: string;
  value: string | number;
  icon: React.ElementType;
  trend: string;
  up: boolean;
  color?: string;
  bg?: string;
  delay?: number;
  loading?: boolean;
}

export const KpiCard: React.FC<KpiCardProps> = ({
  label,
  value,
  icon: Icon,
  trend,
  up,
  delay = 0,
  loading = false
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay, ease: "easeOut" }}
      whileHover={{ y: -4, transition: { duration: 0.2 } }}
      className="bg-white dark:bg-gray-900 rounded-xl shadow-sm p-4 lg:p-5 flex flex-col cursor-pointer border border-gray-100 dark:border-gray-800"
    >
      <div className="flex justify-between items-start mb-3">
        <span className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide">{label}</span>
        <Icon size={16} className="text-gray-300 dark:text-gray-600" />
      </div>
      <div className="flex justify-between items-start mb-3">
        <p className="text-2xl lg:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">
          {loading ? "..." : value}
        </p>
        <div className="w-14 h-10">
          <svg viewBox="0 0 56 40" className="w-full h-full">
            <path
              d="M0 30 Q14 25 28 20 T56 10"
              fill="none"
              stroke={up ? "#22C55E" : "#EF4444"}
              strokeWidth="2"
            />
          </svg>
        </div>
      </div>
      <div className="flex items-center gap-1.5 text-xs text-gray-400 dark:text-gray-500 mb-3 pb-4">
        <span>vs mois dernier</span>
        <span className={cn(
          "font-semibold flex items-center gap-0.5",
          up ? "text-green-600" : "text-red-600"
        )}>
          {up ? <ArrowUpRight size={10} /> : <ArrowDownRight size={10} />}
          {trend}
        </span>
      </div>
      <div className="h-px bg-gray-100 dark:bg-gray-800 -mx-4 lg:-mx-5" />
      <button className="flex items-center justify-between pt-3 pb-1 text-xs font-medium text-gray-600 dark:text-gray-400 hover:text-orange-600 dark:hover:text-orange-500 transition-colors">
        <span>Voir détails</span>
        <span>→</span>
      </button>
    </motion.div>
  );
};
