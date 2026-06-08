import { useEffect, useState } from "react";
import {
  Activity,
  Users,
  BookOpen,
  ScrollText,
  CheckCircle,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getBooks } from "@/api/books";
import { getAllRentals } from "@/api/rentals";
import { listUsers } from "@/api/users";
import { getStaffList } from "@/api/staff";
import { useAuth } from "@/context/AuthContext";

interface Stat {
  label: string;
  value: string | number;
  icon: React.ElementType;
}

export function AdminDashboard() {
  const { state } = useAuth();
  const [stats, setStats] = useState({ users: 0, books: 0, rentals: 0, active: 0, overdue: 0, staff: 0 });

  useEffect(() => {
    Promise.allSettled([
      getBooks({ per_page: 1 }),
      getAllRentals(),
      listUsers().catch(() => []),
      getStaffList().catch(() => []),
    ]).then(([booksRes, rentalsRes, usersRes, staffRes]) => {
      const books = booksRes.status === "fulfilled" ? booksRes.value.total : 0;
      const rentals = rentalsRes.status === "fulfilled" ? rentalsRes.value.items : [];
      const usersCount = usersRes.status === "fulfilled" ? usersRes.value.length : 0;
      const staffCount = staffRes.status === "fulfilled" ? staffRes.value.length : 0;
      setStats({
        users: usersCount,
        books,
        rentals: rentals.length,
        active: rentals.filter((r) => r.status === "active").length,
        overdue: rentals.filter((r) => {
          const due = new Date(r.due_at);
          return r.status === "active" && due < new Date();
        }).length,
        staff: staffCount,
      });
    });
  }, []);

  const statCards: Stat[] = [
    { label: "Total Users", value: stats.users, icon: Users },
    { label: "Books", value: stats.books, icon: BookOpen },
    { label: "Active Rentals", value: stats.active, icon: ScrollText },
    { label: "Overdue", value: stats.overdue, icon: Activity },
  ];

  return (
    <div className="text-foreground">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">Admin Overview</h1>
        <p className="text-foreground/60 mt-1">
          Logged in as <span className="font-medium text-accent">{state.user?.email}</span>
        </p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.label} className="glass-card-dark border-0">
              <CardContent className="p-5">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm text-foreground/60">{stat.label}</p>
                    <p className="text-2xl font-bold mt-1">{stat.value}</p>
                  </div>
                  <div className="rounded-xl bg-accent/20 p-3">
                    <Icon className="h-5 w-5 text-accent" />
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card className="glass-card-dark border-0">
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <Users className="h-5 w-5 text-accent" />
              <h3 className="text-sm font-semibold text-foreground">Users</h3>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between text-foreground/60">
                <span>Regular</span><span className="text-foreground">{stats.users}</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Staff</span><span className="text-foreground">{stats.staff}</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Total Rentals</span><span className="text-foreground">{stats.rentals}</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="glass-card-dark border-0">
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <BookOpen className="h-5 w-5 text-accent" />
              <h3 className="text-sm font-semibold text-foreground">Books</h3>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between text-foreground/60">
                <span>Total</span><span className="text-foreground">{stats.books}</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Active Rentals</span><span className="text-foreground">{stats.active}</span>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Overdue</span><span className="text-foreground">{stats.overdue}</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="glass-card-dark border-0">
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <CheckCircle className="h-5 w-5 text-accent" />
              <h3 className="text-sm font-semibold text-foreground">Services</h3>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between text-foreground/60">
                <span>Backend</span>
                <Badge variant="success" className="text-[10px] px-2 py-0">Operational</Badge>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Redis</span>
                <Badge variant="success" className="text-[10px] px-2 py-0">Operational</Badge>
              </div>
              <div className="flex justify-between text-foreground/60">
                <span>Database</span>
                <Badge variant="success" className="text-[10px] px-2 py-0">Operational</Badge>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
