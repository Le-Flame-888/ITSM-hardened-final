import api from './axios';
import type { Attribution } from '@/types/index';

export const getAttributions = async (params?: { actif?: string; user?: string }) => {
  const response = await api.get<Attribution[]>('attributions/', { params });
  return response.data;
};

export const createAttribution = async (data: Partial<Attribution>) => {
  const response = await api.post<Attribution>('attributions/', data);
  return response.data;
};

export const closeAttribution = async (id: string, date_fin?: string) => {
  const response = await api.post(`attributions/${id}/cloturer/`, { date_fin });
  return response.data;
};
