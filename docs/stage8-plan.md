# Stage 8 plan - deployment, release and write-up (started 2026-12-06)

Status: **in progress on `codex/stage-8`**, stacked on `codex/stage-7` (PR #22). Scope: build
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

## 1. Open

- Which host: decided when the owner has an account on one of them (ADR to follow).
- Screenshots and the demo video need the stack running: captured in one session following
  `docs/demo-script.md`, into `docs/images/`.
- The rest of the build prompt (production Compose with Caddy, VM bootstrap, staging and
  production, GHCR images, backups with a restore drill, runbooks, the technical report) is
  planned once the host is known.
