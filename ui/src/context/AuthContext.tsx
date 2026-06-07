import { createContext, useContext, useReducer, useEffect, type ReactNode } from "react";
import type { AuthState, User, Tokens } from "@/types/auth";
import { setTokens, clearTokens, setLogoutHandler } from "@/api/client";
import apiClient from "@/api/client";
import { getProfile } from "@/api/auth";
import { toast } from "@/hooks/use-toast";

type AuthAction =
  | { type: "LOGIN_SUCCESS"; payload: { user: User; tokens: Tokens } }
  | { type: "LOGOUT" }
  | { type: "SET_USER"; payload: User }
  | { type: "SET_LOADING"; payload: boolean };

export function authReducer(state: AuthState, action: AuthAction): AuthState {
  switch (action.type) {
    case "LOGIN_SUCCESS":
      return {
        user: action.payload.user,
        accessToken: action.payload.tokens.access_token,
        refreshToken: action.payload.tokens.refresh_token,
        isAuthenticated: true,
        isLoading: false,
      };
    case "LOGOUT":
      return { user: null, accessToken: null, refreshToken: null, isAuthenticated: false, isLoading: false };
    case "SET_USER":
      return { ...state, user: action.payload, isAuthenticated: true, isLoading: false };
    case "SET_LOADING":
      return { ...state, isLoading: action.payload };
    default:
      return state;
  }
}

const initialState: AuthState = {
  user: null,
  accessToken: null,
  refreshToken: null,
  isAuthenticated: false,
  isLoading: true,
};

interface AuthContextValue {
  state: AuthState;
  loginSuccess: (user: User, tokens: Tokens) => void;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(authReducer, initialState);

  const loginSuccess = (user: User, tokens: Tokens) => {
    setTokens(tokens.access_token, tokens.refresh_token);
    dispatch({ type: "LOGIN_SUCCESS", payload: { user, tokens } });
    localStorage.setItem("refresh_token", tokens.refresh_token);
  };

  const logout = () => {
    clearTokens();
    localStorage.removeItem("refresh_token");
    dispatch({ type: "LOGOUT" });
  };

  const refreshUser = async () => {
    try {
      const user = await getProfile();
      dispatch({ type: "SET_USER", payload: user });
    } catch {
      toast({ title: "Session expired", description: "Please log in again.", variant: "destructive" });
      logout();
    }
  };

  useEffect(() => {
    setLogoutHandler(logout);

    const storedRefresh = localStorage.getItem("refresh_token");
    if (!storedRefresh) {
      dispatch({ type: "SET_LOADING", payload: false });
      return;
    }

    apiClient
      .post("/auth/refresh", { refresh_token: storedRefresh })
      .then((res) => {
        const tokens = res.data as Tokens;
        setTokens(tokens.access_token, tokens.refresh_token);
        localStorage.setItem("refresh_token", tokens.refresh_token);
        return getProfile();
      })
      .then((user) => {
        dispatch({ type: "SET_USER", payload: user });
      })
      .catch(() => {
        clearTokens();
        localStorage.removeItem("refresh_token");
        dispatch({ type: "LOGOUT" });
      });
  }, []);

  return (
    <AuthContext.Provider value={{ state, loginSuccess, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
