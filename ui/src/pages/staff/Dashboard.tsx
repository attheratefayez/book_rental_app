import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { BookOpen, ScrollText, TrendingUp, AlertCircle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getBooks } from "@/api/books";
import { getAllRentals } from "@/api/rentals";
import { ROUTES } from "@/lib/constants";
import { toast } from "@/hooks/use-toast";

export function StaffDashboard() {
  const navigate = useNavigate();
  const [stats, setStats] = useState({ books: 0, rentals: 0, active: 0, overdue: 0 });

  useEffect(() => {
    Promise.all([
      getBooks({ per_page: 1 }),
      getAllRentals(),
    ])
      .then(([booksRes, rentalsRes]) => {
        const rentals = rentalsRes.items;
        setStats({
          books: booksRes.total,
          rentals: rentals.length,
          active: rentals.filter((r) => r.status === "active").length,
          overdue: rentals.filter((r) => r.status === "overdue").length,
        });
      })
      .catch(() => toast({ title: "Failed to load dashboard", variant: "destructive" }));
  }, []);

  const statCards = [
    { label: "Total Books", value: stats.books, icon: BookOpen, color: "bg-primary/10 text-primary" },
    { label: "Total Rentals", value: stats.rentals, icon: ScrollText, color: "bg-blue-500/20 text-blue-400" },
    { label: "Active Rentals", value: stats.active, icon: TrendingUp, color: "bg-emerald-500/20 text-emerald-400" },
    { label: "Overdue", value: stats.overdue, icon: AlertCircle, color: "bg-red-500/20 text-red-400" },
  ];

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-primary">Staff Dashboard</h1>
        <p className="text-muted-foreground">Overview of the book rental system.</p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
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

      <Card className="border-0 bg-card shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg">Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <div className="p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors cursor-pointer" onClick={() => navigate(ROUTES.STAFF_BOOKS)}>
            <BookOpen className="h-6 w-6 text-primary mb-2" />
            <p className="font-medium text-sm">Manage Books</p>
            <p className="text-xs text-muted-foreground">Add, edit, or remove books from the catalog.</p>
          </div>
          <div className="p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors cursor-pointer" onClick={() => navigate(ROUTES.STAFF_RENTALS)}>
            <ScrollText className="h-6 w-6 text-blue-400 mb-2" />
            <p className="font-medium text-sm">Process Returns</p>
            <p className="text-xs text-muted-foreground">Mark returned books and update inventory.</p>
          </div>
          <div className="p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors cursor-pointer" onClick={() => navigate(ROUTES.STAFF_RENTALS)}>
            <AlertCircle className="h-6 w-6 text-red-400 mb-2" />
            <p className="font-medium text-sm">View Overdue</p>
            <p className="text-xs text-muted-foreground">Check overdue rentals and follow up.</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
