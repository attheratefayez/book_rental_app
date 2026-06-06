# UI Architecture

## Component Tree

```
<App>
  <QueryClientProvider>
    <AuthProvider>
      <RouterProvider>
        <PublicLayout>
          ├── Landing (hero, features, CTA)
          ├── BookListPage (search, grid, pagination)
          └── BookDetailPage (details, rent form)
        </PublicLayout>

        <AuthLayout>
          ├── Login
          ├── Signup
          └── VerifyEmail
        </AuthLayout>

        <ProtectedRoute> → <UserLayout>
          ├── UserDashboard (stats, active rentals, book recommendations)
          └── MyRentals (rental history table)
        </ProtectedRoute>

        <ProtectedRoute> → <StaffLayout>
          ├── StaffDashboard (system stats)
          ├── BooksManage (book table, search, CRUD)
          ├── BookCreate (form)
          ├── BookEdit (form)
          └── RentalsManage (all rentals, return processing)
        </ProtectedRoute>

        <ProtectedRoute> → <ManagerLayout>
          ├── ManagerDashboard (extended stats, services)
          └── StaffManage (staff table, create/deactivate dialog)
        </ProtectedRoute>

        <ProtectedRoute> → <AdminLayout>
          └── AdminDashboard (dark panel, system overview, services, events)
        </ProtectedRoute>
      </RouterProvider>
      <Toaster />
    </AuthProvider>
  </QueryClientProvider>
</App>
```

## Data Flow

```
Pages → API functions (api/*.ts) → Axios client (api/client.ts)
  → Interceptor adds JWT → Nginx proxy → Backend API
  → Response → TanStack Query cache → UI updates

Auth Flow:
  Login form → api/auth.ts → loginSuccess() → AuthContext
    → Tokens stored in memory + refresh_token in localStorage
    → ProtectedRoute reads AuthContext → allows/redirects
    → Axios interceptor reads AuthContext tokens
```

## Route Protection

```
ProtectedRoute:
  ├── isLoading → show spinner
  ├── !isAuthenticated → redirect to /login (preserve from location)
  ├── allowedRoles && user.role not in allowedRoles → redirect to /
  └── allowedRoles && user.role allowed → render <Outlet />
```

## Layout Hierarchy

| Layout | Sidebar | Header | Background |
|--------|---------|--------|------------|
| PublicLayout | None | Top nav with search + auth | Cream, hero gradient |
| AuthLayout | None | None | Dark gradient + dot pattern |
| UserLayout | Dashboard, Browse, My Rentals | User name + avatar | Light muted |
| StaffLayout | Dashboard, Books, Rentals | Staff badge + avatar | Light muted |
| ManagerLayout | + Staff mgmt | Manager badge + avatar | Light muted |
| AdminLayout | Overview, Monitoring, Users, Books, Settings | Compact top bar | Dark theme + gold pattern |

## CSS Architecture

```
index.css
├── @tailwind base/components/utilities
├── :root CSS variables (light theme)
├── .dark CSS variables (dark theme)
├── Utility classes:
│   ├── .bg-hero-gradient       (indigo → amber)
│   ├── .bg-auth-gradient       (dark indigo gradient)
│   ├── .bg-admin-gradient      (dark theme gradient)
│   ├── .pattern-dots           (dot grid overlay)
│   ├── .pattern-books          (book stack SVG pattern)
│   ├── .pattern-admin          (gold dot grid)
│   ├── .glass-card             (frosted glass light)
│   └── .glass-card-dark        (frosted glass dark)
└── Base styles (body, fonts)
```

## State Management

- **Auth state**: React Context + useReducer (AuthContext)
- **Server state**: TanStack Query (React Query) for all API data
  - Auto-caching, background refetch, stale-while-revalidate
- **UI state**: Local useState for forms, dialogs, filters
- **Toast notifications**: Custom hook (use-toast) based on Radix Toast

## Backend Integration

The frontend communicates with the backend through Nginx's reverse proxy:

1. Browser sends request to `http://localhost/api/books`
2. Nginx receives it, matches `/api/` location block
3. Nginx proxies to `http://backend:8000/books`
4. Backend responds, Nginx returns response to browser

This setup:
- Eliminates CORS issues entirely
- No need to configure CORS on the backend
- Works seamlessly in both development and production
- Single port exposed (80) for the entire application
