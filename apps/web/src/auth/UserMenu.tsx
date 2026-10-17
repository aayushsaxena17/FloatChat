import { useEffect, useRef, useState } from "react";
import { LogOut, ShieldCheck } from "lucide-react";
import { useAuth } from "./AuthProvider";
import { initialsOf } from "./session";

/** Who is signed in, their role, and the way out. */
export function UserMenu() {
  const auth = useAuth();
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const close = (event: MouseEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("mousedown", close);
      document.removeEventListener("keydown", escape);
    };
  }, [open]);
  if (auth.status !== "authenticated" || !auth.principal) return null;
  const principal = auth.principal;
  const name = principal.display_name || principal.email || principal.subject;
  return (
    <div className="user-menu" ref={root}>
      <button
        type="button"
        className="user-button"
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label={`Account: ${name}`}
        onClick={() => setOpen((value) => !value)}
      >
        <span className="user-avatar" aria-hidden="true">
          {initialsOf(principal)}
        </span>
      </button>
      {open ? (
        <div className="user-panel" role="menu" aria-label="Account">
          <p className="user-name">{name}</p>
          {principal.email && principal.email !== name ? (
            <p className="user-email">{principal.email}</p>
          ) : null}
          <p className="user-role">
            {principal.role === "administrator" ? (
              <ShieldCheck size={14} aria-hidden="true" />
            ) : null}
            {principal.role === "administrator"
              ? "Administrator"
              : "Researcher"}
          </p>
          <button
            type="button"
            role="menuitem"
            className="user-signout"
            onClick={() => void auth.signOut()}
          >
            <LogOut size={14} aria-hidden="true" />
            Sign out
          </button>
        </div>
      ) : null}
    </div>
  );
}
