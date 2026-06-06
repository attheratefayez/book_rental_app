import { type ReactNode } from "react";
import { useAuth } from "@/context/AuthContext";

interface RoleGateProps {
  allowedRoles: string[];
  children: ReactNode;
  fallback?: ReactNode;
}

export function RoleGate({ allowedRoles, children, fallback = null }: RoleGateProps) {
  const { state } = useAuth();
  if (!state.user || !allowedRoles.includes(state.user.role)) {
    return <>{fallback}</>;
  }
  return <>{children}</>;
}
