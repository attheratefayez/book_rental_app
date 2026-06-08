import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Plus, Pencil, Trash2, Loader2, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { getBooks, deleteBook } from "@/api/books";
import { ROUTES } from "@/lib/constants";
import { toast } from "@/hooks/use-toast";
import type { Book } from "@/types/book";

export function BooksManage() {
  const location = useLocation();
  const isManager = location.pathname.startsWith("/manager");
  const isAdmin = location.pathname.startsWith("/admin");
  const booksNew = isAdmin ? ROUTES.ADMIN_BOOKS_NEW : isManager ? ROUTES.MANAGER_BOOKS_NEW : ROUTES.STAFF_BOOKS_NEW;
  const booksEdit = isAdmin ? ROUTES.ADMIN_BOOKS_EDIT : isManager ? ROUTES.MANAGER_BOOKS_EDIT : ROUTES.STAFF_BOOKS_EDIT;

  const [books, setBooks] = useState<Book[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [authorFilter, setAuthorFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [availableFilter, setAvailableFilter] = useState("all");
  const [isLoading, setIsLoading] = useState(true);

  const perPage = 15;

  const fetchBooks = (p: number) => {
    setIsLoading(true);
    const filters: Record<string, unknown> = { page: p, per_page: perPage };
    if (search) filters.search = search;
    if (authorFilter) filters.author = authorFilter;
    if (categoryFilter) filters.category = categoryFilter;
    if (availableFilter === "yes") filters.available = true;
    getBooks(filters)
      .then((res) => {
        setBooks(res.items);
        setTotal(res.total);
      })
      .catch(() => toast({ title: "Failed to load books", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => { fetchBooks(page); }, [page, authorFilter, categoryFilter, availableFilter]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    fetchBooks(1);
  };

  const handleDelete = async (id: string, title: string) => {
    if (!confirm(`Delete "${title}"? This will hide it from listings.`)) return;
    try {
      await deleteBook(id);
      toast({ title: "Book deleted", description: `"${title}" has been removed.` });
      fetchBooks(page);
    } catch {
      toast({ title: "Failed to delete", variant: "destructive" });
    }
  };

  const totalPages = Math.ceil(total / perPage);

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-primary">Books</h1>
          <p className="text-muted-foreground">{total} books in catalog</p>
        </div>
        <Link to={booksNew}>
          <Button>
            <Plus className="h-4 w-4 mr-2" /> Add Book
          </Button>
        </Link>
      </div>

      <form onSubmit={handleSearch} className="flex flex-wrap gap-3 mb-6">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search by title or author..."
            className="pl-9"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <Input
          placeholder="Filter by author"
          className="max-w-[180px]"
          value={authorFilter}
          onChange={(e) => setAuthorFilter(e.target.value)}
        />
        <Select value={categoryFilter} onValueChange={(v) => { setCategoryFilter(v); setPage(1); }}>
          <SelectTrigger className="w-40">
            <SelectValue placeholder="All categories" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All categories</SelectItem>
            <SelectItem value="fiction">Fiction</SelectItem>
            <SelectItem value="non-fiction">Non-Fiction</SelectItem>
            <SelectItem value="science">Science</SelectItem>
            <SelectItem value="history">History</SelectItem>
            <SelectItem value="technology">Technology</SelectItem>
            <SelectItem value="fantasy">Fantasy</SelectItem>
            <SelectItem value="biography">Biography</SelectItem>
          </SelectContent>
        </Select>
        <Select value={availableFilter} onValueChange={(v) => { setAvailableFilter(v); setPage(1); }}>
          <SelectTrigger className="w-40">
            <SelectValue placeholder="Availability" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All</SelectItem>
            <SelectItem value="yes">Available only</SelectItem>
          </SelectContent>
        </Select>
        <Button type="submit" variant="secondary">Search</Button>
      </form>

      <div className="rounded-lg border bg-card shadow-sm">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Title</TableHead>
              <TableHead>Author</TableHead>
              <TableHead>Categories</TableHead>
              <TableHead>Copies</TableHead>
              <TableHead>Available</TableHead>
              <TableHead className="w-24">Actions</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-10">
                  <Loader2 className="h-6 w-6 animate-spin mx-auto text-primary" />
                </TableCell>
              </TableRow>
            ) : books.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-10 text-muted-foreground">
                  No books found.
                </TableCell>
              </TableRow>
            ) : (
              books.map((book) => (
                <TableRow key={book.id}>
                  <TableCell className="font-medium">{book.title}</TableCell>
                  <TableCell>{book.author}</TableCell>
                  <TableCell>
                    <div className="flex flex-wrap gap-1">
                      {book.categories.map((c) => (
                        <Badge key={c} variant="secondary" className="text-xs">{c}</Badge>
                      ))}
                    </div>
                  </TableCell>
                  <TableCell>{book.total_copies}</TableCell>
                  <TableCell>
                    <Badge variant={book.available_copies > 0 ? "success" : "destructive"} className="text-xs">
                      {book.available_copies}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center gap-1">
                      <Link to={booksEdit.replace(":id", book.id)}>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <Pencil className="h-4 w-4" />
                        </Button>
                      </Link>
                      <Button variant="ghost" size="icon" className="h-8 w-8 text-red-500" onClick={() => handleDelete(book.id, book.title)}>
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>

        {totalPages > 1 && (
          <div className="flex items-center justify-between border-t px-4 py-3">
            <span className="text-sm text-muted-foreground">
              Page {page} of {totalPages}
            </span>
            <div className="flex gap-2">
              <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>
                Previous
              </Button>
              <Button variant="outline" size="sm" disabled={page >= totalPages} onClick={() => setPage(page + 1)}>
                Next
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
