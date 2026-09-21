import React from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { AttributionSchema } from '@/lib/validators';
import { useUsers } from '@/hooks/useUsers';
import { useCreateAttribution } from '@/hooks/useAttributions';
import { UserCheck, Calendar, FileText, X, Check } from 'lucide-react';

interface AttributionFormProps {
  assetId: string;
  onSuccess: () => void;
  onCancel: () => void;
}

type AttributionFormValues = {
  actif: string;
  user: string;
  date_debut: string;
  notes?: string;
};

// Sanitize input to prevent XSS
const sanitizeInput = (input: string): string => {
  return input
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;');
};

export const AttributionForm: React.FC<AttributionFormProps> = ({
  assetId,
  onSuccess,
  onCancel
}) => {
  const { data: users, isLoading: usersLoading } = useUsers();
  const createAttribution = useCreateAttribution();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<AttributionFormValues>({
    resolver: zodResolver(AttributionSchema),
    defaultValues: {
      actif: assetId,
      date_debut: new Date().toISOString().split('T')[0],
    }
  });

  const onSubmit = (data: AttributionFormValues) => {
    // Sanitize notes field before submission
    const sanitizedData = {
      ...data,
      notes: data.notes ? sanitizeInput(data.notes) : undefined,
    };
    
    createAttribution.mutate(sanitizedData, {
      onSuccess: () => {
        onSuccess();
      },
    });
  };

  return (
    <div className="mockup-card dark:bg-gray-900 dark:border-gray-800 overflow-hidden animate-fade-in shadow-xl">
      <div className="bg-gray-50 dark:bg-gray-800/80 px-6 py-4 border-b border-gray-200 dark:border-gray-800 flex justify-between items-center">
        <div className="flex items-center space-x-2 text-gray-900 dark:text-white font-bold">
          <UserCheck size={18} />
          <span>Nouvelle Attribution</span>
        </div>
        <button onClick={onCancel} className="text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors">
          <X size={18} />
        </button>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-5 bg-white dark:bg-gray-900">
        <div className="space-y-2">
          <label className="text-xs font-bold text-gray-500 dark:text-gray-400 uppercase tracking-wider flex items-center">
            <UserCheck size={12} className="mr-1" /> Bénéficiaire
          </label>
          <select 
            {...register('user')} 
            className="form-input"
            disabled={usersLoading}
          >
            <option value="">Sélectionner un utilisateur...</option>
            {Array.isArray((users as any)?.results) ? (users as any).results.map((user: any) => (
              <option key={user.id} value={user.id}>
                {user.prenom} {user.nom} ({user.role.replace('_', ' ')})
              </option>
            )) : Array.isArray(users) ? users.map((user: any) => (
              <option key={user.id} value={user.id}>
                {user.prenom} {user.nom} ({user.role.replace('_', ' ')})
              </option>
            )) : null}
          </select>
          {errors.user && <p className="text-xs text-red-600 dark:text-red-400">{errors.user.message}</p>}
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold text-gray-500 dark:text-gray-400 uppercase tracking-wider flex items-center">
            <Calendar size={12} className="mr-1" /> Date de début
          </label>
          <input 
            type="date" 
            {...register('date_debut')} 
            className="form-input" 
          />
          {errors.date_debut && <p className="text-xs text-red-600 dark:text-red-400">{errors.date_debut.message}</p>}
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold text-gray-500 dark:text-gray-400 uppercase tracking-wider flex items-center">
            <FileText size={12} className="mr-1" /> Notes / Justification
          </label>
          <textarea 
            {...register('notes')} 
            placeholder="ex: Affectation suite à recrutement..."
            className="form-input resize-none h-24"
          />
          {errors.notes && <p className="text-xs text-red-600 dark:text-red-400">{errors.notes.message}</p>}
        </div>

        <div className="pt-2 flex space-x-3">
          <button
            type="button"
            onClick={onCancel}
            className="flex-1 px-4 py-2.5 text-sm font-semibold border border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
          >
            Annuler
          </button>
          <button
            type="submit"
            disabled={createAttribution.isPending}
            className="flex-1 flex items-center justify-center space-x-2 bg-orange-500 hover:bg-orange-600 text-white px-4 py-2.5 rounded-lg text-sm font-bold transition-all shadow-md active:scale-95 disabled:opacity-50"
          >
            {createAttribution.isPending ? (
              <div className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <Check size={18} />
            )}
            <span>Confirmer</span>
          </button>
        </div>
      </form>
    </div>
  );
};
