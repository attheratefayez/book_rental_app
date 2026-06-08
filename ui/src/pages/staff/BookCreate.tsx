import { useNavigate, useLocation } from "react-router-dom";
import { createBook } from "@/api/books";
import { ROUTES } from "@/lib/constants";
import { BookForm } from "@/components/shared/BookForm";
import type { BookFormData } from "@/components/shared/BookForm";
import { toast } from "@/hooks/use-toast";

export function BookCreate() {
  const navigate = useNavigate();
  const location = useLocation();
  const booksList = location.pathname.startsWith("/admin") ? ROUTES.ADMIN_BOOKS : location.pathname.startsWith("/manager") ? ROUTES.MANAGER_BOOKS : ROUTES.STAFF_BOOKS;

  const handleSave = async ({ available_copies: _, ...data }: BookFormData) => {
    try {
      await createBook(data);
      toast({ title: "Book created!", variant: "success" });
      navigate(booksList);
    } catch {
      toast({ title: "Failed to create book", variant: "destructive" });
    }
  };

  return (
    <BookForm
      title="Add New Book"
      submitLabel="Create Book"
      onSave={handleSave}
      onCancel={() => navigate(booksList)}
    />
  );
}
