import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ADMIN_SESSION } from "../test/auth";
import { renderWithProviders, stubApi } from "../test/client";

const { UsagePage } = await import("./UsagePage");
const { IngestionPage } = await import("./IngestionPage");

const ACCOUNTS = {
  roles: ["researcher", "administrator"],
  defaults: {
    researcher: { concurrent_jobs: 3 },
    administrator: { concurrent_jobs: 10 },
  },
  accounts: [
    {
      id: "acc-admin",
      subject: "admin",
      role: "administrator",
      email: "admin@example.org",
      display_name: "Ada Admin",
      quota_overrides: {},
      last_seen_at: "2026-10-17T10:00:00Z",
      disabled: false,
      usage_7d: { requests: 12, llm_tokens: 300 },
      usage_30d: { requests: 40, llm_tokens: 900 },
      policy: { concurrent_jobs: 10, interactive_per_minute: 600 },
    },
    {
      id: "acc-r",
      subject: "rhea",
      role: "researcher",
      email: "rhea@example.org",
      display_name: "Rhea Researcher",
      quota_overrides: { concurrent_jobs: 5 },
      last_seen_at: "2026-10-16T09:00:00Z",
      disabled: false,
      usage_7d: { requests: 3, llm_tokens: 0 },
      usage_30d: { requests: 3, llm_tokens: 0 },
      policy: { concurrent_jobs: 5, interactive_per_minute: 120 },
    },
  ],
};
const USAGE = {
  days: 30,
  since: "2026-09-18",
  series: [
    {
      day: "2026-10-17",
      route_class: "interactive",
      requests: 15,
      rejected: 1,
      llm_tokens: 300,
      jobs_created: 2,
    },
  ],
  totals: { requests: 15, rejected: 1, llm_tokens: 300, jobs_created: 2 },
};
const RUNS = {
  runs: [
    {
      id: "11111111-1111-4111-8111-111111111111",
      environment_id: "e",
      mode: "normal",
      state: "complete",
      scheduled: false,
      requested_start: "2026-09-01T00:00:00Z",
      requested_end: "2026-10-01T00:00:00Z",
      created_at: "2026-10-17T08:00:00Z",
      deadline: "2026-10-17T14:00:00Z",
      closed: true,
      termination_reason: null,
      accepted_profiles: 120,
      accepted_levels: 24000,
      http_attempts: 14,
      chunk_counts: { published: 10 },
      job_id: "33333333-3333-4333-8333-333333333333",
      trace_id: "0af7651916cd43dd8448eb211c80319c",
    },
  ],
};

afterEach(() => vi.unstubAllGlobals());

describe("admin pages", () => {
  it("lists accounts with usage and changes a role", async () => {
    const api = stubApi({
      "/v1/admin/accounts": ACCOUNTS,
      "/v1/admin/usage": USAGE,
    });
    renderWithProviders(<UsagePage />, "/admin/usage", ADMIN_SESSION);
    expect(
      await screen.findByRole("heading", { level: 1, name: "Usage" }),
    ).toBeInTheDocument();
    expect(await screen.findByText("Rhea Researcher")).toBeInTheDocument();
    expect(
      screen.getByText("Ada Admin (you)".replace(" (you)", "")),
    ).toBeInTheDocument();
    expect(screen.getByText("Rejected (429)")).toBeInTheDocument();
    const role = screen.getByRole("combobox", {
      name: "Role of Rhea Researcher",
    });
    await userEvent.selectOptions(role, "administrator");
    await waitFor(() => {
      const call = api.fetch.mock.calls.find(
        ([url, init]) =>
          String(url).endsWith("/v1/admin/accounts/acc-r") &&
          init?.method === "PATCH",
      );
      expect(call).toBeDefined();
      expect(JSON.parse(String(call?.[1]?.body))).toEqual({
        role: "administrator",
      });
      expect((call?.[1]?.headers as Record<string, string>).Authorization).toBe(
        "Bearer admin-token",
      );
    });
  });

  it("edits allowances with the role default as placeholder", async () => {
    const api = stubApi({
      "/v1/admin/accounts": ACCOUNTS,
      "/v1/admin/usage": USAGE,
    });
    renderWithProviders(<UsagePage />, "/admin/usage", ADMIN_SESSION);
    await screen.findByText("Rhea Researcher");
    const buttons = screen.getAllByRole("button", { name: "Allowances" });
    await userEvent.click(buttons[1]);
    expect(
      screen.getByRole("form", { name: "Allowances of Rhea Researcher" }),
    ).toBeInTheDocument();
    const jobs = screen.getByLabelText("Jobs at once");
    expect(jobs).toHaveValue("5");
    await userEvent.clear(jobs);
    await userEvent.type(jobs, "2");
    await userEvent.click(
      screen.getByRole("button", { name: "Save allowances" }),
    );
    await waitFor(() => {
      const call = api.fetch.mock.calls.find(
        ([url, init]) =>
          String(url).endsWith("/v1/admin/accounts/acc-r") &&
          init?.method === "PATCH",
      );
      expect(JSON.parse(String(call?.[1]?.body))).toEqual({
        quota_overrides: { concurrent_jobs: 2 },
      });
    });
  });

  it("lists ingestion runs and opens a run", async () => {
    stubApi({
      "/v1/admin/ingestion/runs/1111": {
        run: RUNS.runs[0],
        chunks: [
          {
            id: "c1",
            key: "2026-09:50:10",
            state: "published",
            leaf: true,
            processing_claims: 1,
            publication_attempts: 1,
            reason: null,
            completed_at: "2026-10-17T09:00:00Z",
          },
        ],
        events: [
          {
            sequence: 1,
            chunk_id: "c1",
            occurred_at: "2026-10-17T09:00:00Z",
            old_state: "landed",
            new_state: "published",
            reason: null,
          },
        ],
      },
      "/v1/admin/ingestion/runs": RUNS,
    });
    renderWithProviders(<IngestionPage />, "/admin/ingestion", ADMIN_SESSION);
    expect(
      await screen.findByRole("heading", { level: 1, name: "Ingestion runs" }),
    ).toBeInTheDocument();
    const table = await screen.findByRole("table", { name: "Ingestion runs" });
    expect(table).toHaveTextContent("complete");
    expect(table).toHaveTextContent("0af765191");
    expect(table).toHaveTextContent("10 published");
    await userEvent.click(screen.getByRole("button", { name: /2026/ }));
    expect(await screen.findByText("2026-09:50:10")).toBeInTheDocument();
    expect(screen.getByText(/job 33333333/)).toBeInTheDocument();
  });
});
