export interface Book {
  id: string;
  title: string;
  author: string;
  isbn: string;
  description: string;
  cover_url?: string;
  categories: string[];
  total_copies: number;
  available_copies: number;
  created_at: string;
  updated_at?: string;
  is_active?: boolean;
}

export interface BookCreateRequest {
  title: string;
  author: string;
  isbn: string;
  description: string;
  cover_url?: string;
  total_copies: number;
  categories: string[];
}

export interface BookUpdateRequest {
  title?: string;
  author?: string;
  isbn?: string;
  description?: string;
  cover_url?: string;
  total_copies?: number;
  available_copies?: number;
  categories?: string[];
}

export interface BookListResponse {
  items: Book[];
  total: number;
  page: number;
  per_page: number;
}

export interface BookFilters {
  search?: string;
  author?: string;
  category?: string;
  available?: boolean;
  isbn?: string;
  page?: number;
  per_page?: number;
}
