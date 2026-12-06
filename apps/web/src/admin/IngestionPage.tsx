import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { formatUtc } from "../catalog/units";
import { DataTable } from "../components/DataTable";
import { Panel } from "../components/Panel";
import { StatusMessage } from "../components/StatusMessage";
import { Badge } from "../components/ui/badge";
import { getIngestionRun, listIngestionRuns } from "./client";

function stateKind(state: string): string {
  if (state === "complete") return "good";
  if (state === "failed" || state === "quarantined") return "error";
  if (state === "partial") return "warning";
  return "neutral";
}

/** The Stage 1 runs: what was fetched, when, and how it ended (PRD 2.3 operations). */
export function IngestionPage() {
  const runs = useQuery({
    queryKey: ["admin", "ingestion", "runs"],
    queryFn: ({ signal }) => listIngestionRuns(signal),
    refetchInterval: 30_000,
  });
  const [selected, setSelected] = useState<string | null>(null);
  const detail = useQuery({
    queryKey: ["admin", "ingestion", "run", selected],
    queryFn: ({ signal }) => getIngestionRun(selected!, signal),
    enabled: selected !== null,
  });
  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Ingestion runs</h1>
          <p className="page-description">
            Every fetch from the source, daily or on behalf of a job: its
            period, how many profiles it accepted and how it ended. The trace id
            finds the run in Jaeger.
          </p>
        </div>
      </div>
      <Panel title="Runs">
        <StatusMessage
          loading={runs.isPending}
          error={runs.error}
          empty={
            runs.data && runs.data.runs.length === 0 ? "No runs yet." : false
          }
        >
          <table className="data" aria-label="Ingestion runs">
            <thead>
              <tr>
                <th scope="col">Started</th>
                <th scope="col">Period</th>
                <th scope="col">Kind</th>
                <th scope="col">State</th>
                <th scope="col">Profiles</th>
                <th scope="col">Tiles</th>
                <th scope="col">Trace</th>
              </tr>
            </thead>
            <tbody>
              {(runs.data?.runs ?? []).map((run) => (
                <tr key={String(run.id)} aria-selected={selected === run.id}>
                  <td>
                    <button
                      type="button"
                      className="link"
                      onClick={() => setSelected(String(run.id))}
                    >
                      {formatUtc(String(run.created_at))}
                    </button>
                  </td>
                  <td>
                    {String(run.requested_start).slice(0, 10)} to{" "}
                    {String(run.requested_end).slice(0, 10)}
                  </td>
                  <td>
                    {run.job_id
                      ? "job"
                      : run.scheduled
                        ? "daily"
                        : String(run.mode)}
                  </td>
                  <td>
                    <Badge
                      variant="outline"
                      className="badge"
                      data-kind={stateKind(String(run.state))}
                    >
                      {String(run.state)}
                      {run.termination_reason
                        ? ` · ${String(run.termination_reason)}`
                        : ""}
                    </Badge>
                  </td>
                  <td>
                    {Number(run.accepted_profiles).toLocaleString("en-GB")}
                  </td>
                  <td>
                    {Object.entries(
                      (run.chunk_counts ?? {}) as Record<string, number>,
                    )
                      .map(([state, count]) => `${count} ${state}`)
                      .join(", ") || "—"}
                  </td>
                  <td className="mono">
                    {run.trace_id ? String(run.trace_id).slice(0, 12) : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </StatusMessage>
      </Panel>
      {selected ? (
        <Panel title="Run detail">
          <StatusMessage loading={detail.isPending} error={detail.error}>
            {detail.data ? (
              <>
                <p className="mono run-id">
                  {String(detail.data.run.id)}
                  {detail.data.run.job_id
                    ? ` · job ${String(detail.data.run.job_id)}`
                    : ""}
                </p>
                <DataTable
                  caption="Chunks of the run"
                  columns={[
                    "Tile and month",
                    "State",
                    "Claims",
                    "Reason",
                    "Completed",
                  ]}
                  rows={detail.data.chunks
                    .filter((chunk) => chunk.leaf)
                    .map((chunk) => [
                      String(chunk.key),
                      String(chunk.state),
                      Number(chunk.processing_claims),
                      chunk.reason ? String(chunk.reason) : null,
                      chunk.completed_at
                        ? formatUtc(String(chunk.completed_at))
                        : null,
                    ])}
                  limit={200}
                />
                <DataTable
                  caption="Latest events"
                  columns={["When", "From", "To", "Reason"]}
                  rows={detail.data.events.map((event) => [
                    formatUtc(String(event.occurred_at)),
                    event.old_state ? String(event.old_state) : null,
                    String(event.new_state),
                    event.reason ? String(event.reason) : null,
                  ])}
                  limit={50}
                />
              </>
            ) : null}
          </StatusMessage>
        </Panel>
      ) : null}
    </>
  );
}
