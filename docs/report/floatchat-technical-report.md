# FloatChat: asking questions of Argo ocean data in plain language

Technical report, 7 December 2026. Repository: https://github.com/aayushsaxena17/FloatChat

Every measured result below is copied from a committed file in `reports/` or `eval/`, named
next to the table or paragraph that uses it. No result was typed from memory or rounded by hand.

## 1. Problem

Thousands of Argo floats drift through the world ocean. Each one repeatedly dives to about
2000 dbar (roughly 2000 m) and reports temperature, salinity and pressure on the way up.
The data are free, but using them is not easy. A researcher who wants "the mean temperature
of the upper 100 m of the Arabian Sea each month of 2024" has to find the right data service,
learn its query parameters, download NetCDF or JSON, decide which quality-control flags to
trust, handle profiles that cross the edge of the region, average over depth without bias
towards densely sampled levels, and keep a record of all of it so the number can be reproduced.

FloatChat answers that kind of question directly. A user types it, or sets it with filters on
a map; the system turns it into a structured query plan, shows the plan, runs it and returns
a table, chart or map with a statement of what data were and were not available. It also
exports the data behind any answer and fits simple statistical forecasts to regional monthly
series. It covers the Indian Ocean and its named seas, and the core variables
(temperature, salinity, pressure).

Three requirements shaped the design:

1. **No silent answers.** A language model must never write SQL or invent numbers. It may only
   propose a plan in a fixed schema, which the system validates and executes itself.
2. **Honest coverage.** If part of the requested region or period is missing, the answer says
   which months and areas, rather than averaging over whatever happened to be present.
3. **Reproducibility.** Every result and export records the data snapshot and the policy that
   produced it, and a repeated request returns the same bytes.

The project began as a hackathon prototype and was rebuilt in eight stages, each with a written
plan, a gate review and architecture decision records (93 ADRs in `DECISIONS.md`).

## 2. System

![The dashboard: Indian Ocean map of float positions with filters, monthly series and a selected profile.](../images/dashboard.png)

*Figure 1. The dashboard on the development stack (screenshot, 6 December 2026).*

| Component | What it does |
|---|---|
| Web app (React, TypeScript, MapLibre, Plotly) | Dashboard with map, filters and charts; chat; export and forecast jobs; admin screens. |
| API (FastAPI) | Validates plans, routes them to a query engine, enforces quotas, serves signed downloads. |
| Plan validator and compiler | Checks each plan against limits (area, period, depth, row count) and compiles it to parameterised SQL. No model output reaches the database as text. |
| PostgreSQL 17 with PostGIS and pgvector | Recent months for selective and spatial queries; coverage catalogue; job and ingestion queues; retrieval corpus. |
| DuckDB over Parquet in MinIO | Column scans over every stored month, for large aggregates and exports. |
| Workers | Acquire and process Argo profiles from Argovis; run export and forecast jobs. |
| Sign-in | OpenID Connect with PKCE (Auth0 with Google in use, Dex for development); roles are kept in FloatChat's own database. |
| Telemetry | OpenTelemetry traces and metrics to Jaeger and Prometheus. |

**From question to answer.** The planner (Gemini, or a deterministic rule-based planner when no
model key is configured) receives the question with retrieved metadata, such as region
definitions, variable descriptions and example plans. It returns either a plan or a clarifying
question. The plan names a time range, a geography (named region, bounding box or point and
radius), a depth range, variables, a quality-control policy, an operation (list profiles,
nearest floats, aggregate, depth bins) and a presentation. The validator rejects plans that are
out of scope or too large. The router then sends small, selective plans to PostgreSQL and large
aggregates to DuckDB, and the answer states which months and area tiles contributed.

**Ingestion.** Data are fetched from the Argovis API by month and 10° area tile. A worker
records every fetch, checks each profile against a source policy, and publishes accepted
profiles to PostgreSQL and as Parquet parts in one verified step. The source policy is strict:
if the upstream service attaches a data warning to a month-tile, that whole slot is quarantined
rather than partly used. A coverage catalogue records exactly which slot, variable and QC state
is present.

**Jobs.** Long exports and forecasts run as jobs. The job planner reuses every month-tile already
stored and fetches only the gaps, so repeated or overlapping requests get cheaper. PostgreSQL
serves as the work queue (`SELECT … FOR UPDATE SKIP LOCKED` with leases), so a worker that dies
is replaced without repeating finished chunks.

**Forecasts.** For a regional monthly series, the system backtests seasonal-naive and SARIMA
candidates. It publishes a model only if it beats the baseline by a margin and passes residual
diagnostics. Otherwise it keeps the baseline or refuses to forecast, and says why.

## 3. Evaluation method

The project defined four research questions at the start (PRD §30.1):

- **RQ1:** how accurately does a language model grounded with metadata retrieval turn
  oceanographic questions into a valid query plan?
- **RQ2:** does retrieval improve on a schema-only prompt, and do curated examples add more?
- **RQ3:** for which regional series do SARIMA models beat a seasonal-naive baseline out of
  sample?
- **RQ4:** what latency do the PostgreSQL and Parquet tiers give for representative queries?

**Question-to-plan benchmark (RQ1, RQ2).** The benchmark in `eval/golden/` holds 61 development
questions, used for tuning, and 121 held-out test questions, the only ones reported. They cover
11 categories, including named regions, date phrases, depth filters, dateline-crossing
longitudes, nearest-float queries, original versus adjusted values, and attempts to push the
system out of scope. Each item has a gold plan, or the marker "clarify" where the question is
ambiguous. The harness scores:

- **Kind accuracy:** plan versus clarification.
- **Exact plan match.**
- **Field-level accuracy.**
- **Clarification appropriateness.**
- **Result accuracy:** where the gold plan can be executed, the predicted plan is run against
  the database and its result compared with the gold result.

Three prompt variants were compared:

- **schema-only:** the plan schema alone.
- **rag:** the schema plus retrieved metadata.
- **rag_examples:** the schema, retrieved metadata and curated examples.

**Forecast backtests (RQ3).** Eight series (four regions × temperature and salinity) were
evaluated with rolling-origin backtests: 12 folds, an expanding window, refitting at every fold,
horizons of 1–3 months. The headline metric is the mean absolute scaled error (MASE). It divides
the forecast error by the in-sample error of the seasonal-naive forecast on each fold's
training window, so a value below 1 beats seasonal-naive in-sample. Because out-of-sample error
is usually larger than in-sample error, the baseline itself often scores above 1. A candidate is
selected only if its mean MASE beats the baseline by at least 5% and its residuals pass a
Ljung-Box test at lag 12. Prediction-interval coverage at 80% and 95% is also recorded.

**Latency (RQ4).** Twenty representative plans (ten for each engine) and four metadata routes
were each called once cold, then twice as discarded warm-ups, then 20 times warm. The dataset
was January–March 2025 for the Indian Ocean.

## 4. Results

### 4.1 Question to plan (RQ1, RQ2)

*Source: `reports/eval_nl_2026-10-12.md` (commit `b32860576de6`, test split, 121 items, seed 7).*

| Provider | Prompt | Kind acc. | Plan exact | Result acc. (items executed) |
|---|---|---|---|---|
| offline rule-based (`offline-rules-v1`) | schema-only | 84.3% | 72.0% | 90.0% (80) |
| offline rule-based (`offline-rules-v1`) | rag | 95.0% | 83.0% | 91.4% (93) |
| offline rule-based (`offline-rules-v1`) | rag_examples | 95.0% | 83.0% | 91.4% (93) |
| Gemini | all three | not yet run | | |

**RQ1 is not answered yet.** No model key existed on the build machine when the benchmark ran,
so the only measured provider is the deterministic rule-based planner. Its numbers are a floor
and a test of the harness, not a language-model result. The plan also called for at least two
models; none has been measured.

**RQ2 holds for the rule-based planner.** With retrieval, exact plans rose from 72.0% to 83.0%.
Named regions gained the most: exact plans in that category went from 15.4% to 92.3%. The
retrieved corpus holds region records with hand-written aliases, such as "bob" for the Bay of
Bengal and "off oman" for the Arabian Sea. Curated examples added nothing, since the two rows
are identical: a rule-based planner cannot learn from examples. Whether a
language model gains from them is part of RQ1.

The result-accuracy figures use different denominators: 80 executed items for schema-only and 93
for rag. A plan that fails validation is never executed, so better planning also enlarges the
set that is scored. The weakest category is `core_bgc_availability`, questions about
biogeochemical variables, which the system deliberately does not serve. The planner recognised
the right kind of answer for every item (100.0%), but only 25.0% of plans matched exactly.

### 4.2 Forecasts (RQ3)

*Source: `reports/eval_forecast_2026-10-16.md` (commit `07eef952660e`, seed 20261016).*

| Series | Months | Outcome | Baseline MASE h1/h2/h3 | Selected MASE h1/h2/h3 | Coverage 80/95 |
|---|---|---|---|---|---|
| Arabian Sea temperature | 120 | published, SARIMA(0,1,0)(0,1,1)[12] | 1.936/1.674/1.417 | 0.454/0.431/0.437 | 0.86/0.97 |
| Bay of Bengal salinity | 72 | published, SARIMA(1,0,0)(0,0,0)[12] + c | 1.456/1.418/1.280 | 0.491/0.616/0.662 | 0.86/1.00 |
| Arabian Sea salinity | 120 | published, SARIMA(1,0,0)(0,0,0)[12] + c | 2.253/2.254/2.340 | 0.941/1.556/2.258 | 0.39/0.58 |
| Bay of Bengal temperature | 72 | baseline kept: no candidate beat it by 5% | 0.836/0.893/0.918 | - | - |
| Laccadive Sea temperature | 120 | baseline kept: residual diagnostics failed | 1.347/1.493/1.470 | - | - |
| Laccadive Sea salinity | 106 | refused: longest gap 4 months, policy allows 2 | - | - | - |
| Andaman Sea temperature | 0 | refused: no month has enough profiles | - | - | - |
| Andaman Sea salinity | 0 | refused: no month has enough profiles | - | - | - |

SARIMA beat the seasonal-naive baseline for three of the eight series. For Arabian Sea
temperature its error was under a third of the baseline's at every horizon (MASE 0.454 against
1.936 at one month) and its 80% and 95% intervals covered 0.86 and 0.97 of outcomes, close to their
nominal levels. Bay of Bengal salinity behaves similarly.

**Arabian Sea salinity** passed the selection rule, but the model is weak. Its advantage shrinks
with the horizon until, at three months, the MASE is 2.258 against the baseline's 2.340.
Interval coverage is 0.39 and 0.58, far below 80% and 95%, so its intervals are much too narrow.
The selection rule averages over horizons and does not check coverage; the rule should be
tightened.

Two series kept the baseline and three were refused for short or gappy history. Reporting
refusals is intended: the system does not forecast a series it cannot support.

### 4.3 Query latency (RQ4)

*Source: `reports/query_latency_2026-10-09.md`. One WSL2 host with 8 CPUs; the run recorded
uncommitted changes on top of commit `fc9051c83d03`.*

| Route | Plans | Worst warm p95 | Target |
|---|---|---|---|
| PostgreSQL (listings, nearest floats, small aggregates) | 10 | 528.6 ms | under 5000 ms |
| DuckDB over Parquet (up to the whole quarter, 4,144,346 levels) | 10 | 1859.7 ms | under 5000 ms |
| Metadata routes | 4 | 32.0 ms | under 2000 ms |

All three tables met the latency objectives with a wide margin. Cold calls, the first after a
restart, were slower; the worst was 4163.2 ms.

A separate study (`reports/dashboard_latency_2026-10-11.md`) followed the dashboard's default
view, the whole quarter for the Indian Ocean. Before the changes, a running aggregate blocked
the API's event loop. After them, the median fell from 2698 ms to 924 ms and 627 ms in two runs,
and the health endpoint stayed responsive while aggregates ran: its worst response fell from
1372 ms to 103 ms and 32 ms. That report has one run per side and calls its numbers indicative.

The cost half of RQ4 was not measured.

### 4.4 Long exports

*Source: `reports/historical_jobs_2026-10-16.md` (commit `b124896cac25`).*

One request was run three times: the Arabian Sea, April 2015 to March 2025, 0–2000 dbar, as
1200 month-tile slots.

- **Run 1 failed after 777.5 minutes.** One fetch chunk hit its deadline, and the final DuckDB
  export step failed with an I/O error. The host clock also jumped by about seven hours during
  the run, so that duration is not true wall time. Still, 9 of 10 fetch chunks were stored and
  kept.
- **Run 2 reused 1124 slots (94%), finished in 19.3 minutes and ended `partial`.** It wrote
  13,322,687 rows from 31,131 profiles.
- **Run 3 reused 1188 slots (99%), made no HTTP requests and finished in 5.5 minutes.** Its data
  file was byte-identical to run 2's (same SHA-256).

Both later runs are partial because 12 slots stay quarantined by the source policy. The export
manifest lists them by month and tile.

## 5. Limitations

- **The language model is unmeasured.** This is the main gap (RQ1). The benchmark's gold plans
  were written by the builder and are all marked "needs human review". The planned second-person
  check of 20% has not happened. Every NL number is provisional until both are done.
- **Narrow scope.** Indian Ocean and core variables only; no biogeochemical floats.
- **Coverage gaps by design.** A whole month-tile is quarantined on any upstream warning. This is
  safe but discards usable profiles. The ten-year export lost 12 slots this way.
- **Simple forecasts.** Monthly regional means with SARIMA, no physical model. One published
  model has badly calibrated intervals (§4.2), and no Diebold–Mariano test was run.
- **One machine.** All latency numbers come from one session on one laptop under WSL2. There
  are no repeated sessions, no confidence intervals and no measurement under concurrent users.
- **Not yet deployed.** As of this report there is no public URL. Deployment to Azure, with a
  staging-to-production pipeline and rollback and restore drills, is the remaining work of
  Stage 8. No claim is made about those drills.
- **Testing found real bugs late.** Reconnecting the end-to-end CI suite after Stage 7 exposed
  two defects that unit tests had missed: historical exports that never left the fetching state,
  and sign-in that ignored the page the user came from. Both were fixed in
  [PR #24](https://github.com/aayushsaxena17/FloatChat/pull/24). The lesson is to keep the full
  browser suite green at every stage, not only at the end.

## 6. Future work

1. Run the benchmark with Gemini and a second model across all three prompt variants, after the
   gold plans have been reviewed and 20% double-checked. This answers RQ1 and RQ2 properly.
2. Tighten forecast selection to require each horizon to beat the baseline and the intervals to
   reach a minimum coverage; add the Diebold–Mariano test.
3. Deploy publicly on Azure with the staging pipeline, backups and both drills, then measure
   latency and cost on that host (the rest of RQ4).
4. Relax quarantine from the whole month-tile to the affected profiles, once the upstream
   warnings are understood well enough to do so safely.
5. Add biogeochemical variables (oxygen, chlorophyll, nitrate) and other ocean basins.

## Data and attribution

Argo data are provided freely by the International Argo Program and the national programs that
contribute to it, as part of the Global Ocean Observing System. Dataset: Argo (2000), *Argo float
data and metadata from Global Data Assembly Centre (Argo GDAC)*, SEANOE,
[doi:10.17882/42182](https://doi.org/10.17882/42182).

Data access uses Argovis: Tucker, T., Giglio, D., Scanderbeg, M., and Shen, S. S. P. (2020),
*Argovis: A Web Application for Fast Delivery, Visualization, and Analysis of Argo Data*, Journal
of Atmospheric and Oceanic Technology, [doi:10.1175/JTECH-D-19-0041.1](https://doi.org/10.1175/JTECH-D-19-0041.1).

Region boundaries: Flanders Marine Institute (2018), IHO Sea Areas, version 3,
[doi:10.14284/323](https://doi.org/10.14284/323) (CC BY 4.0).
