export interface StaffMember {
  id: string;
  email: string;
  full_name: string;
  role: "staff";
  is_verified: boolean;
  created_at: string;
  managed_by?: string;
}

export interface CreateStaffRequest {
  email: string;
  password: string;
  full_name: string;
  manager_password: string;
}

export interface UpdateStaffRequest {
  email?: string;
  full_name?: string;
  password?: string;
  is_verified?: boolean;
}
