-- Stage 7 (ADR-0091): the ingestion-runs admin screen is served by the API on the
-- application login, which Stage 1 withholds from its tables. SELECT only, on the four tables
-- the screen shows; the ingestion pool keeps every write.
DO $$ BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'floatchat_app') THEN
    GRANT SELECT ON app.ingestion_run, app.ingestion_chunk, app.ingestion_event,
      app.ingestion_input TO floatchat_app;
  END IF;
END $$;
