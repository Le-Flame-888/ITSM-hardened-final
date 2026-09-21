import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getAttributions, createAttribution, closeAttribution } from '@/api/attributions';
import { toast } from 'sonner';

export const useAttributions = (params?: { actif?: string; user?: string }) => {
  return useQuery({
    queryKey: ['attributions', params],
    queryFn: () => getAttributions(params),
  });
};

export const useCreateAttribution = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: createAttribution,
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['attributions'] });
      queryClient.invalidateQueries({ queryKey: ['assets'] });
      if (variables.actif) {
        queryClient.invalidateQueries({ queryKey: ['asset', variables.actif] });
      }
      toast.success('Attribution effectuée avec succès');
    },
    onError: (error: any) => {
      const message = error.response?.data?.error || error.response?.data?.actif || 'Erreur lors de l\'attribution';
      toast.error(message);
    }
  });
};

export const useCloseAttribution = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, date_fin }: { id: string; date_fin?: string }) => closeAttribution(id, date_fin),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['attributions'] });
      queryClient.invalidateQueries({ queryKey: ['assets'] });
      toast.success('Attribution clôturée');
    },
    onError: (error: any) => {
      const message = error.response?.data?.error || 'Erreur lors de la clôture';
      toast.error(message);
    }
  });
};
