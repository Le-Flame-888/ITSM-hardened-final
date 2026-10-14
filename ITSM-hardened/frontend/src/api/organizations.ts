import api from './axios';
import type { Direction } from '@/types/index';

export const getDirections = async () => {
  const response = await api.get<Direction[] | { results: Direction[]; next: string | null }>('directions/', { params: { page_size: 100 } });
  const data = response.data;
  if (Array.isArray(data)) return data;
  const directions = [...data.results];
  let next = data.next;
  while (next) {
    const page: { data: { results: Direction[]; next: string | null } } = await api.get(next);
    directions.push(...page.data.results);
    next = page.data.next;
  }
  return directions;
};

export const createDirection = async (data: Pick<Direction, 'nom' | 'responsable'>) =>
  (await api.post<Direction>('directions/', data)).data;
export const updateDirection = async (id: string, data: Pick<Direction, 'nom' | 'responsable'>) =>
  (await api.patch<Direction>(`directions/${id}/`, data)).data;
export const deleteDirection = async (id: string) => { await api.delete(`directions/${id}/`); };
