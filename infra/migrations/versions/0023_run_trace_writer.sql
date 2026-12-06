-- Stage 7 (ADR-0090): a run admitted by an export job records the job's trace context. The
-- ingestion pool writes run rows only through functions (Stage 1), so the trace is set by this
-- one, which fills the column once and touches nothing else; the role still has no UPDATE.
CREATE FUNCTION app.set_run_trace(p_run uuid, p_trace text) RETURNS void
LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, app AS $body$
  UPDATE app.ingestion_run SET trace_context = left(p_trace, 512)
  WHERE id = p_run AND trace_context IS NULL;
$body$;
REVOKE ALL ON FUNCTION app.set_run_trace(uuid, text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION app.set_run_trace(uuid, text) TO floatchat_ingestor;
