// The signed-in session as the API clients see it (Stage 7, ADR-0087): one module-level access
// token that every fetch helper attaches as a bearer, and a signal for 401 answers so the
// provider can send the user back to the login page. React state lives in AuthProvider.
import type { components } from "../api/schema";

export type Principal = components["schemas"]["Me"];
export type AuthConfig = components["schemas"]["AuthConfig"];

let accessToken: string | null = null;
const unauthenticatedListeners = new Set<() => void>();

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export function getAccessToken(): string | null {
  return accessToken;
}

/** Headers for an authenticated request; empty when nobody is signed in. */
export function authHeaders(): Record<string, string> {
  return accessToken ? { Authorization: `Bearer ${accessToken}` } : {};
}

export function onUnauthenticated(listener: () => void): () => void {
  unauthenticatedListeners.add(listener);
  return () => {
    unauthenticatedListeners.delete(listener);
  };
}

/** Called by the clients when the API answers 401: the token is gone or no longer valid. */
export function notifyUnauthenticated(): void {
  for (const listener of unauthenticatedListeners) listener();
}

export function initialsOf(principal: Principal | null | undefined): string {
  const source = principal?.display_name || principal?.email || "?";
  const parts = source
    .replace(/@.*$/, "")
    .split(/[\s._-]+/)
    .filter(Boolean);
  return parts
    .slice(0, 2)
    .map((part) => part[0]!.toUpperCase())
    .join("");
}
