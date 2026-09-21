import api from './axios';
import type { AuditLog } from '@/types/index';

export interface GetAuditLogsParams {
  entity?: string;
  entity_id?: string;
  action?: string;
  user_email?: string;
}

export const getAuditLogs = async (params?: GetAuditLogsParams) => {
  const response = await api.get<AuditLog[]>('audit-logs/', { params });
  return response.data;
};
