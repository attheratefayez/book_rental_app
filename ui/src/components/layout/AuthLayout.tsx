import { Outlet } from "react-router-dom";

export function AuthLayout() {
  return (
    <div className="min-h-screen bg-auth-gradient pattern-dots flex items-center justify-center p-4">
      <Outlet />
    </div>
  );
}
