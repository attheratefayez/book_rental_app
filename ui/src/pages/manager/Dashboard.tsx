import { useEffect, useState } from "react";
import { BookOpen, ScrollText, Users, Crown, TrendingUp, AlertCircle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getBooks } from "@/api/books";
import { getAllRentals } from "@/api/rentals";
import { getStaffList } from "@/api/staff";
import { toast } from "@/hooks/use-toast";

export function ManagerDashboard() {
  const [stats, setStats] = useState({
    books: 0,
    rentals: 0,
    active: 0,
    overdue: 0,
    staff: 0,
  });

  useEffect(() => {
    Promise.all([
      getBooks({ per_page: 1 }),
      getAllRentals(),
      getStaffList(),
    ])
      .then(([booksRes, rentalsRes, staffList]) => {
        const rentals = rentalsRes.items;
        setStats({
          books: booksRes.total,
          rentals: rentals.length,
          active: rentals.filter((r) => r.status === "active").length,
          overdue: rentals.filter((r) => r.status === "overdue").length,
          staff: Array.isArray(staffList) ? staffList.length : 0,
        });
      })
      .catch(() => toast({ title: "Failed to load dashboard", variant: "destructive" }));
  }, []);

  const statCards = [
    { label: "Total Books", value: stats.books, icon: BookOpen, color: "bg-primary/10 text-primary" },
    { label: "Total Rentals", value: stats.rentals, icon: ScrollText, color: "bg-blue-500/20 text-blue-400" },
    { label: "Active Rentals", value: stats.active, icon: TrendingUp, color: "bg-emerald-500/20 text-emerald-400" },
    { label: "Overdue", value: stats.overdue, icon: AlertCircle, color: "bg-red-500/20 text-red-400" },
    { label: "Staff Members", value: stats.staff, icon: Users, color: "bg-purple-500/20 text-purple-400" },
  ];

  return (
    <div>
      <div className="mb-8">
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold text-primary">Manager Dashboard</h1>
          <Crown className="h-5 w-5 text-accent" />
        </div>
        <p className="text-muted-foreground">Full system overview and staff management.</p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4 mb-8">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.label} className="border-0 bg-card shadow-sm">
              <CardContent className="p-5 flex items-center gap-4">
                <div className={`rounded-xl p-3 ${stat.color}`}>
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{stat.value}</p>
                  <p className="text-sm text-muted-foreground">{stat.label}</p>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card className="border-0 bg-card shadow-sm">
          <CardHeader>
            <CardTitle className="text-lg">Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground text-center py-8">
              Activity feed will appear here as the system processes rentals and returns.
            </p>
          </CardContent>
        </Card>

        <Card className="border-0 bg-card shadow-sm">
          <CardHeader>
            <CardTitle className="text-lg">System Health</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {[
              { label: "Auth Service", status: "healthy" },
              { label: "Book Service", status: "healthy" },
              { label: "Rental Service", status: "healthy" },
              { label: "Redis", status: "healthy" },
            ].map((svc) => (
              <div key={svc.label} className="flex items-center justify-between py-2 border-b last:border-0">
                <span className="text-sm font-medium">{svc.label}</span>
                <span className="flex items-center gap-1.5 text-sm text-emerald-400">
                  <span className="h-2 w-2 rounded-full bg-emerald-500" />
                  {svc.status}
                </span>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
