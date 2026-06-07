import { useNavigate } from "react-router-dom";
import { ROLE_REDIRECTS } from "@/lib/constants";

export function useRedirectByRole() {
  const navigate = useNavigate();

  return (role: string) => {
    if (role in ROLE_REDIRECTS) {
      navigate(ROLE_REDIRECTS[role as keyof typeof ROLE_REDIRECTS], { replace: true });
    }
  };
}
