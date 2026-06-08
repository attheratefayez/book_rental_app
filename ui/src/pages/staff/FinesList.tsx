import { useEffect, useState } from "react";
import { DollarSign, Loader2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { listFines } from "@/api/rentals";
import { toast } from "@/hooks/use-toast";
import type { FinePayment } from "@/types/rental";

export function FinesList() {
  const [fines, setFines] = useState<FinePayment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  const fetchFines = () => {
    setIsLoading(true);
    const paid = filter === "all" ? undefined : filter === "paid";
    listFines(paid)
      .then(setFines)
      .catch(() => toast({ title: "Failed to load fines", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => { fetchFines(); }, [filter]);

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-primary">Fines Management</h1>
        <p className="text-muted-foreground">View all fines, filter by payment status.</p>
      </div>

      <div className="flex flex-wrap gap-3 mb-6">
        <Select value={filter} onValueChange={(v) => setFilter(v)}>
          <SelectTrigger className="w-40">
            <SelectValue placeholder="All fines" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All fines</SelectItem>
            <SelectItem value="unpaid">Unpaid</SelectItem>
            <SelectItem value="paid">Paid</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <Card className="border-0 bg-card shadow-sm">
        <CardHeader>
          <CardTitle className="text-lg">Fines</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Rental ID</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Processed By</TableHead>
                <TableHead>Notes</TableHead>
                <TableHead>Date</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow>
                  <TableCell colSpan={6} className="text-center py-10">
                    <Loader2 className="h-6 w-6 animate-spin mx-auto text-primary" />
                  </TableCell>
                </TableRow>
              ) : fines.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="text-center py-10 text-muted-foreground">
                    No fines found.
                  </TableCell>
                </TableRow>
              ) : (
                fines.map((f) => (
                  <TableRow key={f.id}>
                    <TableCell className="text-sm font-mono">{f.rental_id.slice(0, 8)}</TableCell>
                    <TableCell>
                      <span className="flex items-center gap-1 text-sm font-medium">
                        <DollarSign className="h-3 w-3" />{f.amount.toFixed(2)}
                      </span>
                    </TableCell>
                    <TableCell>
                      {f.fine_paid ? (
                        <Badge variant="success">Paid</Badge>
                      ) : (
                        <Badge variant="destructive">Unpaid</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-sm">{f.paid_by || "-"}</TableCell>
                    <TableCell className="text-sm text-muted-foreground max-w-xs truncate">{f.notes || "-"}</TableCell>
                    <TableCell className="text-sm">{new Date(f.paid_at).toLocaleDateString()}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
