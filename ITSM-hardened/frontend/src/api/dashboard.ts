import api from './axios';
import type { DashboardStats, ParcParType, ParcParDirection, ExpirationsResponse } from '@/types/index';

export const getDashboardStats = async () => {
  const response = await api.get<DashboardStats>('dashboard/stats/');
  return response.data;
};

export const getParcParType = async () => {
  const response = await api.get<ParcParType[]>('dashboard/parc-par-type/');
  return response.data;
};

export const getParcParDirection = async () => {
  const response = await api.get<ParcParDirection[]>('dashboard/parc-par-direction/');
  return response.data;
};

export const getExpirations = async () => {
  const response = await api.get<ExpirationsResponse>('dashboard/garanties-expiration/');
  return response.data;
};
