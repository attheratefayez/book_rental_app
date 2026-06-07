import apiClient from "./client";
import type { LoginRequest, SignupRequest, Tokens, User, VerifyEmailRequest } from "@/types/auth";

export async function login(data: LoginRequest): Promise<Tokens> {
  const res = await apiClient.post("/auth/login", data);
  return res.data;
}

export async function signup(data: SignupRequest): Promise<User> {
  const res = await apiClient.post("/auth/signup", data);
  return res.data;
}

export async function verifyEmail(data: VerifyEmailRequest): Promise<{ message: string }> {
  const res = await apiClient.post("/auth/verify_email", data);
  return res.data;
}

export async function getProfile(): Promise<User> {
  const res = await apiClient.get("/auth/me");
  return res.data;
}

export async function updateProfile(data: { current_password: string } & Partial<Pick<User, "full_name" | "email"> & { password: string; avatar_url: string }>): Promise<User> {
  const res = await apiClient.put("/auth/me", data);
  return res.data;
}

export async function uploadAvatar(file: File): Promise<User> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await apiClient.post("/auth/me/avatar", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}
