import type { ComponentType } from "react";
import { Navigate, useSearchParams } from "react-router";
import { LogIn } from "lucide-react";
import { Button } from "@/components/ui/button";
import { WaveMark } from "../components/WaveMark";
import { OceanScene } from "../dashboard/OceanCanvas";
import { useAuth } from "./AuthProvider";

function safeNext(value: string | null): string {
  return value && value.startsWith("/") && !value.startsWith("//")
    ? value
    : "/dashboard";
}

/** Google's "G" in its own colours, as its sign-in branding asks; lucide has no brand marks. */
function GoogleMark() {
  return (
    <svg viewBox="0 0 48 48" width="18" height="18" aria-hidden="true">
      <path
        fill="#EA4335"
        d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"
      />
      <path
        fill="#4285F4"
        d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"
      />
      <path
        fill="#FBBC05"
        d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"
      />
      <path
        fill="#34A853"
        d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"
      />
    </svg>
  );
}

/** Upstream logins the button can name; anything else keeps the plain "Sign in". */
const CONNECTIONS: Record<string, { label: string; mark: ComponentType }> = {
  "google-oauth2": { label: "Continue with Google", mark: GoogleMark },
};

export function LoginPage() {
  const auth = useAuth();
  const [params] = useSearchParams();
  const next = safeNext(params.get("next"));
  if (auth.status === "authenticated") return <Navigate to={next} replace />;
  const upstream = auth.connection ? CONNECTIONS[auth.connection] : undefined;
  const Mark = upstream?.mark;
  return (
    <section className="login" aria-labelledby="login-title">
      <OceanScene />
      <div className="login-card">
        <span className="brand-symbol login-mark" aria-hidden="true">
          <WaveMark size={22} />
        </span>
        <h1 id="login-title">Sign in to FloatChat</h1>
        <p className="login-lead">
          Argo float observations of the Indian Ocean, with the coverage and
          provenance behind every number.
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
            {upstream && Mark ? (
              <button
                type="button"
                className="login-upstream"
                onClick={() => void auth.signIn(next)}
              >
                <Mark />
                {upstream.label}
              </button>
            ) : (
              <Button
                size="lg"
                className="login-button"
                onClick={() => void auth.signIn(next)}
              >
                <LogIn aria-hidden="true" />
                Sign in
              </Button>
            )}
            {auth.status === "error" && auth.problem ? (
              <p className="login-note" role="alert">
                {auth.problem}
              </p>
            ) : null}
          </>
        )}
      </div>
    </section>
  );
}
