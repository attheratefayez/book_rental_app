import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Loader2, ArrowLeft, DollarSign } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { getAllRentals } from "@/api/rentals";
import { toast } from "@/hooks/use-toast";
import type { Rental } from "@/types/rental";

export function UserRentals() {
  const { userId } = useParams<{ userId: string }>();
  const navigate = useNavigate();
  const [rentals, setRentals] = useState<Rental[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!userId) return;
    setIsLoading(true);
    getAllRentals({ user_id: userId })
      .then((res) => setRentals(res.items))
      .catch(() => toast({ title: "Failed to load rentals", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  }, [userId]);

  return (
    <div>
      <div className="flex items-center gap-4 mb-6">
        <Button variant="ghost" size="icon" onClick={() => navigate(-1)}>
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <div>
          <h1 className="text-2xl font-bold text-primary">User Rentals</h1>
          <p className="text-muted-foreground">Rental history for user {userId?.slice(0, 8)}...</p>
        </div>
      </div>

      <div className="rounded-lg border bg-card shadow-sm">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Book</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Fine</TableHead>
              <TableHead>Rented</TableHead>
              <TableHead>Due</TableHead>
              <TableHead>Returned</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-10">
                  <Loader2 className="h-6 w-6 animate-spin mx-auto text-primary" />
                </TableCell>
              </TableRow>
            ) : rentals.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-10 text-muted-foreground">
                  No rentals found for this user.
                </TableCell>
              </TableRow>
            ) : (
              rentals.map((r) => (
                <TableRow key={r.id}>
                  <TableCell className="font-medium">{r.book_title}</TableCell>
                  <TableCell>
                    <Badge variant={
                      r.status === "returned" ? "success" :
                      r.status === "active" && new Date(r.due_at) < new Date() ? "destructive" :
                      r.status === "active" ? "warning" :
                      "default"
                    } className="text-xs">
                      {r.status === "active" && new Date(r.due_at) < new Date() ? "Overdue" : r.status}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {r.fine > 0 ? (
                      <span className="flex items-center gap-1 text-red-400 text-sm font-medium">
                        <DollarSign className="h-3 w-3" />${r.fine.toFixed(2)}
                      </span>
                    ) : (
                      <span className="text-muted-foreground text-sm">-</span>
                    )}
                  </TableCell>
                  <TableCell className="text-sm">{new Date(r.rented_at).toLocaleDateString()}</TableCell>
                  <TableCell className="text-sm">{new Date(r.due_at).toLocaleDateString()}</TableCell>
                  <TableCell className="text-sm">
                    {r.returned_at ? new Date(r.returned_at).toLocaleDateString() : "-"}
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
