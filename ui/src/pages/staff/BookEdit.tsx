import { useEffect, useState } from "react";
import { useNavigate, useParams, useLocation } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { getBook, updateBook } from "@/api/books";
import { ROUTES } from "@/lib/constants";
import { BookForm } from "@/components/shared/BookForm";
import type { BookFormData } from "@/components/shared/BookForm";
import { toast } from "@/hooks/use-toast";
import type { Book } from "@/types/book";

export function BookEdit() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const location = useLocation();
  const booksList = location.pathname.startsWith("/admin") ? ROUTES.ADMIN_BOOKS : location.pathname.startsWith("/manager") ? ROUTES.MANAGER_BOOKS : ROUTES.STAFF_BOOKS;
  const [book, setBook] = useState<Book | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    getBook(id)
      .then(setBook)
      .catch(() => navigate(booksList))
      .finally(() => setIsLoading(false));
  }, [id]);

  const handleSave = async (data: BookFormData) => {
    if (!id) return;
    try {
      await updateBook(id, data);
      toast({ title: "Book updated!", variant: "success" });
      navigate(booksList);
    } catch {
      toast({ title: "Failed to update book", variant: "destructive" });
    }
  };

  if (isLoading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <BookForm
      title="Edit Book"
      submitLabel="Save Changes"
      initialData={book ?? undefined}
      onSave={handleSave}
      onCancel={() => navigate(booksList)}
    />
  );
}
