import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { AlertCircle, Barcode, BookOpen, Calendar, CheckCircle, DollarSign, Loader2, Scan, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { getBook, getBooks } from "@/api/books";
import { checkRentalEligibility, rentBook } from "@/api/rentals";
import { toast } from "@/hooks/use-toast";
import type { Book } from "@/types/book";
import type { RentalCheckResponse } from "@/types/rental";

export function Kiosk() {
  const [searchParams] = useSearchParams();
  const [isbnInput, setIsbnInput] = useState("");
  const [isScanning, setIsScanning] = useState(false);
  const [book, setBook] = useState<Book | null>(null);
  const [days, setDays] = useState(7);
  const [isRenting, setIsRenting] = useState(false);
  const [eligibility, setEligibility] = useState<RentalCheckResponse | null>(null);
  const [isLoadingEligibility, setIsLoadingEligibility] = useState(true);

  const bookIdFromUrl = searchParams.get("book");

  useEffect(() => {
    checkRentalEligibility()
      .then(setEligibility)
      .finally(() => setIsLoadingEligibility(false));
  }, []);

  useEffect(() => {
    if (bookIdFromUrl) {
      getBook(bookIdFromUrl)
        .then(setBook)
        .catch(() => toast({ title: "Book not found", variant: "destructive" }));
    }
  }, [bookIdFromUrl]);

  const handleScan = async () => {
    const isbn = isbnInput.trim();
    if (!isbn) return;
    setIsScanning(true);
    try {
      const res = await getBooks({ isbn });
      if (res.items.length === 0) {
        toast({ title: "No book found with that ISBN", variant: "destructive" });
        setBook(null);
      } else {
        setBook(res.items[0]);
      }
    } catch {
      toast({ title: "Failed to look up ISBN", variant: "destructive" });
    } finally {
      setIsScanning(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      handleScan();
    }
  };

  const handleRent = async () => {
    if (!book) return;
    setIsRenting(true);
    try {
      await rentBook({ book_id: book.id, days });
      toast({ title: "Book rented!", description: `Enjoy reading "${book.title}" for ${days} days.`, variant: "success" });
      setBook(null);
      setIsbnInput("");
      const updated = await checkRentalEligibility();
      setEligibility(updated);
    } catch (err: any) {
      toast({ title: "Rental failed", description: err.response?.data?.detail || "Something went wrong.", variant: "destructive" });
    } finally {
      setIsRenting(false);
    }
  };

  const canRent = eligibility?.can_rent && book && book.available_copies > 0;

  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-950 to-gray-900 p-4 md:p-8">
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-2">
            <Scan className="h-8 w-8 text-primary" />
            <h1 className="text-3xl font-bold text-primary">Self-Service Kiosk</h1>
          </div>
          <p className="text-muted-foreground">Scan a book barcode to rent it instantly</p>
        </div>

        {isLoadingEligibility ? (
          <div className="flex justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-primary" />
          </div>
        ) : (
          <>
            <div className="grid grid-cols-3 gap-3 mb-6">
              <Card className="border-0 bg-card/50 shadow-sm">
                <CardContent className="p-4 text-center">
                  <BookOpen className="h-5 w-5 mx-auto mb-1 text-blue-400" />
                  <p className="text-2xl font-bold">{eligibility?.active_count ?? 0}</p>
                  <p className="text-xs text-muted-foreground">Active</p>
                </CardContent>
              </Card>
              <Card className={`border-0 shadow-sm ${eligibility?.has_overdue ? "bg-red-500/10" : "bg-card/50"}`}>
                <CardContent className="p-4 text-center">
                  {eligibility?.has_overdue ? (
                    <AlertCircle className="h-5 w-5 mx-auto mb-1 text-red-400" />
                  ) : (
                    <CheckCircle className="h-5 w-5 mx-auto mb-1 text-emerald-400" />
                  )}
                  <p className="text-2xl font-bold">{eligibility?.has_overdue ? "Overdue" : "Clear"}</p>
                  <p className="text-xs text-muted-foreground">Status</p>
                </CardContent>
              </Card>
              <Card className={`border-0 shadow-sm ${(eligibility?.unpaid_fines ?? 0) > 0 ? "bg-yellow-500/10" : "bg-card/50"}`}>
                <CardContent className="p-4 text-center">
                  <DollarSign className="h-5 w-5 mx-auto mb-1 text-yellow-400" />
                  <p className="text-2xl font-bold">${(eligibility?.unpaid_fines ?? 0).toFixed(2)}</p>
                  <p className="text-xs text-muted-foreground">Unpaid Fines</p>
                </CardContent>
              </Card>
            </div>

            {!eligibility?.can_rent && (
              <div className="p-4 mb-6 rounded-lg bg-red-500/10 border border-red-500/50 flex items-start gap-3">
                <XCircle className="h-5 w-5 text-red-400 shrink-0 mt-0.5" />
                <div>
                  <p className="font-semibold text-red-300">Rental Blocked</p>
                  <p className="text-sm text-red-300/80">{eligibility?.reason}</p>
                </div>
              </div>
            )}

            <Card className="border-0 bg-card shadow-sm mb-6">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <Barcode className="h-5 w-5" />
                  Scan ISBN Barcode
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex gap-2">
                  <Input
                    placeholder="Enter or scan ISBN..."
                    value={isbnInput}
                    onChange={(e) => setIsbnInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    className="text-lg font-mono"
                    autoFocus
                  />
                  <Button onClick={handleScan} disabled={isScanning || !isbnInput.trim()}>
                    {isScanning ? <Loader2 className="h-4 w-4 animate-spin" /> : <Scan className="h-4 w-4" />}
                    Look Up
                  </Button>
                </div>
              </CardContent>
            </Card>

            {book && (
              <Card className="border-0 bg-card shadow-sm">
                <CardContent className="p-6">
                  <div className="flex items-start gap-4 mb-4">
                    <div className="w-16 h-20 rounded-lg bg-primary/10 flex items-center justify-center shrink-0">
                      <BookOpen className="h-8 w-8 text-primary" />
                    </div>
                    <div className="min-w-0">
                      <h2 className="text-xl font-bold">{book.title}</h2>
                      <p className="text-muted-foreground">by {book.author}</p>
                      <div className="flex flex-wrap gap-1 mt-2">
                        {book.categories.map((cat) => (
                          <Badge key={cat} variant="secondary" className="text-xs">{cat}</Badge>
                        ))}
                      </div>
                      <div className="flex items-center gap-4 mt-2 text-sm text-muted-foreground">
                        <span>ISBN: {book.isbn}</span>
                        <span className={book.available_copies > 0 ? "text-emerald-400" : "text-red-400"}>
                          {book.available_copies} available
                        </span>
                      </div>
                    </div>
                  </div>

                  <hr className="my-4 border-gray-700" />

                  <div className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="kiosk-days">Rental Duration (days)</Label>
                      <Input
                        id="kiosk-days"
                        type="number"
                        min={1}
                        max={30}
                        value={days}
                        onChange={(e) => setDays(Math.min(30, Math.max(1, parseInt(e.target.value) || 1)))}
                      />
                    </div>

                    <div className="flex items-center gap-2 text-sm text-muted-foreground">
                      <Calendar className="h-4 w-4" />
                      Due in {days} day{days !== 1 ? "s" : ""}
                    </div>

                    <Button
                      className="w-full"
                      size="lg"
                      onClick={handleRent}
                      disabled={!canRent || isRenting}
                    >
                      {isRenting ? (
                        <Loader2 className="h-5 w-5 animate-spin" />
                      ) : book.available_copies <= 0 ? (
                        "Out of Stock"
                      ) : !eligibility?.can_rent ? (
                        "Not Eligible"
                      ) : (
                        "Confirm Rental"
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )}
          </>
        )}
      </div>
    </div>
  );
}
