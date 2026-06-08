import { Outlet, useNavigate } from "react-router-dom";
import { LayoutDashboard, BookOpen, ScrollText, LogOut, User, Shield, UserCircle, DollarSign } from "lucide-react";
import { Sidebar } from "./Sidebar";
import { useAuth } from "@/context/AuthContext";
import { ROUTES } from "@/lib/constants";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const sidebarItems = [
  { label: "Dashboard", href: ROUTES.STAFF_DASHBOARD, icon: LayoutDashboard },
  { label: "Books", href: ROUTES.STAFF_BOOKS, icon: BookOpen },
  { label: "Rentals", href: ROUTES.STAFF_RENTALS, icon: ScrollText },
  { label: "Fines", href: ROUTES.STAFF_FINES, icon: DollarSign },
  { label: "Profile", href: ROUTES.STAFF_PROFILE, icon: UserCircle },
];

export function StaffLayout() {
  const { state, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="flex h-screen overflow-hidden">
      <aside className="w-64 shrink-0 hidden md:block">
        <Sidebar items={sidebarItems} />
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-16 items-center justify-between border-b bg-background px-6">
          <div className="flex items-center gap-3">
            <h1 className="text-lg font-semibold">Staff Panel</h1>
            <Badge variant="warning" className="text-xs">
              <Shield className="h-3 w-3 mr-1" /> Staff
            </Badge>
          </div>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <div className="flex items-center gap-3 cursor-pointer">
                <span className="text-sm text-muted-foreground hidden sm:block">{state.user?.full_name}</span>
                <Avatar className="h-8 w-8">
                  <AvatarImage src={state.user?.avatar_url || undefined} />
                  <AvatarFallback className="bg-primary text-primary-foreground">
                    {state.user?.full_name?.charAt(0).toUpperCase()}
                  </AvatarFallback>
                </Avatar>
              </div>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuLabel>{state.user?.full_name}</DropdownMenuLabel>
              <DropdownMenuLabel className="text-xs text-muted-foreground font-normal">
                {state.user?.email}
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={() => navigate(ROUTES.STAFF_PROFILE)}>
                <User className="h-4 w-4 mr-2" /> Profile
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={() => { logout(); navigate(ROUTES.HOME); }}>
                <LogOut className="h-4 w-4 mr-2" /> Logout
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </header>

        <main className="flex-1 overflow-y-auto bg-muted/30 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
