import { Outlet } from "react-router-dom";

export function AuthLayout() {
  return (
    <div className="min-h-screen relative overflow-hidden">
      <div
        className="absolute inset-0 bg-cover bg-center bg-no-repeat"
        style={{ backgroundImage: "url('https://images.unsplash.com/photo-1524578271613-d550eacf6090?q=80&w=1920')" }}
      />
      <div className="absolute inset-0 bg-gradient-to-b from-[#0a033a]/95 via-[#1a0d73]/85 to-[#0a033a]/90" />
      <div className="relative z-10 min-h-screen flex items-center justify-center p-4">
        <Outlet />
      </div>
    </div>
  );
}
