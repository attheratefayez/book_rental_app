import apiClient from "./client";

export interface ManageUser {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_verified: boolean;
  is_suspended: boolean;
  created_at: string;
}

export async function listUsers(): Promise<ManageUser[]> {
  const res = await apiClient.get("/users");
  return res.data;
}

export async function updateUser(id: string, data: Partial<{ email: string; full_name: string; password: string; is_verified: boolean }>): Promise<ManageUser> {
  const res = await apiClient.put(`/users/${id}`, data);
  return res.data;
}

export async function suspendUser(id: string): Promise<void> {
  await apiClient.post(`/users/${id}/suspend`);
}

export async function unsuspendUser(id: string): Promise<void> {
  await apiClient.post(`/users/${id}/unsuspend`);
}

export async function updateUserRole(id: string, role: string): Promise<ManageUser> {
  const res = await apiClient.put(`/users/${id}/role`, { role });
  return res.data;
}
