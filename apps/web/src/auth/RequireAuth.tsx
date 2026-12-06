import { Navigate, useLocation } from "react-router";
import { useAuth } from "./AuthProvider";

/** Routes behind the login: anonymous visitors go to the login page and come back after. */
export function RequireAuth({ children }: { children: React.ReactNode }) {
  const auth = useAuth();
  const location = useLocation();
  if (auth.status === "authenticated") return <>{children}</>;
  if (auth.status === "loading")
    return (
      <p className="auth-wait" role="status">
        Checking your sign-in…
      </p>
    );
  const next = `${location.pathname}${location.search}`;
  return (
    <Navigate
      to={`/login${next && next !== "/" ? `?next=${encodeURIComponent(next)}` : ""}`}
      replace
    />
  );
}

/** Routes for administrators only; others see a plain refusal, not a blank page. */
export function RequireAdministrator({
  children,
}: {
  children: React.ReactNode;
}) {
  const auth = useAuth();
  if (auth.principal?.role === "administrator") return <>{children}</>;
  return (
    <div className="stub" role="alert">
      <h1>Administrators only</h1>
      <p>
        This area manages accounts, usage and ingestion runs. Your account is a
        researcher account; ask an administrator if you need access.
      </p>
    </div>
  );
}
