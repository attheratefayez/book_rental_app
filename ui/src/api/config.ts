import apiClient from "./client";

export interface SystemConfig {
  overdue_fine_per_day: number;
  suspension_overdue_threshold: number;
  jwt_access_expire_minutes: number;
  jwt_refresh_expire_days: number;
}

export async function getConfig(): Promise<SystemConfig> {
  const res = await apiClient.get("/config");
  return res.data;
}
