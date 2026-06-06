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
