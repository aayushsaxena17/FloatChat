// Login state for the whole app (Stage 7, ADR-0087). The provider named by GET /v1/auth/config
// is used with Authorization Code + PKCE through oidc-client-ts; the user and tokens live in
// the tab's sessionStorage and renew through refresh-token rotation. After the token arrives,
// GET /v1/auth/me supplies the account and role the API decided on.
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { UserManager, WebStorageStateStore, type User } from "oidc-client-ts";
import { ApiError, getAuthConfig, getMe } from "../api/client";
import {
  notifyUnauthenticated,
  onUnauthenticated,
  setAccessToken,
  type AuthConfig,
  type Principal,
} from "./session";

export type AuthStatus =
  | "loading"
  | "unconfigured"
  | "anonymous"
  | "authenticated"
  | "error";

export interface AuthState {
  status: AuthStatus;
  principal: Principal | null;
  /** Set when status is "error": what went wrong, in plain words. */
  problem: string | null;
  /** The upstream login the sign-in button goes to, when the API names one. */
  connection: string | null;
  signIn: (returnTo?: string) => Promise<void>;
  signOut: () => Promise<void>;
}

/** A ready-made session for tests and previews: no provider round trip. */
export interface SessionOverride {
  principal: Principal;
  token: string;
}

const AuthContext = createContext<AuthState | null>(null);

export function useAuth(): AuthState {
  const value = useContext(AuthContext);
  if (value === null) throw new Error("useAuth needs an AuthProvider above it");
  return value;
}

function userManagerFor(config: AuthConfig): UserManager {
  if (!config.issuer || !config.client_id)
    throw new Error("login provider configuration is incomplete");
  const origin = window.location.origin;
  const extra: Record<string, string> = {};
  // Auth0 issues a verifiable JWT only when the API identifier is asked for; Dex names the
  // client itself as the audience and needs nothing extra.
  if (config.audience && config.audience !== config.client_id)
    extra.audience = config.audience;
  // One upstream login named by the API skips the provider's own page (ADR-0092): Auth0 goes
  // straight to Google's account chooser for "google-oauth2".
  if (config.connection) extra.connection = config.connection;
  return new UserManager({
    authority: config.issuer,
    client_id: config.client_id,
    redirect_uri: origin,
    post_logout_redirect_uri: origin,
    response_type: "code",
    scope: (config.scopes ?? ["openid", "profile", "email"]).join(" "),
    extraQueryParams: extra,
    automaticSilentRenew: true,
    monitorSession: false,
    loadUserInfo: false,
    userStore: new WebStorageStateStore({ store: window.sessionStorage }),
    stateStore: new WebStorageStateStore({ store: window.sessionStorage }),
  });
}

function isCallback(): boolean {
  const params = new URLSearchParams(window.location.search);
  return params.has("state") && (params.has("code") || params.has("error"));
}

// The provider's answer is consumed once per page load: React StrictMode runs effects twice
// in development, and the second run must not report "no matching state" for a code the
// first run already exchanged.
let callbackExchange: Promise<User | null> | null = null;

function exchangeCallback(um: UserManager, url: string): Promise<User | null> {
  if (callbackExchange === null)
    callbackExchange = um.signinCallback(url).then((user) => user ?? null);
  return callbackExchange;
}

// The provider sits above the router, so it cannot navigate through it. replaceState alone
// changes the address bar without telling BrowserRouter, which then keeps showing the page the
// index route already redirected to; the popstate event makes it read the new address.
function replaceLocation(path: string): void {
  window.history.replaceState(null, "", path);
  window.dispatchEvent(new PopStateEvent("popstate"));
}

function usable(user: User | null): user is User {
  return user !== null && !user.expired && Boolean(user.access_token);
}

export function AuthProvider({
  children,
  session,
}: {
  children: ReactNode;
  session?: SessionOverride;
}) {
  const [status, setStatus] = useState<AuthStatus>(() => {
    // Before any child renders, so the first queries already carry the bearer.
    if (session) setAccessToken(session.token);
    return session ? "authenticated" : "loading";
  });
  const [principal, setPrincipal] = useState<Principal | null>(
    session?.principal ?? null,
  );
  const [problem, setProblem] = useState<string | null>(null);
  const [connection, setConnection] = useState<string | null>(null);
  // Read before any child renders: the index route navigates away from "/" in the same
  // commit, which would drop the provider's code and state from the address bar.
  const [callbackUrl] = useState(() =>
    typeof window !== "undefined" && isCallback() ? window.location.href : null,
  );
  const manager = useRef<UserManager | null>(null);

  const adopt = useCallback(async (user: User | null) => {
    if (!usable(user)) {
      setAccessToken(null);
      setPrincipal(null);
      setStatus("anonymous");
      return;
    }
    setAccessToken(user.access_token);
    try {
      setPrincipal(await getMe());
      setStatus("authenticated");
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        setAccessToken(null);
        setPrincipal(null);
        setStatus("anonymous");
        return;
      }
      setProblem(
        error instanceof ApiError
          ? error.message
          : "The API could not be reached.",
      );
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    if (session) {
      setAccessToken(session.token);
      return () => setAccessToken(null);
    }
    let disposed = false;
    let detach: (() => void) | undefined;
    (async () => {
      let config: AuthConfig;
      try {
        config = await getAuthConfig();
      } catch {
        if (!disposed) {
          setProblem("The API could not be reached.");
          setStatus("error");
        }
        return;
      }
      if (!config.configured) {
        if (!disposed) setStatus("unconfigured");
        return;
      }
      if (!disposed) setConnection(config.connection ?? null);
      const um = userManagerFor(config);
      manager.current = um;
      const onLoaded = (user: User) => void adopt(user);
      const onUnloaded = () => void adopt(null);
      um.events.addUserLoaded(onLoaded);
      um.events.addUserUnloaded(onUnloaded);
      um.events.addAccessTokenExpired(onUnloaded);
      um.events.addSilentRenewError(onUnloaded);
      detach = () => {
        um.events.removeUserLoaded(onLoaded);
        um.events.removeUserUnloaded(onUnloaded);
        um.events.removeAccessTokenExpired(onUnloaded);
        um.events.removeSilentRenewError(onUnloaded);
      };
      try {
        if (callbackUrl !== null) {
          const user = await exchangeCallback(um, callbackUrl);
          const returnTo =
            typeof user?.state === "string" && user.state.startsWith("/")
              ? user.state
              : "/dashboard";
          replaceLocation(returnTo);
          if (!disposed) await adopt(user);
          return;
        }
        const user = await um.getUser();
        if (!disposed) await adopt(user);
      } catch (error) {
        if (disposed) return;
        replaceLocation("/login");
        setProblem(
          error instanceof Error && error.message
            ? `Sign-in did not complete: ${error.message}`
            : "Sign-in did not complete.",
        );
        setStatus("error");
      }
    })();
    return () => {
      disposed = true;
      detach?.();
    };
  }, [adopt, session, callbackUrl]);

  useEffect(
    () =>
      onUnauthenticated(() => {
        setAccessToken(null);
        setPrincipal(null);
        setStatus((current) =>
          current === "unconfigured" ? current : "anonymous",
        );
      }),
    [],
  );

  const signIn = useCallback(async (returnTo?: string) => {
    const um = manager.current;
    if (!um) return;
    const target =
      returnTo && returnTo.startsWith("/") && !returnTo.startsWith("/login")
        ? returnTo
        : "/dashboard";
    await um.signinRedirect({ state: target });
  }, []);

  const signOut = useCallback(async () => {
    const um = manager.current;
    setAccessToken(null);
    setPrincipal(null);
    setStatus("anonymous");
    if (!um) return;
    const metadata = await um.metadataService.getMetadata().catch(() => null);
    if (metadata?.end_session_endpoint) {
      await um.signoutRedirect();
    } else {
      await um.removeUser();
    }
  }, []);

  const value = useMemo<AuthState>(
    () => ({ status, principal, problem, connection, signIn, signOut }),
    [status, principal, problem, connection, signIn, signOut],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export { notifyUnauthenticated };
