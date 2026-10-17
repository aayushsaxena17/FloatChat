import type { SessionOverride } from "../auth/AuthProvider";

/** A signed-in researcher for component tests: no provider round trip (Stage 7). */
export const SESSION: SessionOverride = {
  token: "test-token",
  principal: {
    account_id: "acc-researcher",
    subject: "browser-1",
    role: "researcher",
    email: "researcher@example.org",
    email_verified: true,
    display_name: "Rhea Researcher",
  },
};

export const ADMIN_SESSION: SessionOverride = {
  token: "admin-token",
  principal: {
    account_id: "acc-admin",
    subject: "admin",
    role: "administrator",
    email: "admin@example.org",
    email_verified: true,
    display_name: "Ada Admin",
  },
};
