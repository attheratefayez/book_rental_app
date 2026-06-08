import { useEffect, useState } from "react";
import { DollarSign, Loader2, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { getAllRentals, returnBook } from "@/api/rentals";
import { toast } from "@/hooks/use-toast";
import type { Rental, RentalFilters } from "@/types/rental";

export function RentalsManage() {
  const [rentals, setRentals] = useState<Rental[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");

  const fetchRentals = () => {
    setIsLoading(true);
    const filters: RentalFilters = {};
    if (statusFilter && statusFilter !== "all") {
      if (statusFilter === "overdue") {
        filters.overdue = true;
      } else {
        filters.status = statusFilter as Rental["status"];
      }
    }

    getAllRentals(filters)
      .then((res) => setRentals(res.items))
      .catch(() => toast({ title: "Failed to load rentals", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => { fetchRentals(); }, [statusFilter]);

  const handleReturn = async (id: string, bookTitle: string) => {
    if (!confirm(`Mark "${bookTitle}" as returned?`)) return;
    try {
      await returnBook(id);
      toast({ title: "Book returned!", description: `"${bookTitle}" has been processed.`, variant: "success" });
      fetchRentals();
    } catch {
      toast({ title: "Failed to process return", variant: "destructive" });
    }
  };

  const filtered = rentals.filter((r) =>
    !searchQuery || r.book_title.toLowerCase().includes(searchQuery.toLowerCase()),
  );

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
        <h1 className="text-2xl font-bold text-primary">All Rentals</h1>
        <p className="text-muted-foreground">View and manage all rentals across users.</p>
      </div>

      <div className="flex flex-wrap gap-3 mb-6">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search by book title..."
            className="pl-9"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>
        <Select value={statusFilter} onValueChange={(v) => setStatusFilter(v)}>
          <SelectTrigger className="w-40">
            <SelectValue placeholder="All statuses" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All statuses</SelectItem>
            <SelectItem value="active">Active</SelectItem>
            <SelectItem value="returned">Returned</SelectItem>
            <SelectItem value="overdue">Overdue</SelectItem>
          </SelectContent>
        </Select>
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
              <TableHead className="w-28">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-10">
                  <Loader2 className="h-6 w-6 animate-spin mx-auto text-primary" />
                </TableCell>
              </TableRow>
            ) : filtered.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-10 text-muted-foreground">
                  No rentals found.
                </TableCell>
              </TableRow>
            ) : (
              filtered.map((rental) => (
                <TableRow key={rental.id}>
                  <TableCell className="font-medium">{rental.book_title}</TableCell>
                  <TableCell>{statusBadge(rental.status)}</TableCell>
                  <TableCell>
                    {rental.fine > 0 ? (
                      <span className="flex items-center gap-1 text-red-400 text-sm font-medium">
                        <DollarSign className="h-3 w-3" />${rental.fine.toFixed(2)}
                      </span>
                    ) : (
                      <span className="text-muted-foreground text-sm">-</span>
                    )}
                  </TableCell>
                  <TableCell className="text-sm">{new Date(rental.rented_at).toLocaleDateString()}</TableCell>
                  <TableCell className="text-sm">{new Date(rental.due_at).toLocaleDateString()}</TableCell>
                  <TableCell className="text-sm">
                    {rental.returned_at ? new Date(rental.returned_at).toLocaleDateString() : "-"}
                  </TableCell>
                  <TableCell>
                    {(rental.status === "active" || rental.status === "overdue") && (
                      <Button size="sm" variant="outline" onClick={() => handleReturn(rental.id, rental.book_title)}>
                        Return
                      </Button>
                    )}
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
