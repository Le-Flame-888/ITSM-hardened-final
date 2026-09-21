import React from 'react';
import { ActifForm } from '@/components/forms/ActifForm';
import { Link, useParams } from 'react-router-dom';
import { ChevronLeft } from 'lucide-react';
import { useAsset } from '@/hooks/useAssets';

const ActifFormPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { data: asset, isLoading } = useAsset(id || '');
  const isEdit = !!id;

  return (
    <div className="space-y-6 p-4 sm:p-6 lg:p-8">
      <div className="flex items-center space-x-4">
        <Link
          to="/actifs"
          className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-500 dark:text-gray-400 transition-colors"
          title="Retour à la liste"
        >
          <ChevronLeft size={20} />
        </Link>
        <div className="space-y-1">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white tracking-tight">
            {isEdit ? 'Modifier l\'Actif' : 'Nouvel Actif Informatique'}
          </h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {isEdit ? 'Modifiez les informations de l\'actif.' : 'Enregistrez un nouveau matériel dans l\'inventaire du Ministère.'}
          </p>
        </div>
      </div>

      <div className="py-4">
        {isLoading && isEdit ? (
          <div className="flex items-center justify-center py-12">
            <div className="h-8 w-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
          </div>
        ) : (
          <ActifForm
            initialData={asset || undefined}
            isEdit={isEdit}
            onSuccess={() => {
              window.location.href = '/actifs';
            }}
          />
        )}
      </div>
    </div>
  );
};

export default ActifFormPage;
