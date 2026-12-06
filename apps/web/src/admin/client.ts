// Admin API client (Stage 7, ADR-0091): accounts, usage and ingestion runs. Administrators only;
// the API answers 403 for anyone else and the pages say so.
import { ApiError, buildUrl, CORRELATION_HEADER } from "../api/client";
import type { components } from "../api/schema";
import { authHeaders, notifyUnauthenticated } from "../auth/session";

export type AccountRecord = components["schemas"]["AccountRecord"];
export type AccountList = components["schemas"]["AccountList"];
export type AccountPatch = components["schemas"]["AccountPatch"];
export type UsageReport = components["schemas"]["UsageReport"];
export type IngestionRunList = components["schemas"]["IngestionRunList"];
export type IngestionRunDetail = components["schemas"]["IngestionRunDetail"];

function headers(extra: Record<string, string> = {}): Record<string, string> {
  return { Accept: "application/json", ...authHeaders(), ...extra };
}

async function readJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    if (response.status === 401) notifyUnauthenticated();
    const parsed: unknown = await response.json().catch(() => null);
    const envelope =
      parsed && typeof parsed === "object" && "error" in parsed
        ? (parsed as ApiError["envelope"])
        : null;
    throw new ApiError(
      response.status,
      envelope,
      response.headers.get(CORRELATION_HEADER),
    );
  }
  return (await response.json()) as T;
}

export async function listAccounts(
  search: string,
  signal?: AbortSignal,
): Promise<AccountList> {
  const response = await fetch(
    buildUrl("/admin/accounts", { search: search || undefined, limit: 200 }),
    { headers: headers(), signal },
  );
  return readJson<AccountList>(response);
}

export async function patchAccount(
  id: string,
  body: AccountPatch,
): Promise<AccountRecord> {
  const response = await fetch(
    buildUrl(`/admin/accounts/${encodeURIComponent(id)}`),
    {
      method: "PATCH",
      headers: headers({ "Content-Type": "application/json" }),
      body: JSON.stringify(body),
    },
  );
  return readJson<AccountRecord>(response);
}

export async function getUsage(
  days: number,
  signal?: AbortSignal,
): Promise<UsageReport> {
  const response = await fetch(buildUrl("/admin/usage", { days }), {
    headers: headers(),
    signal,
  });
  return readJson<UsageReport>(response);
}

export async function listIngestionRuns(
  signal?: AbortSignal,
): Promise<IngestionRunList> {
  const response = await fetch(
    buildUrl("/admin/ingestion/runs", { limit: 100 }),
    {
      headers: headers(),
      signal,
    },
  );
  return readJson<IngestionRunList>(response);
}

export async function getIngestionRun(
  id: string,
  signal?: AbortSignal,
): Promise<IngestionRunDetail> {
  const response = await fetch(
    buildUrl(`/admin/ingestion/runs/${encodeURIComponent(id)}`),
    { headers: headers(), signal },
  );
  return readJson<IngestionRunDetail>(response);
}
