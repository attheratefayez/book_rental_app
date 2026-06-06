import apiClient from "./client";
import type { Rental, RentalRequest, RentalListResponse, RentalFilters } from "@/types/rental";

export async function rentBook(data: RentalRequest): Promise<Rental> {
  const res = await apiClient.post("/rentals", data);
  return res.data;
}

export async function returnBook(id: string): Promise<Rental> {
  const res = await apiClient.put(`/rentals/${id}/return`);
  return res.data;
}

export async function getMyRentals(): Promise<RentalListResponse> {
  const res = await apiClient.get("/rentals/my");
  return res.data;
}

export async function getAllRentals(filters?: RentalFilters): Promise<RentalListResponse> {
  const res = await apiClient.get("/rentals", { params: filters });
  return res.data;
}
