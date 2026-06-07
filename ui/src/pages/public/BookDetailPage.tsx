import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { AlertTriangle, ArrowLeft, Calendar, CheckCircle, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { getBook } from "@/api/books";
import { rentBook } from "@/api/rentals";
import { useAuth } from "@/context/AuthContext";
import { ROUTES } from "@/lib/constants";
import { toast } from "@/hooks/use-toast";
import type { Book } from "@/types/book";

export function BookDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { state } = useAuth();
  const [book, setBook] = useState<Book | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [days, setDays] = useState(7);
  const [isRenting, setIsRenting] = useState(false);

  useEffect(() => {
    if (!id) return;
    getBook(id)
      .then(setBook)
      .catch(() => navigate(ROUTES.BOOKS))
      .finally(() => setIsLoading(false));
  }, [id, navigate]);

  const handleRent = async () => {
    if (!book || !id) return;
    if (!state.isAuthenticated) {
      navigate(ROUTES.LOGIN, { state: { from: { pathname: `${ROUTES.BOOKS}/${id}` } } });
      return;
    }

    setIsRenting(true);
    try {
      await rentBook({ book_id: id, days });
      toast({ title: "Book rented!", description: `Enjoy reading "${book.title}" for ${days} days.`, variant: "success" });
      navigate(ROUTES.MY_RENTALS);
    } catch (err: any) {
      toast({ title: "Rental failed", description: err.response?.data?.detail || "Something went wrong.", variant: "destructive" });
    } finally {
      setIsRenting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!book) return null;

  return (
    <div className="container py-10">
      <Button variant="ghost" onClick={() => navigate(-1)} className="mb-6">
        <ArrowLeft className="h-4 w-4 mr-2" /> Back
      </Button>

      <div className="grid md:grid-cols-3 gap-10">
        <div className="md:col-span-2">
          <div className="flex items-start gap-6 mb-6">
            <div className="shrink-0 w-40 hidden sm:block">
              {book.cover_url ? (
                <img
                  src={book.cover_url}
                  alt={book.title}
                  className="w-full rounded-lg shadow-md"
                  onError={(e) => { (e.target as HTMLImageElement).style.display = "none"; }}
                  onLoad={(e) => {
                    const img = e.target as HTMLImageElement;
                    if (img.naturalWidth <= 1) img.style.display = "none";
                  }}
                />
              ) : null}
            </div>
            <div className="min-w-0">
              <h1 className="text-3xl font-bold text-primary mb-2">{book.title}</h1>
              <p className="text-xl text-muted-foreground mb-3">by {book.author}</p>
              <div className="flex flex-wrap gap-2 mb-4">
                {book.categories.map((cat) => (
                  <Badge key={cat} variant="secondary">{cat}</Badge>
                ))}
              </div>
              <div className="flex items-center gap-4 text-sm">
                <span className="flex items-center gap-1 text-muted-foreground">
                  <CheckCircle className="h-4 w-4" /> ISBN: {book.isbn}
                </span>
                <span className={book.available_copies > 0 ? "text-emerald-400 font-medium" : "text-red-500 font-medium"}>
                  {book.available_copies > 0 ? `${book.available_copies} of ${book.total_copies} available` : "Out of stock"}
                </span>
              </div>
            </div>
          </div>

          <Card className="border-0 bg-card shadow-sm">
            <CardContent className="p-6">
              <h2 className="font-semibold text-lg mb-3">Description</h2>
              <p className="text-muted-foreground leading-relaxed">{book.description}</p>
            </CardContent>
          </Card>
        </div>

        <div>
          <Card className="border-0 bg-card shadow-sm sticky top-24">
            <CardContent className="p-6">
              <h3 className="font-semibold text-lg mb-4">Rent this Book</h3>

              {book.available_copies > 0 ? (
                <div className="space-y-4">
                  {state.isAuthenticated && state.user?.is_suspended && (
                    <div className="p-3 rounded-lg bg-red-500/10 border border-red-500/50 flex items-start gap-2 text-sm">
                      <AlertTriangle className="h-4 w-4 text-red-400 shrink-0 mt-0.5" />
                      <span className="text-red-300">Account suspended due to overdue books. Return them to resume renting.</span>
                    </div>
                  )}

                  <div className="space-y-2">
                    <Label htmlFor="days">Rental Duration (days)</Label>
                    <Input
                      id="days"
                      type="number"
                      min={1}
                      max={30}
                      value={days}
                      onChange={(e) => setDays(Math.min(30, Math.max(1, parseInt(e.target.value) || 1)))}
                    />
                    <p className="text-xs text-muted-foreground">Rent for 1 to 30 days</p>
                  </div>

                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <Calendar className="h-4 w-4" />
                    Due in {days} day{days !== 1 ? "s" : ""}
                  </div>

                  <Button
                    className="w-full"
                    size="lg"
                    onClick={handleRent}
                    disabled={isRenting || (state.isAuthenticated && !!state.user?.is_suspended)}
                  >
                    {isRenting ? <Loader2 className="h-5 w-5 animate-spin" /> : state.isAuthenticated ? "Rent Now" : "Login to Rent"}
                  </Button>
                </div>
              ) : (
                <div className="text-center py-6">
                  <p className="text-muted-foreground mb-4">This book is currently out of stock.</p>
                  <Badge variant="destructive">Unavailable</Badge>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
