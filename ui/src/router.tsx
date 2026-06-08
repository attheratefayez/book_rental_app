import { createBrowserRouter, Navigate } from "react-router-dom";
import { PublicLayout } from "@/components/layout/PublicLayout";
import { AuthLayout } from "@/components/layout/AuthLayout";
import { UserLayout } from "@/components/layout/UserLayout";
import { StaffLayout } from "@/components/layout/StaffLayout";
import { ManagerLayout } from "@/components/layout/ManagerLayout";
import { AdminLayout } from "@/components/layout/AdminLayout";
import { ProtectedRoute } from "@/components/shared/ProtectedRoute";
import { ROUTES, ROLES } from "@/lib/constants";

import { Landing } from "@/pages/public/Landing";
import { Login } from "@/pages/public/Login";
import { Signup } from "@/pages/public/Signup";
import { VerifyEmail } from "@/pages/public/VerifyEmail";
import { BookListPage } from "@/pages/public/BookListPage";
import { BookDetailPage } from "@/pages/public/BookDetailPage";

import { UserDashboard } from "@/pages/user/Dashboard";
import { MyRentals } from "@/pages/user/MyRentals";

import { StaffDashboard } from "@/pages/staff/Dashboard";
import { BooksManage } from "@/pages/staff/BooksManage";
import { BookCreate } from "@/pages/staff/BookCreate";
import { BookEdit } from "@/pages/staff/BookEdit";
import { RentalsManage } from "@/pages/staff/RentalsManage";
import { FinesList } from "@/pages/staff/FinesList";

import { ManagerDashboard } from "@/pages/manager/Dashboard";
import { StaffManage } from "@/pages/manager/StaffManage";
import { UserManage } from "@/pages/manager/UserManage";
import { Profile } from "@/pages/shared/Profile";

import { AdminDashboard } from "@/pages/admin/Dashboard";
import { UserRentals } from "@/pages/admin/UserRentals";
import { ConfigPage } from "@/pages/admin/ConfigPage";

import { Kiosk } from "@/pages/kiosk/Kiosk";

export const router = createBrowserRouter([
  // Public routes
  {
    element: <PublicLayout />,
    children: [
      { path: ROUTES.HOME, element: <Landing /> },
      { path: ROUTES.BOOKS, element: <BookListPage /> },
      { path: ROUTES.BOOK_DETAIL, element: <BookDetailPage /> },
    ],
  },

  // Auth routes (no sidebar, centered card layout)
  {
    element: <AuthLayout />,
    children: [
      { path: ROUTES.LOGIN, element: <Login /> },
      { path: ROUTES.SIGNUP, element: <Signup /> },
      { path: ROUTES.VERIFY_EMAIL, element: <VerifyEmail /> },
    ],
  },

  // User routes
  {
    element: <ProtectedRoute allowedRoles={[ROLES.USER]} />,
    children: [
      {
        element: <UserLayout />,
        children: [
          { path: ROUTES.USER_DASHBOARD, element: <UserDashboard /> },
          { path: ROUTES.USER_PROFILE, element: <Profile /> },
          { path: ROUTES.MY_RENTALS, element: <MyRentals /> },
        ],
      },
    ],
  },

  // Staff routes (staff + manager can access)
  {
    element: <ProtectedRoute allowedRoles={[ROLES.STAFF, ROLES.MANAGER]} />,
    children: [
      {
        element: <StaffLayout />,
        children: [
          { path: ROUTES.STAFF_DASHBOARD, element: <StaffDashboard /> },
          { path: ROUTES.STAFF_PROFILE, element: <Profile /> },
          { path: ROUTES.STAFF_BOOKS, element: <BooksManage /> },
          { path: ROUTES.STAFF_BOOKS_NEW, element: <BookCreate /> },
          { path: ROUTES.STAFF_BOOKS_EDIT, element: <BookEdit /> },
          { path: ROUTES.STAFF_RENTALS, element: <RentalsManage /> },
          { path: ROUTES.STAFF_FINES, element: <FinesList /> },
        ],
      },
    ],
  },

  // Manager-only routes
  {
    element: <ProtectedRoute allowedRoles={[ROLES.MANAGER]} />,
    children: [
      {
        element: <ManagerLayout />,
        children: [
          { path: ROUTES.MANAGER_DASHBOARD, element: <ManagerDashboard /> },
          { path: ROUTES.MANAGER_PROFILE, element: <Profile /> },
          { path: ROUTES.MANAGER_BOOKS, element: <BooksManage /> },
          { path: ROUTES.MANAGER_BOOKS_NEW, element: <BookCreate /> },
          { path: ROUTES.MANAGER_BOOKS_EDIT, element: <BookEdit /> },
          { path: ROUTES.MANAGER_RENTALS, element: <RentalsManage /> },
          { path: ROUTES.MANAGER_FINES, element: <FinesList /> },
          { path: ROUTES.MANAGER_STAFF, element: <StaffManage /> },
          { path: ROUTES.MANAGER_USERS, element: <UserManage /> },
          { path: ROUTES.MANAGER_USER_RENTALS, element: <UserRentals /> },
        ],
      },
    ],
  },

  // Admin routes (completely different)
  {
    element: <ProtectedRoute allowedRoles={[ROLES.ADMIN]} />,
    children: [
      {
        element: <AdminLayout />,
        children: [
          { path: ROUTES.ADMIN, element: <AdminDashboard /> },
          { path: ROUTES.ADMIN_BOOKS, element: <BooksManage /> },
          { path: ROUTES.ADMIN_BOOKS_NEW, element: <BookCreate /> },
          { path: ROUTES.ADMIN_BOOKS_EDIT, element: <BookEdit /> },
          { path: ROUTES.ADMIN_RENTALS, element: <RentalsManage /> },
          { path: ROUTES.ADMIN_FINES, element: <FinesList /> },
          { path: ROUTES.ADMIN_USERS, element: <UserManage /> },
          { path: ROUTES.ADMIN_STAFF, element: <StaffManage /> },
          { path: ROUTES.ADMIN_PROFILE, element: <Profile /> },
          { path: ROUTES.ADMIN_CONFIG, element: <ConfigPage /> },
          { path: ROUTES.ADMIN_USER_RENTALS, element: <UserRentals /> },
        ],
      },
    ],
  },

  // Kiosk (all authenticated users)
  {
    element: <ProtectedRoute allowedRoles={[ROLES.USER, ROLES.STAFF, ROLES.MANAGER, ROLES.ADMIN]} />,
    children: [
      { path: ROUTES.KIOSK, element: <Kiosk /> },
    ],
  },

  // Fallback
  { path: "*", element: <Navigate to={ROUTES.HOME} replace /> },
]);
