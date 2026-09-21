import { useQuery } from '@tanstack/react-query';
import { getDirections } from '@/api/organizations';

export const useDirections = () => {
  return useQuery({
    queryKey: ['directions'],
    queryFn: getDirections,
  });
};
