import apiClient from "./client";
import type { Book, BookCreateRequest, BookUpdateRequest, BookListResponse, BookFilters } from "@/types/book";

export async function getBooks(filters?: BookFilters): Promise<BookListResponse> {
  const res = await apiClient.get("/books", { params: filters });
  return res.data;
}

export async function getBook(id: string): Promise<Book> {
  const res = await apiClient.get(`/books/${id}`);
  return res.data;
}

export async function createBook(data: BookCreateRequest): Promise<Book> {
  const res = await apiClient.post("/books", data);
  return res.data;
}

export async function updateBook(id: string, data: BookUpdateRequest): Promise<Book> {
  const res = await apiClient.put(`/books/${id}`, data);
  return res.data;
}

export async function deleteBook(id: string): Promise<void> {
  await apiClient.delete(`/books/${id}`);
}
