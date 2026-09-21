import { useQuery } from '@tanstack/react-query';
import { 
  getDashboardStats, 
  getParcParType, 
  getParcParDirection, 
  getExpirations 
} from '@/api/dashboard';

export const useDashboardStats = () => {
  return useQuery({
    queryKey: ['dashboard', 'stats'],
    queryFn: getDashboardStats,
  });
};

export const useParcParType = () => {
  return useQuery({
    queryKey: ['dashboard', 'parc-par-type'],
    queryFn: getParcParType,
  });
};

export const useParcParDirection = () => {
  return useQuery({
    queryKey: ['dashboard', 'parc-par-direction'],
    queryFn: getParcParDirection,
  });
};

export const useExpirations = () => {
  return useQuery({
    queryKey: ['dashboard', 'expirations'],
    queryFn: getExpirations,
  });
};
