# Stage 8 plan - deployment, release and write-up (started 2026-12-06)

Status: **in progress**; part 1 (README, demo script) merged in #23, the report on `codex/stage-8-report`. Scope: build
prompt "Stage 8", PRD §19, §19.5, §26, §30.5.

## 0. What is decided

1. **Write-up first.** The public README (what FloatChat is, as-built architecture, screenshots,
   how to run it, results copied from committed reports, limitations, Argo and Argovis
   citations) and the demo script (`docs/demo-script.md`, PRD §26 adapted to what was built)
   do not depend on hosting and are done first. The operational detail that lived in the README
   moves to `docs/development.md`.
2. **Hosting must cost nothing.** The owner has no hosting budget (2026-12-06). Render's free
   tier was ruled out: no free background workers, the free Postgres is deleted after 30 days and
   the free Key Value does not persist. The candidates, in order:
   - Oracle Cloud Always Free (one ARM VM, up to 4 OCPU and 24 GB, running the Compose stack).
     Every pinned base image has a `linux/arm64` variant (checked 2026-12-06). The owner's card
     was declined at signup; retrying after enabling international transactions.
   - Azure for Students ($100 credit for 12 months, no card), a smaller VM for as long as the
     credit lasts.
   - The owner's laptop behind a Cloudflare Tunnel: a public HTTPS URL while the laptop runs.
3. **The web app goes to Cloudflare Pages** (free) whichever host runs the API.

4. **Host: Azure** (owner decision, 2026-12-06), through Azure for Students credit. The VM size,
   region and deployment details follow in an ADR once the subscription exists. Oracle was
   dropped after the card was declined.

5. **Technical report** (`docs/report/floatchat-technical-report.md`, 2026-12-07): problem,
   system, evaluation method, results, limitations and future work (PRD §30.5), six A4 pages when
   printed. Every result is copied from a committed report and cited beside it. RQ1 is reported
   as unanswered: the only benchmark run used the offline rule-based planner. A Gemini run would
   replace that row once the gold plans are reviewed. The report is updated after deployment for
   the rest of RQ4 and the drills.

## 1. Open

- Done 2026-12-06 in #24: the CI drift (PostGIS pin, Trivy action pin, advisories) plus two
  Stage 7 bugs the end-to-end suite found (historical exports stuck in `fetching`, sign-in
  ignoring the return page).
- Screenshots are in `docs/images/` (2026-12-06); the demo video still needs the stack running,
  following `docs/demo-script.md`.
- The rest of the build prompt (production Compose with Caddy, VM bootstrap, staging and
  production, GHCR images, backups with a restore drill, runbooks) is planned once the Azure
  subscription exists.
