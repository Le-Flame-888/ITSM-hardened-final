import api from './axios';
import type { User } from '@/types/index';

export interface CreateUserPayload {
  email: string;
  password: string;
  nom: string;
  prenom: string;
  role: string;
  direction?: string;
}

export const getUsers = async () => {
  const response = await api.get<User[]>('users/');
  return response.data;
};

export const getUser = async (id: string) => {
  const response = await api.get<User>(`users/${id}/`);
  return response.data;
};

export const createUser = async (data: CreateUserPayload) => {
  const response = await api.post<User>('users/', data);
  return response.data;
};

export const updateUser = async (id: string, data: Partial<User>) => {
  const response = await api.patch<User>(`users/${id}/`, data);
  return response.data;
};

export const deleteUser = async (id: string) => {
  await api.delete(`users/${id}/`);
};

export const changePassword = async (data: { old_password: string; new_password: string; confirm_password: string }) => {
  const response = await api.post('auth/change-password/', data);
  return response.data;
};

export const setupMFA = async () => {
  const response = await api.post<{ secret: string; provisioning_uri: string }>('auth/mfa/setup/');
  return response.data;
};

export const verifyMFA = async (token: string) => {
  const response = await api.post<{ message: string }>('auth/mfa/verify/', { token });
  return response.data;
};

export const disableMFA = async (token: string) => {
  const response = await api.post<{ message: string }>('auth/mfa/disable/', { token });
  return response.data;
};
