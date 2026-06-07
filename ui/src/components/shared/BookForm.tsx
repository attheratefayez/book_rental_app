import { useState } from "react";
import { ArrowLeft, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Book } from "@/types/book";

interface BookFormProps {
  initialData?: Book;
  onSave: (data: BookFormData) => Promise<void>;
  onCancel: () => void;
  title: string;
  submitLabel: string;
}

export interface BookFormData {
  title: string;
  author: string;
  isbn: string;
  cover_url?: string;
  description: string;
  total_copies: number;
  available_copies: number;
  categories: string[];
}

export function BookForm({ initialData, onSave, onCancel, title, submitLabel }: BookFormProps) {
  const [form, setForm] = useState({
    title: initialData?.title ?? "",
    author: initialData?.author ?? "",
    isbn: initialData?.isbn ?? "",
    cover_url: initialData?.cover_url ?? "",
    description: initialData?.description ?? "",
    total_copies: initialData?.total_copies ?? 1,
    available_copies: initialData?.available_copies ?? initialData?.total_copies ?? 1,
    categories: initialData?.categories.join(", ") ?? "",
  });
  const [isSaving, setIsSaving] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      const total = Number(form.total_copies);
      let available = Number(form.available_copies);
      if (available > total) available = total;
      await onSave({
        ...form,
        total_copies: total,
        available_copies: available,
        cover_url: form.cover_url || undefined,
        categories: form.categories.split(",").map((c) => c.trim()).filter(Boolean),
      });
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="max-w-2xl">
      <Button variant="ghost" onClick={onCancel} className="mb-6">
        <ArrowLeft className="h-4 w-4 mr-2" /> Back to Books
      </Button>

      <Card className="border-0 bg-card shadow-sm">
        <CardHeader>
          <CardTitle className="text-xl">{title}</CardTitle>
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
                <Label htmlFor="cover_url">Cover Image URL</Label>
                <Input id="cover_url" value={form.cover_url} onChange={(e) => setForm({ ...form, cover_url: e.target.value })} />
              </div>
              <div className="space-y-2">
                <Label htmlFor="total_copies">Total Copies</Label>
                <Input id="total_copies" type="number" min={1} value={form.total_copies} onChange={(e) => setForm({ ...form, total_copies: parseInt(e.target.value) || 1 })} required />
              </div>
              <div className="space-y-2">
                <Label htmlFor="available_copies">Available Copies</Label>
                <Input id="available_copies" type="number" min={0} value={form.available_copies} onChange={(e) => setForm({ ...form, available_copies: parseInt(e.target.value) || 0 })} required />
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
              <Button type="submit" disabled={isSaving}>
                {isSaving ? <Loader2 className="h-4 w-4 animate-spin" /> : submitLabel}
              </Button>
              <Button type="button" variant="outline" onClick={onCancel}>
                Cancel
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
