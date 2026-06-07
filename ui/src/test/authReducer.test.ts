import { describe, it, expect, vi } from "vitest";

vi.mock("@/api/client", () => ({
  setTokens: vi.fn(),
  clearTokens: vi.fn(),
  setLogoutHandler: vi.fn(),
}));

vi.mock("@/api/auth", () => ({
  getProfile: vi.fn(),
}));

describe("authReducer", () => {
  it("LOGIN_SUCCESS sets user, tokens, and isAuthenticated", async () => {
    const { authReducer } = await import("@/context/AuthContext");

    const state = authReducer(
      { user: null, accessToken: null, refreshToken: null, isAuthenticated: false, isLoading: true },
      {
        type: "LOGIN_SUCCESS",
        payload: {
          user: {
            id: "1",
            email: "a@b.com",
            full_name: "A",
            role: "user",
            created_at: "2025-01-01",
            is_verified: true,
          },
          tokens: { access_token: "acc", refresh_token: "ref" },
        },
      },
    );

    expect(state.isAuthenticated).toBe(true);
    expect(state.isLoading).toBe(false);
    expect(state.user?.email).toBe("a@b.com");
    expect(state.accessToken).toBe("acc");
    expect(state.refreshToken).toBe("ref");
  });

  it("LOGOUT clears everything", async () => {
    const { authReducer } = await import("@/context/AuthContext");

    const state = authReducer(
      {
        user: { id: "1", email: "a@b.com", full_name: "A", role: "user", created_at: "", is_verified: true },
        accessToken: "acc",
        refreshToken: "ref",
        isAuthenticated: true,
        isLoading: false,
      },
      { type: "LOGOUT" },
    );

    expect(state.isAuthenticated).toBe(false);
    expect(state.isLoading).toBe(false);
    expect(state.user).toBeNull();
    expect(state.accessToken).toBeNull();
    expect(state.refreshToken).toBeNull();
  });

  it("SET_USER updates user and sets isAuthenticated", async () => {
    const { authReducer } = await import("@/context/AuthContext");

    const state = authReducer(
      { user: null, accessToken: null, refreshToken: null, isAuthenticated: false, isLoading: true },
      {
        type: "SET_USER",
        payload: {
          id: "2",
          email: "b@c.com",
          full_name: "B",
          role: "staff",
          created_at: "",
          is_verified: true,
        },
      },
    );

    expect(state.isAuthenticated).toBe(true);
    expect(state.isLoading).toBe(false);
    expect(state.user?.email).toBe("b@c.com");
    expect(state.user?.role).toBe("staff");
  });

  it("SET_LOADING updates isLoading only", async () => {
    const { authReducer } = await import("@/context/AuthContext");

    const state = authReducer(
      { user: null, accessToken: null, refreshToken: null, isAuthenticated: false, isLoading: true },
      { type: "SET_LOADING", payload: false },
    );

    expect(state.isLoading).toBe(false);
    expect(state.isAuthenticated).toBe(false);
    expect(state.user).toBeNull();
  });
});
