import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Search, BookOpen, Users, ImageIcon } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardFooter } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getBooks } from "@/api/books";
import type { Book, BookFilters } from "@/types/book";
import { ROUTES } from "@/lib/constants";
import { toast } from "@/hooks/use-toast";

function BookCover({ coverUrl, title, className = "" }: { coverUrl?: string; title: string; className?: string }) {
  const [showPlaceholder, setShowPlaceholder] = useState(false);
  const imgRef = useRef<HTMLImageElement>(null);

  if (!coverUrl || showPlaceholder) {
    return (
      <div className={`${className} bg-muted flex items-center justify-center rounded-lg`}>
        <ImageIcon className="h-8 w-8 text-muted-foreground/50" />
      </div>
    );
  }

  return (
    <img
      ref={imgRef}
      src={coverUrl}
      alt={title}
      className={`${className} object-cover rounded-lg`}
      onError={() => setShowPlaceholder(true)}
      onLoad={() => {
        if (imgRef.current && imgRef.current.naturalWidth <= 1) {
          setShowPlaceholder(true);
        }
      }}
      loading="lazy"
    />
  );
}

export function BookListPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [books, setBooks] = useState<Book[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState(searchParams.get("search") || "");

  const perPage = 12;

  useEffect(() => {
    const filters: BookFilters = {
      search: searchParams.get("search") || undefined,
      page: parseInt(searchParams.get("page") || "1"),
      per_page: perPage,
    };

    setIsLoading(true);
    getBooks(filters)
      .then((res) => {
        setBooks(res.items);
        setTotal(res.total);
        setPage(res.page);
      })
      .catch(() => toast({ title: "Failed to load books", variant: "destructive" }))
      .finally(() => setIsLoading(false));
  }, [searchParams]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const params = new URLSearchParams();
    if (search.trim()) params.set("search", search.trim());
    params.set("page", "1");
    setSearchParams(params);
  };

  const totalPages = Math.ceil(total / perPage);

  return (
    <div className="container py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-primary mb-2">Browse Books</h1>
        <p className="text-muted-foreground">Discover your next great read from our collection.</p>
      </div>

      <form onSubmit={handleSearch} className="flex gap-3 mb-8">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search by title, author..."
            className="pl-9"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <Button type="submit">Search</Button>
      </form>

      {isLoading ? (
        <div className="flex justify-center py-20">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
        </div>
      ) : books.length === 0 ? (
        <div className="text-center py-20">
          <BookOpen className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">No books found</h3>
          <p className="text-muted-foreground">Try adjusting your search or filters.</p>
        </div>
      ) : (
        <>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {books.map((book) => (
              <Link key={book.id} to={`${ROUTES.BOOKS}/${book.id}`}>
                <Card className="h-full hover:shadow-lg transition-shadow border-0 bg-card cursor-pointer overflow-hidden">
                  <BookCover coverUrl={book.cover_url} title={book.title} className="w-full h-48" />
                  <CardContent className="p-4">
                    <h3 className="font-semibold text-base mb-0.5 line-clamp-1">{book.title}</h3>
                    <p className="text-sm text-muted-foreground mb-2">{book.author}</p>
                    <p className="text-xs text-muted-foreground line-clamp-2 mb-3">
                      {book.description}
                    </p>
                    <div className="flex flex-wrap gap-1">
                      {book.categories.slice(0, 2).map((cat) => (
                        <Badge key={cat} variant="secondary" className="text-xs">
                          {cat}
                        </Badge>
                      ))}
                    </div>
                  </CardContent>
                  <CardFooter className="border-t px-4 py-2.5 flex justify-between text-xs">
                    <span className="flex items-center gap-1 text-muted-foreground">
                      <Users className="h-3 w-3" /> {book.available_copies} / {book.total_copies}
                    </span>
                    <span className={book.available_copies > 0 ? "text-emerald-400 font-medium" : "text-red-500 font-medium"}>
                      {book.available_copies > 0 ? "Available" : "Out of stock"}
                    </span>
                  </CardFooter>
                </Card>
              </Link>
            ))}
          </div>

          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 mt-10">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => {
                  const params = new URLSearchParams(searchParams);
                  params.set("page", String(page - 1));
                  setSearchParams(params);
                }}
              >
                Previous
              </Button>
              <span className="text-sm text-muted-foreground px-4">
                Page {page} of {totalPages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => {
                  const params = new URLSearchParams(searchParams);
                  params.set("page", String(page + 1));
                  setSearchParams(params);
                }}
              >
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
