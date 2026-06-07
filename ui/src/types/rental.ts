export interface Rental {
  id: string;
  book_id: string;
  book_title: string;
  status: "active" | "returned" | "overdue";
  rented_at: string;
  due_at: string;
  returned_at: string | null;
  fine: number;
}

export interface RentalRequest {
  book_id: string;
  days: number;
}

export interface RentalListResponse {
  items: Rental[];
}

export interface RentalFilters {
  status?: "active" | "returned" | "overdue";
  user_id?: string;
  overdue?: boolean;
}
