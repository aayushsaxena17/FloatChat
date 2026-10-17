import { Navigate, useSearchParams } from "react-router";
import { LogIn } from "lucide-react";
import { Button } from "@/components/ui/button";
import { WaveMark } from "../components/WaveMark";
import { useAuth } from "./AuthProvider";

function safeNext(value: string | null): string {
  return value && value.startsWith("/") && !value.startsWith("//")
    ? value
    : "/dashboard";
}

export function LoginPage() {
  const auth = useAuth();
  const [params] = useSearchParams();
  const next = safeNext(params.get("next"));
  if (auth.status === "authenticated") return <Navigate to={next} replace />;
  return (
    <section className="login" aria-labelledby="login-title">
      <div className="login-card">
        <span className="brand-symbol login-mark" aria-hidden="true">
          <WaveMark size={22} />
        </span>
        <h1 id="login-title">Sign in to FloatChat</h1>
        <p className="login-lead">
          Argo float observations of the Indian Ocean, with the coverage and
          provenance behind every number. Sign in with your research account to
          explore, ask questions and run exports.
        </p>
        {auth.status === "loading" ? (
          <p className="login-note" role="status">
            Checking your sign-in…
          </p>
        ) : auth.status === "unconfigured" ? (
          <p className="login-note" role="alert">
            Sign-in is not configured on this server yet. The operator sets the
            login provider in the API configuration.
          </p>
        ) : (
          <>
            <Button
              size="lg"
              className="login-button"
              onClick={() => void auth.signIn(next)}
            >
              <LogIn aria-hidden="true" />
              Sign in
            </Button>
            {auth.status === "error" && auth.problem ? (
              <p className="login-note" role="alert">
                {auth.problem}
              </p>
            ) : null}
            <p className="login-note">
              You will be sent to the sign-in provider and back here. Nothing is
              stored in this browser beyond the current tab.
            </p>
          </>
        )}
      </div>
    </section>
  );
}
