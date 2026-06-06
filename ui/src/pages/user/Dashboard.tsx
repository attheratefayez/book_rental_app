import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { BookOpen, Clock, CheckCircle, AlertCircle, ArrowRight } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { getMyRentals } from "@/api/rentals";
import { getBooks } from "@/api/books";
import { useAuth } from "@/context/AuthContext";
import { ROUTES } from "@/lib/constants";
import type { Rental } from "@/types/rental";
import type { Book } from "@/types/book";

export function UserDashboard() {
  const { state } = useAuth();
  const [rentals, setRentals] = useState<Rental[]>([]);
  const [recentBooks, setRecentBooks] = useState<Book[]>([]);

  useEffect(() => {
    Promise.all([
      getMyRentals(),
      getBooks({ per_page: 4 }),
    ])
      .then(([rentalsRes, booksRes]) => {
        setRentals(rentalsRes.items);
        setRecentBooks(booksRes.items);
      })
      .catch(() => {});
  }, []);

  const activeRentals = rentals.filter((r) => r.status === "active" || r.status === "overdue");
  const overdueRentals = rentals.filter((r) => r.status === "overdue");

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-primary">Welcome, {state.user?.full_name?.split(" ")[0]}</h1>
        <p className="text-muted-foreground">Here's what's happening with your account.</p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <Card className="border-0 bg-card shadow-sm">
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-primary/10 p-3">
              <BookOpen className="h-5 w-5 text-primary" />
            </div>
            <div>
              <p className="text-2xl font-bold">{rentals.length}</p>
              <p className="text-sm text-muted-foreground">Total Rentals</p>
            </div>
          </CardContent>
        </Card>

        <Card className="border-0 bg-card shadow-sm">
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-blue-500/20 p-3">
              <Clock className="h-5 w-5 text-blue-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">{activeRentals.length}</p>
              <p className="text-sm text-muted-foreground">Active</p>
            </div>
          </CardContent>
        </Card>

        <Card className="border-0 bg-card shadow-sm">
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-emerald-500/20 p-3">
              <CheckCircle className="h-5 w-5 text-emerald-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">{rentals.filter((r) => r.status === "returned").length}</p>
              <p className="text-sm text-muted-foreground">Returned</p>
            </div>
          </CardContent>
        </Card>

        <Card className="border-0 bg-card shadow-sm">
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-red-500/20 p-3">
              <AlertCircle className="h-5 w-5 text-red-400" />
            </div>
            <div>
              <p className="text-2xl font-bold">{overdueRentals.length}</p>
              <p className="text-sm text-muted-foreground">Overdue</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {activeRentals.length > 0 && (
          <Card className="border-0 bg-card shadow-sm">
            <CardHeader>
              <CardTitle className="text-lg">Active Rentals</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {activeRentals.slice(0, 5).map((rental) => (
                <div key={rental.id} className="flex items-center justify-between p-3 rounded-lg bg-muted/50">
                  <div>
                    <p className="font-medium text-sm">{rental.book_title}</p>
                    <p className="text-xs text-muted-foreground">
                      Due: {new Date(rental.due_at).toLocaleDateString()}
                    </p>
                  </div>
                  <Badge variant={rental.status === "overdue" ? "destructive" : "warning"}>
                    {rental.status}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </Card>
        )}

        <Card className="border-0 bg-card shadow-sm">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="text-lg">Browse Books</CardTitle>
            <Link to={ROUTES.BOOKS}>
              <Button variant="ghost" size="sm">
                View all <ArrowRight className="ml-1 h-4 w-4" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent className="space-y-3">
            {recentBooks.map((book) => (
              <Link key={book.id} to={`${ROUTES.BOOKS}/${book.id}`}>
                <div className="flex items-center justify-between p-3 rounded-lg hover:bg-muted/50 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
                      <BookOpen className="h-4 w-4 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium text-sm">{book.title}</p>
                      <p className="text-xs text-muted-foreground">{book.author}</p>
                    </div>
                  </div>
                  <Badge variant={book.available_copies > 0 ? "success" : "destructive"} className="text-xs">
                    {book.available_copies > 0 ? "Available" : "Out"}
                  </Badge>
                </div>
              </Link>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
