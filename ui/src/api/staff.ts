import apiClient from "./client";
import type { StaffMember, CreateStaffRequest } from "@/types/staff";

export async function getStaffList(): Promise<StaffMember[]> {
  const res = await apiClient.get("/staff");
  return res.data;
}

export async function createStaff(data: CreateStaffRequest): Promise<StaffMember> {
  const res = await apiClient.post("/staff", data);
  return res.data;
}

export async function deactivateStaff(id: string): Promise<void> {
  await apiClient.delete(`/staff/${id}`);
}

export async function updateStaff(id: string, data: Partial<{ email: string; full_name: string; password: string; is_verified: boolean }>): Promise<StaffMember> {
  const res = await apiClient.put(`/staff/${id}`, data);
  return res.data;
}
