export const ROLES = {
  USER: "user",
  STAFF: "staff",
  MANAGER: "manager",
  ADMIN: "admin",
} as const;

export type Role = (typeof ROLES)[keyof typeof ROLES];

export const ROUTES = {
  // Public
  HOME: "/",
  LOGIN: "/login",
  SIGNUP: "/signup",
  VERIFY_EMAIL: "/verify-email",
  BOOKS: "/books",
  BOOK_DETAIL: "/books/:id",

  // User
  USER_DASHBOARD: "/dashboard",
  USER_PROFILE: "/dashboard/profile",
  MY_RENTALS: "/rentals",

  // Staff
  STAFF_DASHBOARD: "/staff/dashboard",
  STAFF_PROFILE: "/staff/profile",
  STAFF_BOOKS: "/staff/books",
  STAFF_BOOKS_NEW: "/staff/books/new",
  STAFF_BOOKS_EDIT: "/staff/books/:id/edit",
  STAFF_RENTALS: "/staff/rentals",
  STAFF_FINES: "/staff/fines",

  // Manager
  MANAGER_DASHBOARD: "/manager/dashboard",
  MANAGER_PROFILE: "/manager/profile",
  MANAGER_BOOKS: "/manager/books",
  MANAGER_BOOKS_NEW: "/manager/books/new",
  MANAGER_BOOKS_EDIT: "/manager/books/:id/edit",
  MANAGER_RENTALS: "/manager/rentals",
  MANAGER_FINES: "/manager/fines",
  MANAGER_STAFF: "/manager/staff",
  MANAGER_USERS: "/manager/users",
  MANAGER_USER_RENTALS: "/manager/users/:userId/rentals",

  // Admin
  ADMIN: "/admin",
  ADMIN_BOOKS: "/admin/books",
  ADMIN_BOOKS_NEW: "/admin/books/new",
  ADMIN_BOOKS_EDIT: "/admin/books/:id/edit",
  ADMIN_RENTALS: "/admin/rentals",
  ADMIN_FINES: "/admin/fines",
  ADMIN_USERS: "/admin/users",
  ADMIN_STAFF: "/admin/staff",
  ADMIN_PROFILE: "/admin/profile",
  ADMIN_CONFIG: "/admin/config",
  ADMIN_USER_RENTALS: "/admin/users/:userId/rentals",

  // Kiosk (all authenticated users)
  KIOSK: "/kiosk",
} as const;

export const ROLE_REDIRECTS: Record<string, string> = {
  [ROLES.USER]: ROUTES.USER_DASHBOARD,
  [ROLES.STAFF]: ROUTES.STAFF_DASHBOARD,
  [ROLES.MANAGER]: ROUTES.MANAGER_DASHBOARD,
  [ROLES.ADMIN]: ROUTES.ADMIN,
};

export const API_BASE = "/api";
