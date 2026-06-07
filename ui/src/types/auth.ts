export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "user" | "staff" | "manager" | "admin";
  created_at: string;
  is_verified: boolean;
  is_suspended: boolean;
  suspended_at: string | null;
  avatar_url?: string;
  managed_by?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  email: string;
  password: string;
  full_name: string;
}

export interface Tokens {
  access_token: string;
  refresh_token: string;
}

export interface VerifyEmailRequest {
  token: string;
}

export interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}
