import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getLicences, getLicence, createLicence, updateLicence, deleteLicence, type GetLicencesParams } from '@/api/licences';
import type { Licence } from '@/types/index';
import { toast } from 'sonner';

export const useLicences = (params?: GetLicencesParams) => {
  return useQuery({
    queryKey: ['licences', params],
    queryFn: () => getLicences(params),
  });
};

export const useLicence = (id: string) => {
  return useQuery({
    queryKey: ['licence', id],
    queryFn: () => getLicence(id),
    enabled: !!id,
  });
};

export const useCreateLicence = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: Partial<Licence>) => createLicence(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['licences'] });
      toast.success('Licence créée avec succès');
    },
    onError: (error: any) => {
      const message = error.response?.data?.error || 'Erreur lors de la création';
      toast.error(message);
    }
  });
};

export const useUpdateLicence = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<Licence> }) => updateLicence(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['licences'] });
      queryClient.invalidateQueries({ queryKey: ['licence', variables.id] });
      toast.success('Licence mise à jour');
    },
    onError: (error: any) => {
      const message = error.response?.data?.error || 'Erreur lors de la mise à jour';
      toast.error(message);
    }
  });
};

export const useDeleteLicence = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: deleteLicence,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['licences'] });
      toast.success('Licence supprimée');
    },
    onError: () => {
      toast.error('Erreur lors de la suppression');
    }
  });
};
