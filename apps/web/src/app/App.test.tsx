import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { stubApi } from "../test/client";
import { ADMIN_SESSION, SESSION } from "../test/auth";

vi.mock("../charts/Plot", () => ({ Plot: () => <div data-testid="plot" /> }));
vi.mock("../explorer/MapView", () => ({
  MapView: () => <p role="status">0 profiles plotted</p>,
}));

const { App } = await import("./App");

afterEach(() => {
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

describe("App shell", () => {
  it("redirects the root to the dashboard, reports readiness and cites the data", async () => {
    stubApi({ "/v1/health/ready": { status: "ok" } });
    render(<App session={SESSION} />);
    expect(
      await screen.findByRole("heading", {
        level: 1,
        name: /measured by drifting floats/,
      }),
    ).toBeInTheDocument();
    expect(await screen.findByText("Local services ready")).toBeInTheDocument();
    expect(
      screen.getByRole("navigation", { name: "Primary" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Skip to content" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("contentinfo")).toHaveTextContent(
      "doi:10.17882/42182",
    );
    expect(screen.getByRole("contentinfo")).toHaveTextContent("Natural Earth");
  });

  it("names the stage that delivers a stubbed route", async () => {
    stubApi({ "/v1/health/ready": { status: "ok" } });
    window.history.replaceState(null, "", "/settings");
    render(<App session={SESSION} />);
    expect(
      await screen.findByRole("heading", { level: 1, name: "Settings" }),
    ).toBeInTheDocument();
    expect(screen.getByText(/arrives with Stage 7/)).toBeInTheDocument();
  });

  it("reports unavailable services", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));
    render(<App />);
    expect(
      await screen.findByText("Local services unavailable"),
    ).toBeInTheDocument();
  });

  it("sends anonymous visitors to the sign-in page and keeps their destination", async () => {
    stubApi({
      "/v1/health/ready": { status: "ok" },
      "/v1/auth/config": {
        configured: true,
        issuer: "https://issuer.test",
        client_id: "floatchat-test",
        audience: "floatchat-test",
        scopes: ["openid"],
      },
    });
    window.history.replaceState(null, "", "/chat");
    render(<App />);
    expect(
      await screen.findByRole("heading", {
        level: 1,
        name: "Sign in to FloatChat",
      }),
    ).toBeInTheDocument();
    expect(window.location.pathname).toBe("/login");
    expect(window.location.search).toBe("?next=%2Fchat");
    expect(
      await screen.findByRole("button", { name: "Sign in" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("navigation", { name: "Primary" }),
    ).not.toBeInTheDocument();
  });

  it("offers Google directly when the API names that login", async () => {
    stubApi({
      "/v1/health/ready": { status: "ok" },
      "/v1/auth/config": {
        configured: true,
        issuer: "https://issuer.test",
        client_id: "floatchat-test",
        audience: "https://api.test",
        scopes: ["openid"],
        connection: "google-oauth2",
      },
    });
    window.history.replaceState(null, "", "/login");
    render(<App />);
    expect(
      await screen.findByRole("button", { name: "Continue with Google" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Sign in" }),
    ).not.toBeInTheDocument();
  });

  it("says when sign-in is not configured on the server", async () => {
    stubApi({
      "/v1/health/ready": { status: "ok" },
      "/v1/auth/config": { configured: false },
    });
    window.history.replaceState(null, "", "/login");
    render(<App />);
    expect(
      await screen.findByText(/Sign-in is not configured on this server/),
    ).toBeInTheDocument();
  });

  it("shows the admin links and the account menu to an administrator", async () => {
    stubApi({ "/v1/health/ready": { status: "ok" } });
    window.history.replaceState(null, "", "/admin/usage");
    render(<App session={ADMIN_SESSION} />);
    expect(
      await screen.findByRole("heading", { level: 1, name: "Usage" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ingestion" })).toBeInTheDocument();
    const account = screen.getByRole("button", { name: "Account: Ada Admin" });
    account.click();
    expect(await screen.findByText("Administrator")).toBeInTheDocument();
    expect(
      screen.getByRole("menuitem", { name: "Sign out" }),
    ).toBeInTheDocument();
  });

  it("refuses the admin area to a researcher", async () => {
    stubApi({ "/v1/health/ready": { status: "ok" } });
    window.history.replaceState(null, "", "/admin/usage");
    render(<App session={SESSION} />);
    expect(
      await screen.findByRole("heading", {
        level: 1,
        name: "Administrators only",
      }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("link", { name: "Usage" }),
    ).not.toBeInTheDocument();
  });
});
