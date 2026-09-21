import api from './axios';

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  priority: 'low' | 'medium' | 'high' | 'urgent';
  status: 'unread' | 'read' | 'archived';
  link: string | null;
  created_at: string;
  read_at: string | null;
  metadata: Record<string, any>;
}

export interface NotificationPreferences {
  email_enabled: boolean;
  contract_alerts: boolean;
  warranty_expiration: boolean;
  asset_assignments: boolean;
  asset_reforms: boolean;
  system_updates: boolean;
  maintenance_reminders: boolean;
  daily_digest: boolean;
  weekly_digest: boolean;
}

export const getNotifications = async () => {
  const response = await api.get<Notification[]>('notifications/');
  return response.data;
};

export const getNotification = async (id: string) => {
  const response = await api.get<Notification>(`notifications/${id}/`);
  return response.data;
};

export const markNotificationAsRead = async (notificationId: string) => {
  const response = await api.post('notifications/mark_read/', { notification_id: notificationId });
  return response.data;
};

export const markAllNotificationsAsRead = async () => {
  const response = await api.post('notifications/mark_all_read/');
  return response.data;
};

export const getUnreadCount = async () => {
  const response = await api.get<{ count: number }>('notifications/unread_count/');
  return response.data;
};

export const getNotificationPreferences = async () => {
  const response = await api.get<NotificationPreferences>('notification-preferences/');
  return response.data;
};

export const updateNotificationPreferences = async (preferences: Partial<NotificationPreferences>) => {
  const response = await api.put<NotificationPreferences>('notification-preferences/update_preferences/', preferences);
  return response.data;
};

export const triggerContractCheck = async (daysThreshold: number = 30) => {
  const response = await api.post('alerts/check_contracts/', { days_threshold: daysThreshold });
  return response.data;
};

export const triggerWarrantyCheck = async (daysThreshold: number = 30) => {
  const response = await api.post('alerts/check_warranties/', { days_threshold: daysThreshold });
  return response.data;
};
