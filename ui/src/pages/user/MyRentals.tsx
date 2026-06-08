import { useEffect, useState } from "react";
import { BookOpen, DollarSign, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { getMyRentals, payFine } from "@/api/rentals";
import type { Rental } from "@/types/rental";
import { toast } from "@/hooks/use-toast";

export function MyRentals() {
  const [rentals, setRentals] = useState<Rental[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [payingId, setPayingId] = useState<string | null>(null);
  const [payNotes, setPayNotes] = useState("");

  const fetchRentals = () => {
    getMyRentals()
      .then((res) => setRentals(res.items))
      .catch(() => toast({ title: "Failed to load rentals", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => { fetchRentals(); }, []);

  const handlePay = async (rental: Rental) => {
    try {
      await payFine(rental.id, payNotes);
      toast({ title: "Fine paid!", description: `$${rental.fine.toFixed(2)} paid for "${rental.book_title}".`, variant: "success" });
      setPayingId(null);
      setPayNotes("");
      fetchRentals();
    } catch {
      toast({ title: "Failed to process payment", variant: "destructive" });
    }
  };

  if (isLoading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  const statusBadge = (status: string) => {
    switch (status) {
      case "active": return <Badge variant="warning">Active</Badge>;
      case "returned": return <Badge variant="success">Returned</Badge>;
      case "overdue": return <Badge variant="destructive">Overdue</Badge>;
      default: return <Badge>{status}</Badge>;
    }
  };

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-primary">My Rentals</h1>
        <p className="text-muted-foreground">Track all your current and past rentals.</p>
      </div>

      {rentals.length === 0 ? (
        <div className="text-center py-20">
          <BookOpen className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">No rentals yet</h3>
          <p className="text-muted-foreground">Browse books and rent your first one!</p>
        </div>
      ) : (
        <Card className="border-0 bg-card shadow-sm">
          <CardHeader>
            <CardTitle className="text-lg">Rental History</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {rentals.map((rental) => (
                <div key={rental.id} className="flex items-center justify-between p-4 rounded-lg border">
                  <div className="flex items-center gap-4">
                    <div className="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
                      <BookOpen className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{rental.book_title}</p>
                      <div className="flex items-center gap-3 text-xs text-muted-foreground mt-1">
                        <span>Rented: {new Date(rental.rented_at).toLocaleDateString()}</span>
                        <span>Due: {new Date(rental.due_at).toLocaleDateString()}</span>
                        {rental.returned_at && (
                          <span>Returned: {new Date(rental.returned_at).toLocaleDateString()}</span>
                        )}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {rental.fine > 0 && (
                      <Badge variant="destructive" className="flex items-center gap-1">
                        <DollarSign className="h-3 w-3" />${rental.fine.toFixed(2)}
                      </Badge>
                    )}
                    {statusBadge(rental.status)}
                    {rental.status === "returned" && rental.fine > 0 && !rental.fine_paid && (
                      <Dialog open={payingId === rental.id} onOpenChange={(open) => { setPayingId(open ? rental.id : null); if (!open) setPayNotes(""); }}>
                        <DialogTrigger asChild>
                          <Button size="sm" variant="outline" className="text-yellow-400 border-yellow-400/50">
                            Pay
                          </Button>
                        </DialogTrigger>
                        <DialogContent>
                          <DialogHeader>
                            <DialogTitle>Pay Fine</DialogTitle>
                            <DialogDescription>
                              Pay fine for "{rental.book_title}".
                            </DialogDescription>
                          </DialogHeader>
                          <div className="space-y-4 py-4">
                            <div className="flex items-center gap-2 text-lg font-semibold">
                              <DollarSign className="h-5 w-5 text-yellow-400" />
                              ${rental.fine.toFixed(2)}
                            </div>
                            <Input
                              placeholder="Payment notes (optional)"
                              value={payNotes}
                              onChange={(e) => setPayNotes(e.target.value)}
                            />
                          </div>
                          <DialogFooter>
                            <Button variant="outline" onClick={() => { setPayingId(null); setPayNotes(""); }}>
                              Cancel
                            </Button>
                            <Button onClick={() => handlePay(rental)}>
                              Confirm Payment
                            </Button>
                          </DialogFooter>
                        </DialogContent>
                      </Dialog>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
