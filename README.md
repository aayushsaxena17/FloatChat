# FloatChat

FloatChat is a research workspace for Argo float observations of the Indian Ocean. It holds
temperature, salinity and pressure profiles, lets you explore them on a map and in charts, answers
questions in plain English by turning them into checked database queries, runs long historical
exports in the background and fits transparent statistical forecasts. Every number it shows can be
traced to the source data and the query that produced it.

It started as a hackathon prototype that loaded one Parquet file into a chatbot. This repository is
the rebuild into a data platform with a conversational interface on top.

![FloatChat dashboard: an Argo float in the three.js ocean scene](docs/images/hero.png)

| Coverage, map and monthly averages | Profile locations for a region |
|---|---|
| ![Coverage panel, profile map and monthly temperature and salinity charts](docs/images/dashboard.png) | ![Arabian Sea profiles on the map with the profile list](docs/images/map.png) |
| **A question answered from an executed query** | **A forecast with its backtest** |
| ![Monthly mean salinity answer with chart, provenance and the model named](docs/images/chat.png) | ![Arabian Sea temperature forecast with intervals and the backtest table](docs/images/forecast.png) |

## What it does

- **Explore.** A dashboard of coverage, a map of profile locations and float trajectories, profile
  plots (temperature and salinity against pressure, T-S diagrams), time series and distributions.
  Filters live in the URL, so any view can be shared.
- **Ask.** A question such as "monthly mean salinity in the Arabian Sea, top 100 dbar, 2024" is
  turned by the language model into a structured query plan. The plan is validated against a
  schema, compiled to parameterised SQL (no model-written SQL runs anywhere) and executed. The
  answer shows how the question was interpreted: period, area, depth, variables, QC policy,
  operation, the model and prompt version, and the plan's hash. A narrative is kept only when
  every number in it appears in the query result.
- **Export history.** Requests longer than a year become background jobs. A job reuses months
  already stored, fetches missing months from Argovis, survives worker restarts, and produces a
  Parquet or CSV file with a manifest (counts, checksums, coverage gaps, citations) behind an
  expiring download link.
- **Forecast.** Monthly regional means are forecast with a seasonal-naive baseline and a bounded
  SARIMA search. A model is published only when it beats the baseline in a rolling-origin
  backtest and passes residual diagnostics; otherwise the run says so.
- **Operate.** Sign-in through OpenID Connect (Google via Auth0), roles kept in FloatChat's own
  database, per-account quotas, admin screens for usage and ingestion runs, and OpenTelemetry
  traces from the API through the work queues to object storage.

## Architecture

```mermaid
flowchart LR
    B[Browser: React + TypeScript] -->|HTTPS, bearer token| API[FastAPI]
    B -->|PKCE sign-in| IDP[Auth0 / Dex]
    API -->|JWKS| IDP

    API --> PLAN[Plan validator and compiler]
    PLAN -->|parameterised SQL| PG[(PostgreSQL 17<br/>PostGIS, pgvector)]
    PLAN -->|bounded scans| DUCK[DuckDB over Parquet]
    API -->|question to plan| LLM[Gemini]
    API -->|rate limits| R[(Redis)]

    PG -->|work queues, SKIP LOCKED| W[Workers: acquire, process,<br/>supervisor, jobs, forecasts]
    W -->|Argo profiles| ARGO[Argovis API]
    W --> OBJ[(MinIO object storage:<br/>Parquet parts, exports)]
    W --> PG
    DUCK --> OBJ
    API -->|signed download| OBJ

    API -.-> OTEL[OpenTelemetry: Jaeger, Prometheus]
    W -.-> OTEL
```

- **Two storage tiers.** Recent months live in PostgreSQL for selective and spatial queries;
  every month is also stored as Parquet for column scans and exports. A coverage catalogue records
  exactly which month, area tile, variable and QC state is present, so partial answers are
  labelled rather than silently incomplete.
- **PostgreSQL as the queue.** Ingestion and job workers claim work with `SELECT ... FOR UPDATE
  SKIP LOCKED` and leases; a worker that dies is replaced without repeating finished chunks.
- **Decisions** are recorded as numbered ADRs in [DECISIONS.md](DECISIONS.md); stage plans and
  gate reports are in [docs/](docs/).

Stack: Python 3.12, FastAPI, Pydantic, SQLAlchemy, PostgreSQL 17 with PostGIS and pgvector,
DuckDB, PyArrow, statsmodels, React 19, Vite, TanStack Query, MapLibre GL, Plotly, three.js,
Docker Compose, GitHub Actions.

## Results

Every number below is copied from a committed report, which records its commit, dataset and
settings. Numbers are not edited by hand.
The [technical report](docs/report/floatchat-technical-report.md) explains the method behind
each result and what they do not show.

| Area | Result | Report |
|---|---|---|
| Query latency, PostgreSQL route (10 plans) | worst warm p95 528.6 ms (target under 5000 ms) | [query_latency_2026-10-09](reports/query_latency_2026-10-09.md) |
| Query latency, DuckDB route (whole quarter, 4.1 M levels) | worst warm p95 1859.7 ms (target under 5000 ms) | [query_latency_2026-10-09](reports/query_latency_2026-10-09.md) |
| Dashboard default view after the latency work | median 924 ms and 627 ms over two runs, from 2698 ms; a repeated question 17-21 ms | [dashboard_latency_2026-10-11](reports/dashboard_latency_2026-10-11.md) |
| Ten-year Arabian Sea export (2015-2025, 0-2000 dbar) | 13,322,687 rows, 31,131 profiles; reruns reused 94% then 99% of stored months; byte-identical output across runs | [historical_jobs_2026-10-16](reports/historical_jobs_2026-10-16.md) |
| Question-to-plan accuracy, held-out set (121 items) | 83.0% exact plans, 91.4% correct results (93 executed), with retrieval; **offline rule-based planner, not an LLM** | [eval_nl_2026-10-12](reports/eval_nl_2026-10-12.md) |
| Forecasts (8 regional series) | 3 publish a SARIMA model that beats the baseline, 2 keep the baseline, 3 are refused for short or sparse history | [eval_forecast_2026-10-16](reports/eval_forecast_2026-10-16.md) |

Forecast detail, mean absolute scaled error at horizons 1/2/3 months (lower is better; below 1
beats the seasonal-naive forecast in-sample):

| Series | Outcome | Baseline MASE | Selected model MASE |
|---|---|---|---|
| Arabian Sea temperature | SARIMA(0,1,0)(0,1,1)[12] | 1.936 / 1.674 / 1.417 | 0.454 / 0.431 / 0.437 |
| Bay of Bengal salinity | SARIMA(1,0,0)(0,0,0)[12] + c | 1.456 / 1.418 / 1.280 | 0.491 / 0.616 / 0.662 |
| Arabian Sea salinity | SARIMA(1,0,0)(0,0,0)[12] + c | 2.253 / 2.254 / 2.340 | 0.941 / 1.556 / 2.258 |
| Bay of Bengal temperature | baseline kept (no model beat it) | 0.836 / 0.893 / 0.918 | - |
| Laccadive Sea temperature | baseline kept (diagnostics failed) | 1.347 / 1.493 / 1.470 | - |

## Running it locally

Requirements: Docker Desktop (on Windows with WSL2 Ubuntu 24.04), Git, GNU Make, Python 3.12, uv,
Node 24 and pnpm. Everything runs in local containers; no cloud account is needed to start it.

```bash
git clone https://github.com/aayushsaxena17/FloatChat.git ~/FloatChat
cd ~/FloatChat
make setup
make dev
```

Open http://127.0.0.1:5173 and sign in as `researcher@floatchat.local` / `floatchat-researcher`
(a local Dex identity provider; `admin@floatchat.local` / `floatchat-admin` is an administrator).
The API documents itself at http://127.0.0.1:8000/docs.

- A fresh stack has no ocean data. Historical exports fetch it from Argovis when an
  `ARGOVIS_API_KEY` is configured; tests and CI use committed fixtures and never call it.
- The assistant uses Gemini when `GEMINI_API_KEY` is set. Without a key, `LLM_PROVIDER=offline`
  selects the deterministic rule-based planner, which names itself in the answer.
- `make test`, `make lint` and `make typecheck` run the checks CI runs.

The full guide (configuration, every stage's commands, the security gate, reports) is
[docs/development.md](docs/development.md).

## Limitations

- **The language-model accuracy has not been measured yet.** The only committed benchmark run used
  the offline rule-based planner because no model key existed when it ran, and the 182 benchmark
  questions were written by the builder and still await independent review.
- **Scope.** Core Argo variables (temperature, salinity, pressure) for the Indian Ocean and its
  named seas. No biogeochemical variables, no other ocean basins.
- **Strict source policy.** A warning from the upstream service quarantines the whole month and
  area tile; the ten-year export above has 12 such slots missing, and the manifest lists them.
- **Forecasts are statistical, monthly and regional.** They describe one derived series and are
  not ocean model predictions; most series are too short or too sparse for a model to beat the
  baseline.
- **Measured on one laptop.** Latency figures come from WSL2 with 8 CPUs and 3.7 GB of memory,
  not from a production host.
- **No public deployment yet.** Hosting is the subject of the current stage.

## Data and attribution

Argo data are provided freely by the International Argo Program and the national programs that
contribute to it, as part of the Global Ocean Observing System. Dataset: Argo (2000), *Argo float
data and metadata from Global Data Assembly Centre (Argo GDAC)*, SEANOE,
[doi:10.17882/42182](https://doi.org/10.17882/42182). See the
[Argo acknowledgement guidance](https://argo.ucsd.edu/data/acknowledging-argo/).

Data access uses Argovis: Tucker, T., Giglio, D., Scanderbeg, M., and Shen, S. S. P. (2020),
*Argovis: A Web Application for Fast Delivery, Visualization, and Analysis of Argo Data*, Journal
of Atmospheric and Oceanic Technology, [doi:10.1175/JTECH-D-19-0041.1](https://doi.org/10.1175/JTECH-D-19-0041.1).

Region boundaries: Flanders Marine Institute (2018), IHO Sea Areas, version 3,
[doi:10.14284/323](https://doi.org/10.14284/323) (CC BY 4.0). Land outline: Natural Earth
(public domain).
