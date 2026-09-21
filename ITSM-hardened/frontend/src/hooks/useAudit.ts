import { useQuery } from '@tanstack/react-query';
import { getAuditLogs } from '@/api/audit';
import type { GetAuditLogsParams } from '@/api/audit';

export const useAuditLogs = (params?: GetAuditLogsParams) => {
  return useQuery({
    queryKey: ['audit-logs', params],
    queryFn: () => getAuditLogs(params),
    enabled: !!(params?.entity_id || params?.user_email || !params),
  });
};
