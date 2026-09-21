import api from './axios';
import type { Direction } from '@/types/index';

export const getDirections = async () => {
  const response = await api.get<Direction[]>('directions/');
  return response.data;
};
