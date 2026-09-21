import api from './axios';
import type { Licence } from '@/types/index';

export interface GetLicencesParams {
  page?: number;
  search?: string;
  ordering?: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export const getLicences = async (params?: GetLicencesParams) => {
  const response = await api.get<Licence[]>('licences/', { params });
  return response.data;
};

export const getLicence = async (id: string) => {
  const response = await api.get<Licence>(`licences/${id}/`);
  return response.data;
};

export const createLicence = async (data: Partial<Licence>) => {
  const response = await api.post<Licence>('licences/', data);
  return response.data;
};

export const updateLicence = async (id: string, data: Partial<Licence>) => {
  const response = await api.patch<Licence>(`licences/${id}/`, data);
  return response.data;
};

export const deleteLicence = async (id: string) => {
  await api.delete(`licences/${id}/`);
};
