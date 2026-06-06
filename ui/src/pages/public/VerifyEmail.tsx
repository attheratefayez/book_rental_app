import { useEffect, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { CheckCircle, XCircle, Loader2 } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { verifyEmail } from "@/api/auth";
import { ROUTES } from "@/lib/constants";

export function VerifyEmail() {
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const token = searchParams.get("token");
    if (!token) {
      setStatus("error");
      setMessage("No verification token provided.");
      return;
    }

    verifyEmail({ token })
      .then((res) => {
        setStatus("success");
        setMessage(res.message || "Email verified successfully!");
      })
      .catch((err) => {
        setStatus("error");
        setMessage(err.response?.data?.detail || "Verification failed. The token may be invalid or expired.");
      });
  }, [searchParams]);

  return (
    <Card className="w-full max-w-md bg-card/95 backdrop-blur-xl shadow-2xl border-0 text-center">
      <CardHeader>
        <div className="flex justify-center mb-4">
          {status === "loading" && (
            <Loader2 className="h-16 w-16 animate-spin text-primary" />
          )}
          {status === "success" && (
            <div className="rounded-full bg-emerald-500/20 p-3">
              <CheckCircle className="h-12 w-12 text-emerald-400" />
            </div>
          )}
          {status === "error" && (
            <div className="rounded-full bg-red-500/20 p-3">
              <XCircle className="h-12 w-12 text-red-400" />
            </div>
          )}
        </div>
        <CardTitle className="text-2xl">
          {status === "loading" && "Verifying your email..."}
          {status === "success" && "Email Verified!"}
          {status === "error" && "Verification Failed"}
        </CardTitle>
        <CardDescription className="text-base mt-2">{message}</CardDescription>
      </CardHeader>
      {(status === "success" || status === "error") && (
        <CardContent className="pb-8">
          <Link to={ROUTES.LOGIN}>
            <Button>Go to Login</Button>
          </Link>
        </CardContent>
      )}
    </Card>
  );
}
