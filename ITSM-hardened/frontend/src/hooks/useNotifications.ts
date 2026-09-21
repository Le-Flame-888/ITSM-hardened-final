import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  getNotifications,
  markNotificationAsRead,
  markAllNotificationsAsRead,
  getUnreadCount,
  getNotificationPreferences,
  updateNotificationPreferences,
  triggerContractCheck,
  triggerWarrantyCheck,
} from '@/api/notifications';
import { toast } from 'sonner';

export const useNotifications = () => {
  return useQuery({
    queryKey: ['notifications'],
    queryFn: getNotifications,
  });
};

export const useUnreadCount = () => {
  return useQuery({
    queryKey: ['notifications', 'unread-count'],
    queryFn: getUnreadCount,
    refetchInterval: 30000, // Refetch every 30 seconds
  });
};

export const useMarkAsRead = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: markNotificationAsRead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] });
      queryClient.invalidateQueries({ queryKey: ['notifications', 'unread-count'] });
    },
    onError: (_error: unknown) => {
      toast.error('Failed to mark notification as read');
    }
  });
};

export const useMarkAllAsRead = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: markAllNotificationsAsRead,
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] });
      queryClient.invalidateQueries({ queryKey: ['notifications', 'unread-count'] });
      toast.success(`Marked ${data.count} notifications as read`);
    },
    onError: (_error: unknown) => {
      toast.error('Failed to mark all notifications as read');
    }
  });
};

export const useNotificationPreferences = () => {
  return useQuery({
    queryKey: ['notification-preferences'],
    queryFn: getNotificationPreferences,
  });
};

export const useUpdateNotificationPreferences = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: updateNotificationPreferences,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notification-preferences'] });
      toast.success('Notification preferences updated');
    },
    onError: (_error: unknown) => {
      toast.error('Failed to update notification preferences');
    }
  });
};

export const useTriggerContractCheck = () => {
  return useMutation({
    mutationFn: triggerContractCheck,
    onSuccess: () => {
      toast.success('Contract expiration check completed');
    },
    onError: (_error: unknown) => {
      toast.error('Failed to trigger contract check');
    }
  });
};

export const useTriggerWarrantyCheck = () => {
  return useMutation({
    mutationFn: triggerWarrantyCheck,
    onSuccess: () => {
      toast.success('Warranty expiration check completed');
    },
    onError: (_error: unknown) => {
      toast.error('Failed to trigger warranty check');
    }
  });
};
