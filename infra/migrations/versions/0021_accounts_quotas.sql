-- Stage 7 (ADR-0087, ADR-0088, ADR-0090): the account behind every request, the audit trail
-- of role and quota changes, per-account daily usage, the account on the LLM ledger and the
-- trace context that carries a request across the PostgreSQL queues. Additive; the application
-- login writes the new tables. The existing client_id columns of conversations, jobs and
-- forecasts now hold the account id (ADR-0088): rows written before this migration keep their
-- browser identifiers and are no longer listed.

CREATE TABLE app.account (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  issuer text NOT NULL CHECK (length(issuer) BETWEEN 1 AND 512),
  subject text NOT NULL CHECK (length(subject) BETWEEN 1 AND 256),
  role text NOT NULL DEFAULT 'researcher' CHECK (role IN ('researcher','administrator')),
  email text CHECK (email IS NULL OR length(email) BETWEEN 3 AND 320),
  email_verified boolean NOT NULL DEFAULT false,
  display_name text CHECK (display_name IS NULL OR length(display_name) BETWEEN 1 AND 200),
  quota_overrides jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
  last_seen_at timestamptz NOT NULL DEFAULT clock_timestamp(),
  profile_refreshed_at timestamptz,
  disabled_at timestamptz,
  UNIQUE (issuer, subject)
);
CREATE INDEX account_email ON app.account(lower(email));
CREATE INDEX account_last_seen ON app.account(last_seen_at DESC);

CREATE TABLE app.audit_event (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
  actor_account_id uuid REFERENCES app.account(id),
  target_account_id uuid REFERENCES app.account(id),
  action text NOT NULL CHECK (length(action) BETWEEN 1 AND 64),
  before jsonb NOT NULL DEFAULT '{}'::jsonb,
  after jsonb NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX audit_event_target ON app.audit_event(target_account_id, created_at DESC);

CREATE TABLE app.usage_daily (
  account_id uuid NOT NULL REFERENCES app.account(id),
  day date NOT NULL,
  route_class text NOT NULL CHECK (route_class IN ('interactive','chat','jobs','admin','auth')),
  requests bigint NOT NULL DEFAULT 0 CHECK (requests >= 0),
  rejected bigint NOT NULL DEFAULT 0 CHECK (rejected >= 0),
  llm_tokens bigint NOT NULL DEFAULT 0 CHECK (llm_tokens >= 0),
  jobs_created bigint NOT NULL DEFAULT 0 CHECK (jobs_created >= 0),
  PRIMARY KEY (account_id, day, route_class)
);
CREATE INDEX usage_daily_day ON app.usage_daily(day DESC);

ALTER TABLE app.llm_call ADD COLUMN account_id uuid REFERENCES app.account(id);
CREATE INDEX llm_call_account_day ON app.llm_call(account_id, day);

ALTER TABLE app.analysis_job
  ADD COLUMN trace_context text CHECK (trace_context IS NULL OR length(trace_context) <= 512);
ALTER TABLE app.ingestion_run
  ADD COLUMN trace_context text CHECK (trace_context IS NULL OR length(trace_context) <= 512);

COMMENT ON COLUMN app.chat_conversation.client_id IS 'Stage 7: the owning account id (ADR-0088)';
COMMENT ON COLUMN app.analysis_job.client_id IS 'Stage 7: the owning account id (ADR-0088)';
COMMENT ON COLUMN app.forecast_definition.client_id IS 'Stage 7: the owning account id (ADR-0088)';
COMMENT ON COLUMN app.forecast_run.client_id IS 'Stage 7: the owning account id (ADR-0088)';

REVOKE ALL ON app.account, app.audit_event, app.usage_daily FROM PUBLIC;
DO $$ BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'floatchat_app') THEN
    GRANT SELECT, INSERT, UPDATE, DELETE ON app.account, app.audit_event, app.usage_daily
      TO floatchat_app;
  END IF;
END $$;
