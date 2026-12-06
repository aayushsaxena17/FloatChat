# FloatChat demo script

A ten-minute walk through what FloatChat does, adapted from PRD §26 to what was built. It works
for a live presentation and for recording the demo video. The point to leave with the audience:
FloatChat is a data platform you can audit, with a conversational interface on top; the answers
come from executed queries, not from the model's memory.

## Before the demo (allow a day)

Some steps take minutes to hours the first time, so prepare them in advance.

1. **Start the full stack with live data and the observability services.** Put
   `ARGOVIS_API_KEY`, `FLOATCHAT_LIVE_INGESTION_ENABLED=true` and `GEMINI_API_KEY` in
   `~/.local/state/FloatChat/development/.env`, then:

   ```bash
   cd ~/FloatChat
   COMPOSE_PROFILES=observability scripts/with_argovis_key.sh python3 -m scripts.dev dev
   ```

   Do not pass `--lean`: it leaves Jaeger and Prometheus out, and step 8 needs them.
2. **Run the ten-year export once beforehand.** The first run of a ten-year Arabian Sea export
   fetched about nine years of data and took hours; later runs reused 94-99% of the stored months
   and took 5-19 minutes ([historical_jobs_2026-10-16](../reports/historical_jobs_2026-10-16.md)).
   Run it the day before so that in the demo the job starts with almost everything already
   stored, and keep one completed job to open in step 6.
3. **Run one forecast** for Arabian Sea temperature so a finished run is ready to open.
4. **Ask the chat question from step 3 once** and check that Gemini answers. If the model is
   rate-limited, switch to `LLM_PROVIDER=offline`; the answer then names the rule-based planner in
   its interpretation panel. Say so out loud rather than hiding it.
5. **Sign in once** with the administrator Google account, and keep a second browser profile
   signed in as a researcher if you want to show the difference in step 8.
6. **Close everything else on the laptop.** The stack needs most of its memory.

## The demo

### 1. Sign in (30 seconds)

Open the login page: FloatChat's own page over the ocean scene. Click **Continue with Google**,
pick the account, and land on the dashboard.

Say: the browser never sees a password; the API checks a signed token on every request, and
roles live in FloatChat's database rather than in the identity provider.

### 2. The dashboard (1 minute)

Show the coverage panel (which months, regions and variables are present, and their QC state),
the profile map and the time-series charts. Point at the provenance line under a chart.

Say: before anyone asks a question, the platform knows exactly what data it holds.

### 3. Filter visually (1 minute)

Choose the Arabian Sea, a date range, 0-100 dbar, temperature and salinity. The map, profile list
and charts update together. Copy the address bar: every filter is in the URL, so the view can be
shared. Open one profile to show temperature and salinity against pressure and the T-S diagram.

### 4. Ask in plain English (2 minutes)

In **Chat**, ask:

> What was the monthly mean salinity in the Arabian Sea in the top 100 dbar in 2024? Show a trend.

Open **How FloatChat interpreted your request**: the period, area, depth range, variables, QC
policy, aggregation, the model and prompt version, and the plan with its hash.

Say: the model writes a structured plan, never SQL. The plan is validated against a schema and
compiled to parameterised SQL. Any number in the written answer must appear in the query result,
or the narrative is dropped and a template answer is shown instead.

### 5. Show provenance (1 minute)

From the answer, show the provenance block: the source, the stored partitions the query read,
the QC policy and the retrieval time. Ask a second question the data cannot answer (a region or
variable FloatChat does not hold) to show that it says so instead of inventing an answer.

### 6. A ten-year export (1.5 minutes)

In the dashboard, set the Arabian Sea and 2015-2025 and choose **Export filtered dataset**
(Parquet or CSV). The request is accepted at once as a job; open **Jobs** and show the progress:
months reused from storage, missing months fetched in chunks, and the browser free the whole
time.

Then open the completed job prepared beforehand: row and profile counts, the SHA-256 checksum,
the manifest with coverage gaps and the Argo and Argovis citations, and the download link that
expires.

Say: rerunning the same export produced a byte-identical file; quarantined months are listed,
not silently skipped.

### 7. A forecast (1.5 minutes)

Open the prepared Arabian Sea temperature forecast: the series definition (monthly,
profile-balanced mean under science-ready QC), the history, the forecast with 80% and 95%
intervals, and the backtest table comparing the seasonal-naive baseline with the SARIMA
candidates (MAE, RMSE, MASE, interval coverage).

Then open a series where the baseline wins, such as Bay of Bengal temperature, and show that the
run is marked experimental instead of publishing a weaker model.

### 8. Operations (1 minute)

- **Admin → Usage:** accounts, roles, quota allowances and daily usage.
- **Admin → Ingestion:** ingestion runs with their chunks and events.
- **Jaeger** (http://localhost:16686): find the trace of the chat request from step 4 and follow
  it from the API through the database.
- **Prometheus** (http://localhost:9090): the alert rules and the request and queue metrics.

If a researcher account is signed in elsewhere, show that it cannot open the admin pages.

## Closing line

FloatChat answers questions about ocean data the way a careful analyst would: it states what it
understood, runs a checked query, shows where every number came from, and says plainly when the
data cannot support an answer.

## Recording notes

- Record at 1920x1080 with the browser at 100% zoom; hide bookmarks and extensions.
- Keep it under three minutes for an application video: steps 1, 3, 4, 6 and 7 are enough.
- Capture the README screenshots during the same session into `docs/images/`:
  `dashboard.png`, `map.png`, `chat.png` (interpretation panel open) and `forecast.png`.
