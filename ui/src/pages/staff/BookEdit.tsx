import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getBook, updateBook } from "@/api/books";
import { ROUTES } from "@/lib/constants";
import { toast } from "@/hooks/use-toast";

export function BookEdit() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [form, setForm] = useState({
    title: "",
    author: "",
    isbn: "",
    description: "",
    total_copies: 1,
    categories: "",
  });

  useEffect(() => {
    if (!id) return;
    getBook(id)
      .then((book) => {
        setForm({
          title: book.title,
          author: book.author,
          isbn: book.isbn,
          description: book.description,
          total_copies: book.total_copies,
          categories: book.categories.join(", "),
        });
      })
      .catch(() => navigate(ROUTES.STAFF_BOOKS))
      .finally(() => setIsLoading(false));
  }, [id, navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!id) return;
    setIsSaving(true);
    try {
      await updateBook(id, {
        title: form.title,
        author: form.author,
        isbn: form.isbn,
        description: form.description,
        total_copies: Number(form.total_copies),
        categories: form.categories.split(",").map((c) => c.trim()).filter(Boolean),
      });
      toast({ title: "Book updated!", variant: "success" });
      navigate(ROUTES.STAFF_BOOKS);
    } catch (err: any) {
      toast({ title: "Failed to update", description: err.response?.data?.detail, variant: "destructive" });
    } finally {
      setIsSaving(false);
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
    <div className="max-w-2xl">
      <Button variant="ghost" onClick={() => navigate(ROUTES.STAFF_BOOKS)} className="mb-6">
        <ArrowLeft className="h-4 w-4 mr-2" /> Back to Books
      </Button>

      <Card className="border-0 bg-white shadow-sm">
        <CardHeader>
          <CardTitle className="text-xl">Edit Book</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="title">Title *</Label>
                <Input id="title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
              </div>
              <div className="space-y-2">
                <Label htmlFor="author">Author *</Label>
                <Input id="author" value={form.author} onChange={(e) => setForm({ ...form, author: e.target.value })} required />
              </div>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="isbn">ISBN</Label>
                <Input id="isbn" value={form.isbn} onChange={(e) => setForm({ ...form, isbn: e.target.value })} />
              </div>
              <div className="space-y-2">
                <Label htmlFor="total_copies">Total Copies *</Label>
                <Input id="total_copies" type="number" min={1} value={form.total_copies} onChange={(e) => setForm({ ...form, total_copies: parseInt(e.target.value) || 1 })} required />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="categories">Categories (comma-separated)</Label>
              <Input id="categories" value={form.categories} onChange={(e) => setForm({ ...form, categories: e.target.value })} />
            </div>

            <div className="space-y-2">
              <Label htmlFor="description">Description</Label>
              <textarea
                id="description"
                className="flex min-h-[120px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </div>

            <div className="flex gap-3 pt-4">
              <Button type="submit" disabled={isSaving}>
                {isSaving ? <Loader2 className="h-4 w-4 animate-spin" /> : "Save Changes"}
              </Button>
              <Button type="button" variant="outline" onClick={() => navigate(ROUTES.STAFF_BOOKS)}>
                Cancel
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
