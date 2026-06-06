import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowLeft, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { createBook } from "@/api/books";
import { ROUTES } from "@/lib/constants";
import { toast } from "@/hooks/use-toast";

export function BookCreate() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: "",
    author: "",
    isbn: "",
    description: "",
    total_copies: 1,
    categories: "",
  });
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      await createBook({
        ...form,
        total_copies: Number(form.total_copies),
        categories: form.categories.split(",").map((c) => c.trim()).filter(Boolean),
      });
      toast({ title: "Book created!", variant: "success" });
      navigate(ROUTES.STAFF_BOOKS);
    } catch (err: any) {
      toast({ title: "Failed to create", description: err.response?.data?.detail, variant: "destructive" });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-2xl">
      <Button variant="ghost" onClick={() => navigate(ROUTES.STAFF_BOOKS)} className="mb-6">
        <ArrowLeft className="h-4 w-4 mr-2" /> Back to Books
      </Button>

      <Card className="border-0 bg-white shadow-sm">
        <CardHeader>
          <CardTitle className="text-xl">Add New Book</CardTitle>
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
              <Input id="categories" placeholder="sci-fi, adventure, fantasy" value={form.categories} onChange={(e) => setForm({ ...form, categories: e.target.value })} />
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
              <Button type="submit" disabled={isLoading}>
                {isLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : "Create Book"}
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
