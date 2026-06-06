import { useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { ROLE_REDIRECTS } from "@/lib/constants";

export function useRedirectByRole() {
  const { state } = useAuth();
  const navigate = useNavigate();

  return () => {
    if (state.user && state.user.role in ROLE_REDIRECTS) {
      navigate(ROLE_REDIRECTS[state.user.role], { replace: true });
    }
  };
}
