import api from './axios';
import type { Actif, ActifType, ActifStatut } from '@/types/index';

export interface GetAssetsParams {
  page?: number;
  page_size?: number;
  search?: string;
  type?: ActifType | '';
  statut?: ActifStatut | '';
  direction?: string;
  ordering?: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export const getAssets = async (params?: GetAssetsParams) => {
  const response = await api.get<PaginatedResponse<Actif>>('actifs/', { params });
  return response.data;
};

export const getAsset = async (id: string) => {
  const response = await api.get<Actif>(`actifs/${id}/`);
  return response.data;
};

export const createAsset = async (data: Partial<Actif>) => {
  const response = await api.post<Actif>('actifs/', data);
  return response.data;
};

export const updateAsset = async (id: string, data: Partial<Actif>) => {
  const response = await api.patch<Actif>(`actifs/${id}/`, data);
  return response.data;
};

export const deleteAsset = async (id: string) => {
  await api.delete(`actifs/${id}/`);
};

export const reformAsset = async (id: string, notes: string) => {
  const response = await api.post(`actifs/${id}/reformer/`, { notes });
  return response.data;
};

export const importExcel = async (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('actifs/import_csv/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const exportExcel = async (params?: GetAssetsParams) => {
  const response = await api.get('actifs/export_xlsx/', {
    params,
    responseType: 'blob',
  });
  return response.data;
};

export const exportPdf = async (params?: GetAssetsParams) => {
  const response = await api.get('actifs/export_pdf/', {
    params,
    responseType: 'blob',
  });
  return response.data;
};