import { Outlet, useNavigate } from "react-router-dom";
import { LayoutDashboard, Activity, Users, BookOpen, Settings, Shield } from "lucide-react";
import { Sidebar } from "./Sidebar";
import { useAuth } from "@/context/AuthContext";
import { ROUTES } from "@/lib/constants";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";

const sidebarItems = [
  { label: "Overview", href: ROUTES.ADMIN, icon: LayoutDashboard },
  { label: "Monitoring", href: "/admin/monitoring", icon: Activity },
  { label: "Users", href: "/admin/users", icon: Users },
  { label: "Books", href: "/admin/books", icon: BookOpen },
  { label: "Settings", href: "/admin/settings", icon: Settings },
];

export function AdminLayout() {
  const { state, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="flex h-screen overflow-hidden">
      <aside className="w-64 shrink-0 hidden md:block">
        <Sidebar items={sidebarItems} title="Admin Panel" />
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden bg-black/20 backdrop-blur-sm">
        <header className="flex h-16 items-center justify-between border-b border-white/10 bg-black/30 px-6 backdrop-blur-md">
          <div className="flex items-center gap-3">
            <h1 className="text-lg font-semibold text-foreground">Admin Panel</h1>
            <Badge variant="default" className="bg-accent text-accent-foreground text-xs border-0">
              <Shield className="h-3 w-3 mr-1" /> Admin
            </Badge>
          </div>
          <div className="flex items-center gap-4">
            <Avatar className="h-8 w-8 cursor-pointer ring-2 ring-accent" onClick={() => { logout(); navigate(ROUTES.HOME); }}>
              <AvatarImage src={state.user?.avatar_url || undefined} />
              <AvatarFallback className="bg-accent text-accent-foreground">
                {state.user?.full_name?.charAt(0).toUpperCase() || "A"}
              </AvatarFallback>
            </Avatar>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-6 pattern-admin">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
