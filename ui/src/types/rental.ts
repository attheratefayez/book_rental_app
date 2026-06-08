export interface Rental {
  id: string;
  user_id: string;
  user_name: string | null;
  book_id: string;
  book_title: string;
  status: "active" | "returned" | "overdue";
  rented_at: string;
  due_at: string;
  returned_at: string | null;
  fine: number;
  fine_paid: boolean;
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

export interface FinePayment {
  id: string;
  rental_id: string;
  amount: number;
  paid_by: string;
  paid_at: string;
  notes: string | null;
  fine_paid: boolean;
}

export interface RentalCheckResponse {
  can_rent: boolean;
  active_count: number;
  max_active: number;
  has_overdue: boolean;
  unpaid_fines: number;
  reason: string;
}
