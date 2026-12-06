import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Search } from "lucide-react";
import { formatUtc } from "../catalog/units";
import { DataTable } from "../components/DataTable";
import { Panel } from "../components/Panel";
import { StatusMessage } from "../components/StatusMessage";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { NativeSelect } from "../components/ui/native-select";
import { useAuth } from "../auth/AuthProvider";
import {
  getUsage,
  listAccounts,
  patchAccount,
  type AccountPatch,
  type AccountRecord,
} from "./client";

const QUOTA_FIELDS: [string, string][] = [
  ["interactive_per_minute", "Requests per minute"],
  ["chat_per_minute", "Chat messages per minute"],
  ["jobs_per_minute", "Job requests per minute"],
  ["concurrent_jobs", "Jobs at once"],
  ["llm_tokens_per_day", "Assistant tokens per day"],
  ["time_span_days", "Longest query period (days)"],
  ["area_deg2", "Largest box (square degrees)"],
];

function number(value: unknown): string {
  return typeof value === "number" ? value.toLocaleString("en-GB") : "—";
}

/** Who uses FloatChat, how much, with what role and allowances (PRD 15.2). */
export function UsagePage() {
  const auth = useAuth();
  const [search, setSearch] = useState("");
  const [days, setDays] = useState(30);
  const accounts = useQuery({
    queryKey: ["admin", "accounts", search],
    queryFn: ({ signal }) => listAccounts(search, signal),
  });
  const usage = useQuery({
    queryKey: ["admin", "usage", days],
    queryFn: ({ signal }) => getUsage(days, signal),
  });
  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Usage</h1>
          <p className="page-description">
            Accounts, their roles and allowances, and what the API served over
            the last days. Changes here take effect on the account&apos;s next
            request.
          </p>
        </div>
      </div>
      <Panel
        title="Requests and tokens"
        actions={
          <label className="field-inline">
            Window
            <NativeSelect
              aria-label="Usage window"
              value={days}
              onChange={(event) => setDays(Number(event.target.value))}
            >
              <option value={7}>7 days</option>
              <option value={30}>30 days</option>
              <option value={90}>90 days</option>
            </NativeSelect>
          </label>
        }
      >
        <StatusMessage loading={usage.isPending} error={usage.error}>
          {usage.data ? (
            <>
              <dl className="stat-row" aria-label="Totals">
                {(
                  [
                    ["Requests", usage.data.totals.requests],
                    ["Rejected (429)", usage.data.totals.rejected],
                    ["Assistant tokens", usage.data.totals.llm_tokens],
                    ["Jobs created", usage.data.totals.jobs_created],
                  ] as const
                ).map(([label, value]) => (
                  <div key={label} className="stat">
                    <dt>{label}</dt>
                    <dd>{number(value)}</dd>
                  </div>
                ))}
              </dl>
              <DataTable
                caption={`Daily usage since ${usage.data.since}`}
                columns={[
                  "Day",
                  "Class",
                  "Requests",
                  "Rejected",
                  "Tokens",
                  "Jobs",
                ]}
                rows={usage.data.series.map((row) => [
                  String(row.day),
                  String(row.route_class),
                  Number(row.requests),
                  Number(row.rejected),
                  Number(row.llm_tokens),
                  Number(row.jobs_created),
                ])}
                limit={60}
              />
            </>
          ) : null}
        </StatusMessage>
      </Panel>
      <Panel
        title="Accounts"
        actions={
          <label className="field-inline">
            <Search size={14} aria-hidden="true" />
            <Input
              aria-label="Search accounts"
              placeholder="Email, name or subject"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </label>
        }
      >
        <StatusMessage
          loading={accounts.isPending}
          error={accounts.error}
          empty={
            accounts.data && accounts.data.accounts.length === 0
              ? "No accounts match."
              : false
          }
        >
          <ul className="account-list" aria-label="Accounts">
            {(accounts.data?.accounts ?? []).map((account) => (
              <AccountRow
                key={account.id}
                account={account}
                roles={accounts.data?.roles ?? []}
                self={account.id === auth.principal?.account_id}
              />
            ))}
          </ul>
        </StatusMessage>
      </Panel>
    </>
  );
}

function AccountRow({
  account,
  roles,
  self,
}: {
  account: AccountRecord;
  roles: string[];
  self: boolean;
}) {
  const queryClient = useQueryClient();
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const change = useMutation({
    mutationFn: (body: AccountPatch) => patchAccount(account.id, body),
    onSuccess: () => {
      setEditing(false);
      setDraft({});
      void queryClient.invalidateQueries({ queryKey: ["admin", "accounts"] });
    },
  });
  const name = account.display_name || account.email || account.subject;
  const overrides = account.quota_overrides ?? {};
  const policy = account.policy ?? {};
  const recent = account.usage_7d ?? {};
  const saveOverrides = () => {
    const overrides: Record<string, number> = {};
    for (const [key] of QUOTA_FIELDS) {
      const raw = draft[key] ?? String(overrides[key] ?? "");
      if (raw.trim() !== "") overrides[key] = Number(raw);
    }
    change.mutate({ quota_overrides: overrides });
  };
  return (
    <li className="account-row" data-disabled={account.disabled}>
      <div className="account-main">
        <p className="account-name">
          {name}
          {self ? <span className="account-you"> (you)</span> : null}
          {account.disabled ? (
            <Badge variant="outline" className="badge" data-kind="warning">
              Disabled
            </Badge>
          ) : null}
        </p>
        <p className="account-meta">
          {account.email && account.email !== name ? `${account.email} · ` : ""}
          Last seen{" "}
          {account.last_seen_at
            ? formatUtc(account.last_seen_at)
            : "never"} · {number(recent.requests ?? 0)} requests and{" "}
          {number(recent.llm_tokens ?? 0)} tokens in 7 days
        </p>
      </div>
      <div className="account-controls">
        <label className="field-inline">
          Role
          <NativeSelect
            aria-label={`Role of ${name}`}
            value={account.role}
            disabled={change.isPending}
            onChange={(event) => change.mutate({ role: event.target.value })}
          >
            {roles.map((role) => (
              <option key={role} value={role}>
                {role === "administrator" ? "Administrator" : "Researcher"}
              </option>
            ))}
          </NativeSelect>
        </label>
        <Button
          variant="outline"
          size="sm"
          disabled={change.isPending}
          onClick={() => change.mutate({ disabled: !account.disabled })}
        >
          {account.disabled ? "Enable" : "Disable"}
        </Button>
        <Button
          variant="ghost"
          size="sm"
          aria-expanded={editing}
          onClick={() => setEditing((value) => !value)}
        >
          Allowances
        </Button>
      </div>
      {editing ? (
        <form
          className="account-quotas"
          aria-label={`Allowances of ${name}`}
          onSubmit={(event) => {
            event.preventDefault();
            saveOverrides();
          }}
        >
          {QUOTA_FIELDS.map(([key, label]) => (
            <label key={key} className="field">
              <span>{label}</span>
              <Input
                inputMode="numeric"
                placeholder={String(policy[key] ?? "")}
                value={draft[key] ?? String(overrides[key] ?? "")}
                onChange={(event) =>
                  setDraft((current) => ({
                    ...current,
                    [key]: event.target.value,
                  }))
                }
              />
            </label>
          ))}
          <p className="field-help">
            Empty fields keep the role default shown as placeholder.
          </p>
          <div className="account-quota-actions">
            <Button type="submit" size="sm" disabled={change.isPending}>
              Save allowances
            </Button>
            <Button
              type="button"
              size="sm"
              variant="ghost"
              onClick={() => change.mutate({ quota_overrides: {} })}
            >
              Reset to role defaults
            </Button>
          </div>
        </form>
      ) : null}
      {change.error ? (
        <p className="status" data-kind="error" role="alert">
          {change.error.message}
        </p>
      ) : null}
    </li>
  );
}
