# Decisions

## ADR-0030 - Approved Stage 1 implementation and explicit application grants

On 2026-10-06 the owner supplied Astra's GO for stage1-v2 and separately instructed
Stage 1 implementation in the sanitized WSL checkout. The contract gate is passed;
the implementation, offline CI and isolated live acceptance gates are not inferred.
The approved 86-case matrix remains authoritative. This supersedes the preparation-only
authorization in ADR-0018, without changing any accepted scientific/lifecycle policy.

Implementation begins with deterministic policies, additive schema and fenced control
primitives. Keep these procedures inaccessible to PUBLIC and the existing application
role until the complete controlled ingestion path is implemented and verified. The
application receives read access to committed catalogue records only. Repeated bootstrap
must not regrant blanket DML on science/evidence tables or their monthly children.
Remove inherited future app-schema write defaults; preserve explicit grants on existing
Stage 0 application objects. The disposable Stage 0 permission probe explicitly grants
its own test table rather than relying on blanket defaults. Alternative: allow the
Stage 0 bootstrap loop to grant unrestricted writes to new science; rejected by contract §4.

The owner authorized minimum representative live fixture capture, conditional on an
available ARGOVIS_API_KEY, with original bytes outside Git and sanitized attributed
responses/scanning before commit. No credential was available. Published notebook outputs
are explicitly development examples, not live or matching recorded raw responses; F01
and the full adapter acceptance remain pending. No full Jan-Mar live run is authorized
by that limited capture instruction.

## ADR-0001 — Stage 0 amendments override stale build prompts

The approved execution contract and owner amendments govern Stage 0. `FLOATCHAT_PRD_v2.md` governs target architecture and layout; PRD §0 overrides its later sections. The supplied build prompts are historical planning inputs, with obsolete secret-prefix and completion language. `Prototype/FLOATCHAT_PRODUCTION_ARCHITECTURE.md` is archival reference, not an alternate Stage 0 specification. No supplied planning document is overwritten.

## ADR-0002 — Local services with zero required cloud infrastructure cost

Use WSL2 Ubuntu 24.04 and Docker Desktop with local PostgreSQL/PostGIS/pgvector, Redis, MinIO, FastAPI, Celery, and React/Vite. No Azure, Supabase, OpenAI API, cloud database, cloud object store, or paid resource is created. Portable environment configuration preserves a later migration path; demonstrations and deployment belong in Stage 8. Docker installation is owner-managed. Docker acceptance passed from Windows and from the supported Ubuntu 24.04 WSL2 checkout using Make.

## ADR-0003 — Preserve originals; sanitize before archiving

The existing dirty tree was backed up and verified before source edits. Current `Prototype/python.py` matched HEAD; the working notebook differed and was preserved as the current input. Sanitized copies are in `legacy/prototype`. Notebook outputs/metadata/attachments are removed rather than carried into an archive. The original folder and large Parquet remain preserved and excluded from Git/runtime packaging pending final owner-controlled disposition. No blanket directory removal is performed.

## ADR-0004 — Separate preparation from completion

The original inventory was expanded into a tested candidate and a separate validation clone. The owner subsequently explicitly authorized the tested isolated rewrite, affected-ref publication, Stage 0 PR and checked merge. Seven branches were published atomically with exact leases; the dirty checkout remained intact. Known leaks are not allowlisted. All six checks passed on the sanitized foundation PR and merged main; fresh-clone Ubuntu verification passed. Stage 1 has not started.

## ADR-0005 — MinIO community source build

The [official MinIO project](https://github.com/minio/minio) is archived and distributed as source only. Registry requests for historical images were unavailable. Build pinned upstream server/client releases from checksum-verified archives, with the preferred Go 1.24.8 compiler and upstream Go module sums. Preserve upstream licenses in the image. This adds a build prerequisite, not a cloud account or service. Image build and private-bucket runtime validation passed using Docker's Linux engine from Windows.

## ADR-0006 — Safe migration and configuration lifecycle

Administrative DB and MinIO identities are limited to initialization services. API/worker identities are distinct and buckets are private. Readiness checks run concurrently with a four-second overall budget; diagnostics are sanitized. Migration upgrade is idempotent; downgrade refuses extension removal. Configuration is generated outside the repository in a restricted non-synced directory and never overwritten. Ordinary lifecycle commands preserve volumes.

## ADR-0007 — Bounded fixture reproduction only

Commit a deterministic sample from preserved scientific data with byte/schema/checksum/provenance validation. Refetch is an optional owner-specified snapshot download, not an Argovis adapter. A durable snapshot URL remains unresolved; production source discovery, adapters, normalization and scheduling belong in Stage 1. No fabricated retrieval dates or production schema are introduced.

## ADR-0008 — Compatible PostgreSQL extension image

The original PostGIS image used Debian Bullseye repositories that failed during the extension build. Use digest-pinned official PostgreSQL 17.6 on Bookworm, install PostGIS from the configured package repository, and compile checksum-pinned pgvector 0.8.2 in a separate build stage. Runtime SQL verified PostgreSQL 17.6, PostGIS 3.6.4 and vector 0.8.2, including geometry/vector operations. The compiler headers resolved to PostgreSQL 17.11; runtime compatibility passed. Actual versions and built image IDs are recorded in `reports/stage0-runtime.json`.

## ADR-0009 — Windows driver and isolated acceptance diagnostics

Detect Docker Desktop's per-user installation and expose its credential helpers only in the driver's process PATH. Preserve restricted integration configuration and logs outside Git alongside retained volumes; prevent ambient application configuration from redirecting integration tests to cloud services. Run uv commands with `--all-packages --frozen` so workspace package dependencies remain installed. Windows-driven Docker acceptance and Ubuntu 24.04 Make setup, builds, checks, empty/repeat startup and full acceptance passed.

## ADR-0010 — Authorized publication and repository controls

Publish only the seven inventoried affected branch refs after rechecking remote IDs; use one atomic push with an explicit force-with-lease for each ref. Temporarily permit force updates only for that publication window, restore the force-push prohibition immediately, and add all six required CI checks while preserving the existing two-review rule. Preserve old/new commit mapping and raw diagnostics only outside Git. New foundation commits use the account's GitHub noreply identity and current timestamps. Old clones and forks require the documented recovery procedure.

## ADR-0011 — Complete Windows/Ubuntu verification and formatting

Install Ubuntu 24.04 in WSL2 and verify the documented Make commands from a separate Linux-filesystem checkout using Docker Desktop integration. Pin Prettier 3.8.1 and include frontend formatting in Make lint and the web CI job. Match driver health URLs to configured loopback API/web ports, including Compose environment overrides. Optional live scientific refetch is not required for Stage 0; the deterministic fixture and mocked timeout/error/atomic-download tests supply the required contract evidence.

## ADR-0012 — Scan the committing repository's index

The scanner originally defaulted to the script's repository. A hook invoked in a separate repository therefore scanned the wrong index; the original dirty index concealed that defect by containing an unrelated known leak. Default the scan source to the caller's working directory, retain explicit `--source` for isolated scans, and verify rejection with the script's checkout clean. The disposable hook test exercises an actual Git commit and must fail because of that disposable repository's synthetic finding.

## ADR-0013 — Portable test invocation and preserved document formatting

Invoke tests through `python -m pytest` in Make and CI so the workspace root is on Python's import path. The standalone pytest launcher on Linux otherwise failed to import the root scripts package. Preserve the original PRD's Markdown hard breaks and archived prototype whitespace; their attributes exempt only those whitespace checks, never secret scanning.

## ADR-0014 - Post-merge evidence and protected Stage 0 integration

A documentation-only follow-up on the same Stage 0 branch records the fresh merged-main checks and final gate after foundation PR #1. This additional PR is necessary because evidence measured after the first merge cannot be recorded honestly beforehand. Runtime source remains identical to tested commit 608e4356b312f4422ad40996e1604fb1ef28a640; documentation checks run again. Published implementation commits are not cosmetically rewritten; the evidence commit uses a conventional message.

The owner-authorized foundation merge used the administrator exception for the pre-existing two-review requirement only after every required check actually passed. Administrator enforcement was strengthened immediately afterward. If the evidence-only merge needs that same narrowly scoped exception, retain all required checks and force-push prohibitions, then restore administrator enforcement immediately. Ordinary development must satisfy the final protected rule. No failed check is bypassed.

Twenty-nine original commits had signatures tied to their old IDs. Rewriting invalidates those signatures; original records remain in the restricted preservation copy. Authors and timestamps of the 31 retained commits were preserved. New commits use the account's GitHub noreply identity and honest current timestamps.

## ADR-0015 - Hard I/O deadlines include cleanup

Readiness uses independently timed concurrent tasks rather than waiting for gather cancellation.
Each database probe tracks connections by task, uses autocommit and a server statement timeout
bounded by remaining readiness budget (maximum one second), and disposes its libpq socket without
a network cancellation round trip. Retained cleanup tasks receive a second cancellation after
50 ms and have exceptions drained. Cleanup is outside the response deadline; concurrent requests
do not share connection ownership.

The optional snapshot downloader uses a spawned I/O worker with a parent watchdog. Socket
timeouts and read1 bound ordinary reads; process isolation also bounds slow DNS, TLS/header
trickles and response cleanup. A 50 ms termination/reaping reserve comes out of the existing
total budget. Only the parent atomically replaces a verified output; failure kills/reaps the
worker before deleting its partial file. Injected test openers must be spawn-picklable.

## ADR-0016 - Application grants are separated from extension metadata

Extensions and Alembic metadata remain in public. Application tables belong to the migration
role in the dedicated app schema; future table/sequence defaults apply only there. Bootstrap
removes old public write/default grants and restores read-only access to extension members in
any schema. Repeated initialization repairs legacy grant drift without dropping extensions.
Future extension installation must stay outside the reserved application schema.

## ADR-0017 - Verify the actual managed hook and committed evidence

The pre-commit hook uses the frozen uv workspace, not a system executable named python.
Regression tests copy the exact YAML unchanged and exercise real clean/rejected Git commits
with no activated environment or python on PATH.
The hook fixture exposes only explicit uv/git/bash/sh symlinks: hosted Ubuntu also installs
/usr/bin/python, so inheriting /usr/bin would invalidate the absence test. The assertions and
committed hook entry are unchanged by this test-environment correction.

Dirty Ubuntu reports were preserved and inspected privately, not reused as source or copied
into this correction. New corrective
evidence contains measured results and relative repository references, without private
configuration paths. CI and a clean Astra review remain explicit merge gates.

## ADR-0018 - Stage 1 contract authority and sanitized source

The owner authorized contract hardening only, based on Astra's complete Stage 1 NO-GO
review and twelve explicit requirement groups. Work uses the fresh WSL2 sanitized
Stage 0 checkout at 619411a on codex/stage-1. The preserved Windows project is archival
material and is not a development source, merge parent or publication target.

[docs/stage1-contract.md](docs/stage1-contract.md) is the Stage 1 decision contract;
its explicit policies override ambiguous Stage 1 PRD/build-prompt language. This ADR
amends ADR-0001's earlier preservation of supplied planning text only for the owner's
now-requested targeted document corrections. Stage 0's historical decisions/evidence
are retained. Alternative: implement directly from the older prompt; rejected because
the temporal, identity and publication guarantees were incomplete. No implementation,
migration, live ingestion, schedule, cloud provisioning or credential is created here.
Astra contract review and separate implementation instruction remain the next gate.

## ADR-0019 - Immutable run time and isolated historical acceptance

Normal mode captures actual UTC once per run and admits only observations in
[T minus 12 calendar months,T). Retries reuse T; latest-three-month hot classification
uses the same T. Month ranges include every named month, so Jan-Mar 2025 means
[2025-01-01T00:00:00Z,2025-04-01T00:00:00Z).

Demonstrate those historical months only with T=2025-04-01T00:00:00Z in a disposable
acceptance database/buckets/queue/configuration/project carrying an isolation marker.
It cannot change production clocks, watermarks or retention proposals. Alternative:
override production's current clock to load old data; rejected because it corrupts
window semantics. Stage 1 cleanup/rolling retention is dry-run only until separate
lifecycle acceptance. Contract §§2,8,10 define boundaries, terminal outcomes and exits.

## ADR-0020 - Versioned geometry and documented Argovis JSON

Select indian-ocean-v1 as the explicit WGS84 envelope 20..120 longitude,
-60..30 latitude. It is an operational envelope, not a basin-mask claim. Coordinates
are lon/lat, outer edges included; expanded fetch tiles have deterministic ownership
and deduplication. Persist geometry version/hash.

Pin the Argovis core OpenAPI release 2.36.2, GET /argo with encoded closed polygon,
UTC dates and data=all, and its documented metadata/ID routes. No invented pagination,
GeoJSON request body or adjusted-field query names. Inventory/data verification guards
incomplete coverage. Alternatives: use the old prototype request format or processed
Parquet as adapter proof; rejected. Later fixtures require sanitized recorded raw JSON,
inventory and metadata with pinned versions and source attribution (contract §§3,6,11).

## ADR-0021 - Enforced identity, conservative revisions and complete scientific mapping

Prefer opaque upstream profile ID; enforce immutable fallback source/platform/cycle/
direction/observation-time/segment identity with PostgreSQL unique/check constraints.
Use an unpartitioned profile identity registry and monthly measurement children with
partition-aware primary/composite foreign keys. Ascending/descending cycles cannot
collide; unsafe identity aliases quarantine. COPY FROM STDIN, controlled staging/merge
and restricted workers preserve Stage 0 privileges. Migrations will be additive/portable.

Use comparable source-document revision vectors; stale inputs cannot overwrite science.
Canonical scientific-content SHA-256 supplies no-op/conflict detection when revision
ordering is absent. Equal revision/different content quarantines. Newer revisions
replace complete level sets atomically, removing obsolete levels. Audit/attempt/run
growth is allowed during replay; science and active generations remain unchanged for
identical captured inputs. Unconditional upsert and conflict-ignore were rejected.

Explicit pressure/temperature/salinity original, adjusted, separate QC, error, unit
and per-variable mode columns preserve what Argovis supplies. Its selected values
are original in R and adjusted in A/D; absent counterparts remain null, not fabricated.
Contract §§4-6 define all null/fill/nonfinite/length/QC/error and validation decisions.

## ADR-0022 - Verified immutable publication with one PostgreSQL commit

SHA-256 of object bytes is the integrity checksum, not ETag. Verify temporary object
bytes/schema/count/manifests, publish by immutable content-addressed copy, then verify
the final object. One PostgreSQL transaction locks/rechecks revisions and generations,
merges/replaces science, activates/supersedes catalogue snapshots, commits coverage
receipts and completes the chunk. Concurrent/stale publishers are fenced.

Only committed verified active catalogue snapshots are selectable through a bounded
internal selector; no Stage 2 query API or DuckDB engine is added. Precommit crashes
can leave orphan objects but no new selectable science; postcommit retries recognize
completion. Reconciliation is dry-run with a 48-hour age threshold and all-reference/
publication/in-flight checks. Alternatives: independent merge/catalogue commits,
filesystem rename assumptions and age-only cleanup; rejected (contract §7).

## ADR-0023 - Bounded single-owner retries and disabled-by-default UTC scheduling

A durable ingestion controller alone owns retries; HTTP automatic retry and Celery
autoretry are disabled. Attempt counters, leases/fencing and deadlines survive delivery
duplication/restarts. Contract §9 fixes compressed/decompressed/profile/level/chunk/
memory/concurrency/request/time bounds and credential/hostname/redirect protections.

Later scheduling uses one Beat instance at UTC 02:00, a 14-day overlap, at most 31-day
oldest-first catch-up and environment/source/region fencing. Live ingestion defaults
off. Partial runs cannot advance contiguous coverage watermarks. Beat is a future
implementation requirement; no scheduler is installed/enabled by this turn. Destructive
retention, dashboard aggregates and semantic re-embedding remain outside Stage 1
(contract §§8-10). Multiplying HTTP/Celery retries and unbounded catch-up were rejected.

## ADR-0024 - Offline acceptance, persisted reconciliation and local cloud boundary

Every Astra finding/test area is traced to stable test IDs in contract §12. Later CI
uses sanitized raw fixtures and local ephemeral services without upstream credentials
or network access. Live acceptance is separate, explicitly opt-in on supported WSL2,
with an owner-provided Argovis credential and isolated historical environment.

Reports derive solely from persisted payload/profile/level evidence, including
duplicates, filtering, blocked/quarantined outcomes and unknown counts. Equivalent
Parquet and pandas size comparisons pin serialization/dtypes/measurement method and
do not label DataFrame logical size as peak RSS. Replays compare scientific manifests
and active generations separately from attempts/audits.

Preserve local PostgreSQL/PostGIS/pgvector, MinIO, Redis and Celery (ADR-0002).
Keep future migrations portable to managed PostgreSQL. Supabase/Azure/other cloud
provisioning waits for Stage 8 deployment planning. This contract does not pull query
APIs, DuckDB, dashboards, RAG, exports, forecasts or user-facing historical jobs into
Stage 1. No future test or live result is claimed as executed.

## ADR-0025 - Full retained snapshots and run eligibility are separate populations

Astra's follow-up blocker 1 found a mismatch between full stored snapshots and eligible-only
reconciliation. Stage1-v2 retains every previously accepted observation in a full month/tile
snapshot until separately authorized lifecycle action. "Older scientific state" means
superseded revisions/obsolete levels, not observations outside a later run's window.

Full reconciliation compares the committed PostgreSQL membership manifest with the entire
matching Parquet generation, including retained old dates. Run eligibility applies fixed
T/time/region/request filters identically to candidate/outcome accounting and to both
projections when compared; it never rewrites retention. Reports name both populations and
their retained/eligible counts. Alternative: discard cutoff-crossed observations when
rebuilding; rejected because Stage 1 has no destructive retention authorization.
This clarifies ADR-0019/0022/0024; contract §§2,7,11 and T06 cover the populated-month cutoff
and eligible-correction case.

## ADR-0026 - Empty fetches preserve science; accepted ownership changes may empty a slot

Astra's follow-up blocker 2 exposed the old P09 conflation. Fetch receipts and stored-domain
evidence now have different meanings. Verified empty fetch over an empty stored selection
records verified_empty_fetch and creates no object. Empty refresh over accepted retained
science records source_absence_over_retained, preserving science and active generation IDs.
An accepted identity-preserving ownership correction moving the last stored profile
atomically supersedes the old slot and records empty_stored_domain, activating its destination.

The internal selector returns covered-empty evidence for the first, retained active partitions
with a source-absence annotation for the second, and corrected-empty evidence with no old
active generation for the third; uncovered intervals still report gaps. Empty fetches never
imply tombstones, including empty subintervals of populated month/tile snapshots.
Empty stored-selection/domain evidence is tied to a monotonic logical-slot version;
the selector prefers current accepted membership over old empty receipts.
Alternative: supersede a slot on any empty response; rejected as unauthorized data loss.
Contract §7 and P09a/P09b/P09c replace P09 and amend ADR-0022.

## ADR-0027 - Late revision conflicts quarantine through a fenced evidence transaction

Astra's follow-up blocker 3 identified a missing publishing -> quarantined transition.
Publication revalidation conflicts roll back the complete scientific/catalogue transaction.
A separate current-epoch evidence-only transaction persists the chunk's quarantined state,
winner/incoming revision/hash/generation evidence and abandoned unpublished intent references
together. Winning science/active generations remain unchanged; candidate objects remain
referenced and are not selectable/deleted. Prepared intent becomes committed or abandoned,
never resurrected. Recovery after rollback repeats this decision without double activation.

If cancellation/deadline closing wins first, terminal failure remains authoritative and conflict
evidence is attached without late state/scientific mutation. Alternative: call a revision
conflict an infrastructure failure or restart validation without a legal transition; rejected.
Contract §7.1/§8, P11 and C09-C10 amend ADR-0021/0022/0023.

## ADR-0028 - Recover process loss; fence cancellation/deadline; record overlap without a run

Astra's follow-up blocker 4 distinguished loss of a worker/controller/CLI process from
persisted operator cancellation. One durable controller owns recovery; an independent local
supervisor adopts an expired controller's same run with new epoch/fences. Every planned,
fetching, landed, validating and publishing phase has an explicit resume rule. Reuse verified
landing without refetch; interrupted requests keep their attempt count. Complete and other
terminal chunks remain terminal. Controller claims/run, processing claims/chunk and publication
attempts/chunk are each capped at four including the initial claim/attempt.

Actual database run creation, independent of acceptance reference time, plus the frozen
execution limit (default/hard maximum six hours; reduced limits must exceed 60 seconds)
bounds execution, with the final 60 seconds for terminal
evidence. Cancellation or work-deadline expiry closes/fences publication on the same control
row, fails unfinished chunks and abandons prepared intents; already committed chunks stay
complete. CLI cancellation is 130 only with persisted cancellation/final evidence and affected
unfinished work; deadline uses aggregate 3/5. All-complete cancellation is no-effect/exit 0.
Unpersisted process death has no fabricated contract exit and can recover.

overlap_skip is a scheduling_attempt admission event with unique request_id and incumbent
run reference, no new run/T/chunks. Manual exit is 6; scheduled Beat overlap records the event
without a CLI exit or failed task. Watermark/backlog remain unchanged. Expired unfinished scope
ownership resumes the incumbent rather than making a fresh competing run. Alternative:
automatically fail every process loss or treat skipped scheduling as completed ingestion;
rejected. Contract §§8-10, C05-C11 and D05-D06 amend ADR-0023.

## ADR-0029 - Bounded exact decimals, deterministic binary64 and explicit nonfinite grammar

Astra's follow-up blocker 5 exposed unbounded exponent expansion and unspecified conversion.
scientific-json-v2 accepts strict JSON finite numeric tokens <=128 ASCII bytes with written
exponent magnitude <=400 and normalized exponent-free strings <=512 bytes, checking length
before allocation. Canonical profile/chunk/run output is bounded to 16 MiB/256 MiB/10 GiB,
including repeated conversion work. Limit violations quarantine, never silently coerce.

Exact decimals convert to binary64 with nearest/ties-even independent of locale/Decimal context.
Overflow and nonzero values rounding to zero quarantine; finite rounding and nonzero subnormals
are accepted with deterministic flags. Exact signed zero stores positive zero. Hashes retain
exact decimal strings plus flags/null reasons, not rounded float64 text. Distinct source
decimals can share stored bits while retaining different scientific hashes.

Only exact quoted NaN, Infinity, +Infinity and -Infinity in scientific value/error cells
map to null/nonfinite kind. Bare nonstandard JSON tokens and other quoted numeric strings
quarantine; no NaN/infinity is stored. Positive Infinity spellings share canonical content,
while distinct kinds remain distinguishable. Rejected profiles have no certified scientific
hash, but retain raw checksum/reasons and no scientific/catalogue mutation. Alternative:
parser defaults, float-first parsing or unbounded Decimal formatting; rejected.
Contract §5.1/§6/§9 and N01-N08 amend ADR-0021. None of these rules is implemented in this
documentation turn; Astra review remains the gate.

### Stage 1 implementation review status — 2026-10-06

The owner subsequently confirmed Astra GO for stage1-v2 and authorized implementation.
The base contract is supplemented by ADR-0030–0032 below. Worker/CLI/supervisor/Beat entrypoints,
restricted transactional storage, immutable publication and evidence snapshots now have
offline component and combined worker/PostgreSQL/MinIO coverage. The combined proof is
an explicitly seeded one-tile component test, not full regional acceptance.

Implementation remains NO-GO. Astra independently accepted S1-G01 at component scope
and S1-G02 at writer/read-back scope (100,000-row Zstd-3 groups and bounded memory),
without certifying whole-pipeline memory. Its latest review identified HTTP persistence,
split replay and incomplete F01 as blockers. `docs/stage1-gate.md` records the current
fixes, verified evidence and remaining gates. The owner keeps the Argovis key in a private WSL terminal; the agent neither
probes it nor runs live capture. The bounded one-shot capture is owner-run and cannot
substitute for F01's complete authentic corpus or isolated Jan–Mar live acceptance.

## ADR-0030 - Exact translator-backed additive source fields

Adopt Astra's resolution B from the owner-supplied implementation review. Supplement
OpenAPI 2.36.2 with only `chla_fluorescence` and `chla_fluorescence_qc`, supported by
official ifremer-sync revision `cbf2bb48ed5d95532c18bb2cd5217e44618356cf`, helpers.py
SHA-256 `279af8ef7b2adabad38d94ca71de02d86dd11efe28e3c1f174f874b7ed73224f`.
New source version is `argovis-core-2.36.2+ifremer-fluorescence-v1`; preserve aligned
scalar values/QC/attributes only in immutable non-core raw evidence. No CHLA alias,
core mapping/hash change, wildcard allowance or other unknown field acceptance.
Keep data=all. Old source versions reject the additions and retain original manifests.
Contract §3.2 and the machine-readable supplement pin govern provenance and recorder tests.
Inventory declaration is neither complete scientific evidence nor availability assurance.

## ADR-0031 - F01 authentic and labelled synthetic evidence obligations (historical F01-1)

Adopt the explicit evidence split recommended by the owner-supplied Astra review.
Authentic complete inventory/profile/metadata must cover core R/A/D, both directions
and a null in a present core value column. Repeated nonnull pressure requires labelled
derivative preservation/index/diagnostic tests. Supplied errors require labelled
normalized-model/storage/Parquet tests, without inventing API fields or claiming an
authentic parser mapping. A verified mapping and complete capture would be required
for such a later claim. Contract §11 cites the source merge/extraction basis.
This clarifies two obligations rather than waiving F01. Corpus audit witnesses stay
authentic; persisted test evidence accounts for synthetic obligations separately.
At that earlier four-profile audit, core A, descending and source core-value null were
missing. The subsequent admitted 2904014_040 capture proves core A. ADR-0033 supersedes
only the descending/core-null authentic requirements; retain this historical rationale.

## ADR-0032 - Persist HTTP outcomes and preserve validated replay topology

Add portable migration 0007 rather than rewriting prior schema history: admit the
application's `http_failure` attempt disposition with safe numeric status/reason before
retry decisions. The single durable HTTP retry owner retains its four-attempt bound;
Celery automatic retry remains off. Verify mocked 429/503→200, terminal 401/403 and
exhaustion through the real restricted repository and persisted report path.

Actual --replay-run clones a closed complete predecessor's validated split tree and
durable one-to-one predecessor chunk bindings, preserving leaf selection and replaced
ancestors. Require same environment/mode/interval/geometry/source policies, valid full
root coverage, topology/terminal states and node bound. Recheck in a fenced planning
transaction. Reject incompatible, incomplete or component-only plans. Replay raw objects
through normal worker publication with upstream/credential access denied; require
unchanged science/active generations and separately increasing attempts/audits.
Repeating equal fixture-mode inputs is not evidence of this replay path.

## ADR-0033 - Owner-authorized F01-2 authentic-evidence waiver

On 2026-10-07 (Asia/Calcutta) the owner explicitly removed further discovery/capture
for descending direction and nulls in present core measurement columns because obtaining
authentic examples is disproportionate. Version F01-2 supersedes those two authentic
requirements in F01-1; this is a limited acceptance amendment, not a source-contract
change or an authentic observation. Retain both gaps with no authentic witnesses and the
status `authentic_unobserved_requirement_waived` separately from passing component tests.
The policy is machine-readable in docs/stage1-f01-evidence-v2.json and contract §11.

Retain complete recorded R/A/D and ascending evidence, including 2904014_040's 501
A-mode levels. Derive labelled descending and present-core-value-null cases from admitted
R/A captures, retaining attribution, manifest/payload checksums and exact transformations.
Verify direction in parser/canonical/Parquet/database, stable-ID preference, A/D fallback
separation and database uniqueness. Verify null cells in all three present core columns
for both R and A modes through parser, canonical missing reason/hash, PostgreSQL and
Parquet, with ordinal/QC/unit/mode preservation. Distinguish absent variables, missing
QC, counterpart nulls and authentic non-core nitrate nulls.

Repeated-pressure tests remain labelled derivatives. Errors remain normalized-model/
storage/Parquet tests without an invented API column or authentic wire-parser claim.
Keep data=all, source versions/attribution, exactly the two fluorescence supplement
names and fail-closed unknown fields. An amended F01 fixture gate needs both the remaining
authentic minimum and persisted derivative/model/database/Parquet passes; audit alone
cannot certify it. No waiver certifies regional completeness or full Stage 1 acceptance.
The current turn may decide readiness for isolated Jan–Mar acceptance preparation but
must not prepare/execute it. Stage 2 remains blocked pending full acceptance.

## ADR-0034 - S1-DIAG-1 scoped resource evidence and certified spool reuse

The owner-supplied Astra NO-GO requires offline resource-scope diagnostics and
publication-capacity evidence. Retain every existing ceiling, canonical_output_limit
category, quarantine transition and conservative recovery charge. Portable migration
0008 adds fixed numeric scope/operation DETAIL and sanitized frozen resource events;
it is applied only in fresh disposable tests, never to the preserved acceptance DB
in this turn. Invalid/missing/unexpected diagnostic fields are dropped; historical
records are not relabelled. Exception text contains only the safe category.

Round-trip certify each canonical document once per private spool, then verify its
actual SHA-256 before every reuse without regenerating canonical output. Charge
every actual conversion and begin a fresh certification cache on recovery. Keep the
cache bounded by the existing retained/incoming population limits and preserve
temporary/final read-back, commit-time revalidation and complete level replacement.
The resource contract's accounting definition is unchanged; no bytes are credited
back, and neither the original run budget nor its deadline is reset. A bounded
growing-slot publication probe is component capacity evidence, not regional capacity
or whole-pipeline memory proof. See [offline remediation](docs/stage1-offline-remediation.md).

## ADR-0035 - Source-backed fail-closed 404/warning policy and separate terminalization review

Official release 2.36.2 API code initializes search status 404 and switches to 200
only after a document survives post-processing. Empty source arrays can be discarded
even in inventory mode. Pin the source revision/checksums in persisted review evidence;
do not confuse source-code behavior with deployed-version attestation. Keep the
existing 404 failure policy: the 44 saved inventory_before requests have no admitted
successful inventory or response bodies and cannot become verified-empty receipts.
A future empty-policy amendment needs separate review and evidence distinguishing
zero source documents from zero surviving documents. No automatic exception is added.

Executing pinned merge/cleanup functions on labelled synthetic core/BGC inputs
demonstrates that degenerate_levels can accompany discarded core or non-core science,
or an empty result. It does not identify what was discarded in the four authentic
warning profiles. Keep whole-chunk quarantine and zero tolerance; F01-2 waivers and
the exact two-field fluorescence allowance remain unchanged.

The [terminalization procedure](docs/stage1-terminalization-review.md) is **proposed,
not approved or executed**. It targets only the original run with its deployed
migration 0007 finalizer, requires separate owner/Astra review, closes only after its
immutable work deadline (unless explicit operator cancellation is separately chosen),
preserves complete science/catalogue/chunk records, and freezes a partial report under
the existing closing fence. No worker, scheduler, admission, replay, new plan, budget
reset, ingestion restart, migration or object cleanup is part of that procedure.
Terminalizing an incomplete run never certifies full acceptance or authorizes Stage 2.

## ADR-0036 - S1-SOURCE-2 proposed qualified delivery population; inactive

Status: proposed for separate owner/Astra decision, not approved or effective.
[Exact amendment wording](docs/stage1-source-policy-proposal.md) compares strict
scientific completeness (A, still binding) with an explicitly qualified population
delivered by Argovis (B, recommended for review). The latter cannot certify underlying
GDAC science or discarded inputs. Approval of B's population alone would not activate
the optional three-response 404-empty rule or whole-profile source-loss exclusion.
Each requires its exact acceptance/reporting change, deployment evidence and tests.

The narrow 404 proposal requires coherent complete bounded inventory-before,
data=all and inventory-after responses for the identical supported collection
selection. Metadata/id requests, mixed outcomes, framing/schema ambiguity and
unattested deployment behavior fail closed. Historical 44 status-only failures stay
failed. The exclusion proposal preserves entire affected profiles as raw evidence,
IDs/selections and a ledger with unknown lost levels; it cannot accept their returned
science as complete or silently pass quarantine acceptance. Unknown warnings and
schema drift still block the whole chunk. Existing eight quarantines remain intact.
Test-only proposal oracles do not alter production, fixtures or the F01-2 waiver.
No alternate source adapter, live capture or policy activation occurs in this task.

## ADR-0037 - S1-RESOURCE-2 bounded canonical encoding and publication certification

Every actual canonical byte remains charged under the same profile/chunk/run caps.
Bounded per-level C encoding uses a conservative output preflight and only runs
when the result fits every remaining allowance; otherwise the original streaming
path applies. Sorted canonical bytes, numeric semantics, scientific hashes,
rejection precedence and resource diagnostics remain unchanged. The preflight emits
no canonical output and allocates no unbounded encoded profile.

A publication-scoped certificate verifies full scientific membership once for the
first object payload, then requires complete byte-count/SHA-256 equality and
schema/count/row-group checks on subsequent read-backs. Local certification and
first payload remain fully verified and charged. Recovery or rebuilding an intent
creates a new certificate and charges certification again. No payload/row cache,
budget credits, waived raw verification or weakened transactional fences are allowed.
Corruption, cache invalidation, fresh-process/rebuild and exact-boundary tests apply.

The current capacity model uses one persisted run, the actual 1,260-root Jan–Mar
plan and unchanged 10 GiB/six-hour limits, uneven growing slots, revisions, no-op
deliveries and bounded fault/rebuild overhead. Its admitted-authentic derivatives
are labelled synthetic. Whole-worker pipeline memory and writer-only memory are
separate evidence. Even successful measured capacity is not a regional census or
a bound on unknown profile depths, occupied slots or additional retries. No original
budget/deadline is changed; regional feasibility remains a separate gate.

## ADR-0038 - Concrete migration-0007 terminalization candidate; review only

[The guarded command and recovery runbook](docs/stage1-terminalization-review.md)
target only the stopped preserved session. They require separate approval, exact
database/run/environment/scientific manifests, source/function pins and counters,
and database time past the immutable final deadline. Only the existing finalizer
may mutate state; no migration 0008, controller tick, dispatch or ingestion runs.

A serializable transaction retains complete/failed/quarantined rows, fences planned
work to deadline failures and freezes one closed/partial incomplete record. Retry
validates either the original open snapshot or the exact already-closed result;
successful commit is never rejected merely because planned rows are now terminal.
Disposable tests model the 120/44/8/1,088 state shape and terminate real connections
before/after commit. Their small labelled science/catalogue fixture does not clone
or certify the original data. The original procedure remains unexecuted. Expected
exit 3 records incomplete acceptance; stop-only cleanup retains every volume/object.

## ADR-0039 - Owner authorization for Stage 1 completion and Stage 2 (2026-10-07)

Decision recorded from the owner's (Aayush's) instruction in the agent session on
2026-10-07, which the owner confirmed in writing in the same session:

- The owner provided `ARGOVIS_API_KEY` in the git-ignored file `.env.txt` in this
  checkout and authorized its use for live Argovis calls and other network access
  needed to finish Stage 1 and Stage 2.
- The owner authorized operating the preserved acceptance session, including its
  documented terminalization, as part of finishing Stage 1.
- The owner replaced the Astra review gate with the advisor model (Fable): pushing,
  closing the Stage 1 gate and starting Stage 2 follow the advisor's agreement, and
  each such agreement is recorded in PROGRESS.md.
- The owner asked for Stage 1 to be completed and then Stage 2.

Alternatives: keep per-step owner/Astra approvals (rejected by the owner). Unchanged
by this decision: credentials stay out of commands, arguments, logs, fixtures,
reports and Git; limits and scientific/source rules change only through ADRs that
cite measured evidence; historical evidence keeps its stated scope.

## ADR-0040 - Activate S1-SOURCE-2: qualified delivered population (stage1-v3)

Decision under ADR-0039, advisor (Fable) agreed 2026-10-08. The inactive ADR-0036
proposal becomes active for runs admitted with `RUN_POLICY.source_policy =
"S1-SOURCE-2"`, with the receipt clause matched to the observed deployment.

Evidence: `reports/stage1-live-empty-semantics.json` (two of the 44 historical 404
selections, all three roles, repeated three times) and
`reports/stage1-inventory-census.json` (all 1,260 Jan-Mar 2025 weekly leaves): every
empty selection, 338 of 338, returned HTTP 404, `application/json; charset=utf-8`,
chunked, with the same 5-byte body `[\n\n]\n` (an empty JSON array). Non-empty
selections returned 200. The 44 historical 404s are land-dominated tiles.

1. Empty-delivery receipt (§3.2/G05). Only `/argo` requests with exactly
   startDate/endDate/polygon (inventory roles) or those plus `data=all` (profile)
   qualify. A response qualifies only as HTTP 404, `application/json` (any charset),
   complete framing, raw body at most 64 bytes that parses to exactly an empty JSON
   array. Error envelopes, nonempty or malformed bodies, other content types,
   truncation, `id` requests and `/argo/meta` remain failed HTTP 404s. All three
   roles must share one status; a mixed 200/404 triple is retried like a changing
   inventory and fails after the existing selection budget. The receipt is
   persisted as verified raw evidence with `raw_manifest.http_status = 404` and
   proves "no service-returned eligible documents", never "no source science".
2. Whole-profile source-loss exclusion (§8/F04/F05). A profile whose only warning is
   `degenerate_levels`, with a source `_id`, whose remaining schema validates and
   which the chunk's tile owns, gets outcome `excluded_source_loss`: never published,
   returned levels recorded, lost levels `unknown`, and its warning, source ID,
   selection and raw landing kept in the ledger. Any other or additional warning,
   missing identity or schema drift still quarantines the whole chunk.
3. Reports state `S1-SOURCE-2`, receipts by role, the exclusion ledger,
   `acceptance_qualified_with_source_exclusions` when exclusions exist, and never
   `scientific_source_complete = true`. Acceptance still needs zero quarantines and
   zero coverage gaps.

Historical runs are unchanged: their 44 failures and 8 quarantines stay as recorded.

## ADR-0041 - S1-RESOURCE-3: monthly plan v2 and a 40 GiB run canonical-work cap

Decision under ADR-0039, advisor (Fable) agreed 2026-10-08. Measured inputs:

- Census (`reports/stage1-inventory-census.json`): 5,845 unique owned profiles in
  Jan-Mar 2025, 922 non-empty and 338 empty leaves, densest month/tile slot 87.
- Canonical size: 1,214 bytes per level over five authentic profiles (1,162 levels).
- Depth: 699 levels/profile in the original January run; 384 in a February/March
  spot-check (`reports/stage1-depth-spotcheck.json`, 38 profiles, max 1,450). The
  higher January figure is used.
- Amplification: weekly slices republish the whole month/tile slot, about 13
  canonical conversions per profile (capacity model operations; 10.72 GB charged
  for 0.69 GB of content in the original run). With one publication per slot the
  same pipeline performs four (normalization, spool certification, local and object
  read-back).

Decisions:

1. Plan v2 (`indian-ocean-plan-v2`): initial slices are whole UTC calendar months
   clipped to the request, 10-degree tiles unchanged (270 roots for Jan-Mar).
   Adaptive splitting, slot keys, ownership and catalogue semantics are unchanged.
   A full-month `data=all` request on the densest slot returned 200 with 87
   profiles in 2.66 MB (`reports/stage1-monthly-request-check.json`), inside the
   16 MiB response and 256 MiB chunk caps. Splits remain possible and are why the
   cap below carries margin.
2. Run canonical cap 10 GiB to 40 GiB: 5,845 x 699 x 1,214 B x 4 conversions x 2
   margin = 39.7e9 bytes, about 37 GiB, rounded up. Profile 16 MiB, chunk 256 MiB, the
   16 MiB reservation and every request, attempt, level and profile bound stay.
3. The six-hour run limit, two workers and one credentialed request in flight are
   unchanged and are now the binding guard. The time projection is not evidence;
   only the acceptance run measures it.

Week-bucket slots were rejected: they need plan alignment, scheme versioning,
migration of month-keyed catalogue rows and more cross-slot revision moves.

## ADR-0042 - Worker memory compliance criterion

The 1 GiB per-worker bound is enforced, not reinterpreted upward: each worker runs
with cgroup `memory.max` = 1 GiB (the worker refuses to start otherwise). Compliance
means zero `oom` and `oom_kill` events for the worker cgroup during the run and a
pipeline anonymous RSS peak below 1 GiB. The kernel's page-cache-inclusive
`memory.peak` counter is recorded but is not the pass criterion, because reclaimable
file cache is charged to the cgroup and can touch the limit without memory pressure.
The earlier capacity model (peak counter 1024.6 MiB, pipeline RSS 455.1 MiB, no OOM)
is reported under this criterion with both numbers shown.

## ADR-0043 - Run wall-time 12 h and 60 s idle read (stage1-v3 runtime amendment)

Decision under ADR-0039, advisor (Fable) agreed 2026-10-08. ADR-0041 kept the six-hour
run limit as the binding guard and called its time projection unverified. The first
stage1-v3 live run measured it (`reports/stage1-live-throughput-c9af101a.json`,
interrupted after 14 minutes, measurement only):

- About 4.3 MB canonical work per profile (plan v2 works; 5,845 profiles need about
  25 GB, inside the 40 GiB cap), processed at about 0.9 MB/s by one worker: roughly
  5-7 s per profile including fetch and publication, about 10.5 hours for the region.
- Six inventory-before attempts failed as `upstream_transport_failure` after about 21 s:
  full-month inventory queries can take Argovis more than 20 s to the first byte, so
  the 20 s idle-read bound tripped while the 120 s attempt bound had room.
- One worker's anonymous memory peaked at 319 MiB with zero OOM events
  (`reports/stage1-live-memory-c9af101a.json`).

Decisions: the idle-read timeout becomes 60 s inside the unchanged 120 s attempt bound
(a correctness fix for monthly inventories), and the hard run wall-time bound becomes
12 hours (CLI, runtime, migration 0010 table constraint and `admit_run`). One live
worker and one credentialed request in flight stay; two workers in one 1 GiB cgroup
were rejected (would halve the per-worker bound), and two separate worker containers
were deferred as riskier orchestration on a 3 GB host. The 60-second final evidence
reserve, retry counts and every other bound are unchanged.

## ADR-0044 - Set-based publication level checks and an owner-slot index

Advisor (Fable) agreed 2026-10-08. The third live run (session 5f59c62f122295a7) failed
one leaf with `database_deadline` (`reports/stage1-live-commit-5f59c62f.json`): a chunk
of 35 deep profiles (42,374 levels) held the publication transaction past 60 s, and the
controller heartbeat timed out waiting for the run row lock meanwhile. Cause:
`commit_publication` validated and inserted levels one at a time and fetched each
level's canonical value with `science->'levels'->i`, copying the profile's whole level
array per level. A disposable benchmark measured 312 ms for one 1,210-level profile
against 2 ms set-based; cost grew with depth squared, which monthly chunks exposed.

Migration 0011 replaces only that block: one set-based index check
(`invalid_level_index`), one set-based content check (`measurement_content_mismatch`,
same 12 numeric and 24 non-numeric fields), one set-based insert that always stores
the canonical exact values (positive zero), and the unchanged `level_set_mismatch`
count. New tests assert each category and the canonical-value rule. It also adds an
expression index on exactly the `app.owner_slot(...)` expression every catalogue
membership and receipt query uses, so those no longer scan all stored profiles.

Measured on one 10,000-level profile (`tests/stage1/test_publication_scale.py`): the
first set-based version still took 23.5 s because `(jsonb_populate_record(...)).*`
evaluates the function once per output column (about 45); the per-level loop had the
same pattern. Evaluating it once per level through `LATERAL` brought the commit to
1.3 s. The scale test fails above 10 s.

Rejected: raising the 60 s transaction bound (keeps the run row locked and the
controller heartbeat failing), splitting on a level budget (reintroduces retained
re-certification and refetches) and reverting to weekly slices (13x amplification).

## ADR-0045 - Retry window sized to upstream slow episodes

Advisor (Fable) agreed 2026-10-08. The fourth live run (session 8e8da1d40a8ba7f9) failed
one leaf with `upstream_transport_failure`: all four `inventory_after` attempts for
January 110E/-50S timed out at the 60 s idle read between 11:14 and 11:18 UTC
(`reports/stage1-live-transport-8e8da1d4.json`). A bounded probe during the episode
took 80.2 s for that month inventory; uncached month and week inventories took 1.2-1.6 s
afterwards. The slowness was a server episode of at least 15 minutes, not request
size, so splitting would not help. The 2/4/8 s backoff let four attempts span only
about four minutes.

Decisions: backoff maxima become 60/180/300 s with equal jitter (half the maximum plus
a random half), a contract wording change from full jitter, so four attempts span
about 9-16 minutes; Retry-After still wins when longer and stays capped at 300 s; four
attempts per logical request are unchanged. The idle read becomes 110 s inside the
unchanged 120 s attempt bound; the first-byte latency distribution during episodes is
unmeasured, so the backoff, not this value, carries the robustness. Waits heartbeat
every 10 s, so the 10-minute chunk lease holds. With one worker an episode now stalls
the run instead of failing it; the 12-hour bound and the stall alarm cover that.
Credentialed probes are not run while an acceptance run is live.

## ADR-0046 - missing_basin is an informational source warning

The fifth live run (session 7153be6379df84de) completed 269 of 270 leaves; one chunk
(March, 50E/-20S) quarantined with `upstream_data_warning` because profile
`1902191_253` (50.50E, 14.00S) carried `missing_basin`
(`reports/stage1-live-warning-census-7153be63.json`). Across all 5,931 landed profile
documents the only warnings were 31 `degenerate_levels` and this one `missing_basin`.
The pinned OpenAPI 2.36.2 enumerates exactly four warnings: `degenerate_levels`,
`missing_basin`, `missing_location` and `missing_timestamp`.

The pinned translator (revision cbf2bb48, `util/helpers.py`, SHA-256 279af8ef...,
re-verified 2026-10-08) adds `missing_basin` only when the location is present and the
0.5-degree basin mask is land at every surrounding point (basin = -1). Position, time
and measurements are unchanged; FloatChat does not use the basin label.

Decision (stage1-v3, S1-SOURCE-2): a profile whose warnings are a duplicate-free subset
of {`degenerate_levels`, `missing_basin`} and that has a source `_id` validates with the
warnings stripped. `degenerate_levels` keeps the whole-profile exclusion (ADR-0040);
`missing_basin` alone publishes normally, with the warning kept in the immutable raw
landing and in the pre-commit outcome evidence. `missing_location`, `missing_timestamp`,
any repeated or unknown warning, a missing identity or schema drift keep the strict
whole-chunk quarantine, because ownership cannot be established without a real
position and time. The processor probe covers all five cases.

## ADR-0047 - PostgreSQL work queue with acquire and process pools; per-environment concurrency

Decision under ADR-0039 per the owner decisions of 2026-10-08 recorded in
`docs/stage1-v4-execution-design.md`; contract version stage1-v4. Summarizes
`docs/v4-packages/D.md` (queue, controller, worker pools, migration 0012) and
`docs/v4-packages/H.md` (acceptance topology and memory sampler). Amends contract §8.1
(acquire-to-process hand-over), the §9 concurrency/memory row, the §9 retry paragraph
(Celery autoretry, opaque task IDs) and §10 (Celery Beat). Supersedes ADR-0043's deferral of
two worker containers, the "two workers" part of ADR-0041 decision 3 and the
single-container reading of ADR-0042's criterion.

Measured inputs:

- The serial pipeline is one worker alternating between 90-100% of one core and 10-40% while
  it waits on the upstream or the database (`reports/stage1-perf-live-cpu-sample.txt`,
  `docs/ingestion-performance-review.md` §3.1). The census-weighted serial model is
  3.14-4.47 h: HTTP selection 1.12-2.45 h, metadata 0.55 h, worker CPU 1.14 h, COPY and
  commit 0.33 h (`reports/stage1-perf-run-model.json`).
- Celery and Redis overhead was measured as negligible (planned-to-fetching 0.1-5 s with an
  idle worker in session c9af101a). This change is therefore not a speed measure; the owner
  decision of 2026-10-08 is its authority.
- One worker's anonymous peak was 280-335 MiB in live runs (`reports/stage1-live-memory-*.json`);
  the 3.7 GB host carried the six live containers at about 1.0-1.3 GB with 2.1 GB available
  (review §3.6). No measurement exists for the two-container topology: package H ran no
  Docker command.

Decisions:

1. Queue. `app.processing_ticket` gains `kind` (`acquire` or `process`), `claimed_by`,
   `claimed_at` and `created_at`; it is unique on `(chunk_id, fence, kind)` and has a partial
   index on unstarted tickets. `app.claim_ticket(kind, worker)` claims the oldest ticket with
   `FOR UPDATE ... SKIP LOCKED` and returns only a ticket that `app.start_worker` would accept:
   matching epoch and fence, live chunk and controller leases, open and uncancelled run, before
   the work deadline, chunk not terminal. A claimed ticket whose worker never started is handed
   out again after two minutes; `started` still admits exactly one executor
   (`duplicate_delivery`). Tickets carry opaque IDs only, as Celery tasks did. Celery, Celery
   Beat and Redis are removed from the workers and the acceptance Compose project.
2. Two worker kinds. One acquire process per environment runs `Processor.land()` in N threads
   (ADR-0048). A pool of M single-use spawn-context processes runs `Processor.process()` with
   sources that must find existing landings (`require_existing`); the parent claims the ticket,
   a killed child frees its slot at once and prints `worker_lost`, and its chunk lease expires
   into recovery. Only the acquire process ever holds the Argovis key.
3. Hand-over under one claim. After `land()` returns `landed`, the acquire worker creates the
   `process` ticket under the same epoch and fence, so normal phase progress still consumes no
   extra claim (§8.1) and a healthy chunk costs one claim. The controller issues tickets by
   phase only for recovery claims: `acquire` for planned and fetching chunks, `process` for
   landed, validating and publishing chunks. If the hand-over fails or the acquire worker dies
   between `landed` and the hand-over, the lease lapses and the chunk is re-queued under a new
   budgeted claim.
4. Leases while waiting. Every controller tick calls `app.extend_unstarted_leases(run, epoch)`,
   which renews the 10-minute lease of nonterminal chunks whose newest fence has an unstarted
   ticket. It never revives a lapsed lease and never touches a started or superseded ticket, so
   queue wait spends no processing claim and a worker that dies after starting is still
   recovered by a claim. Consequence: when no worker consumes a queue, the waiting chunks stay
   leased and count against `max_active_chunks`, and the run ends at its work deadline
   (`deadline_expired`) or by cancellation instead of `recovery_budget_exhausted` after four
   lapses.
5. Per-environment concurrency. `ingestion_environment.max_active_chunks` (default 8, range
   1-64) replaces the constant 2 in `app.claim_chunk` and in the controller; chunks that wait
   `landed` for the process pool count against it. `ingestion_environment.upstream_slots`
   (default 4, range 1-16) is the ceiling for `acquire --slots`; a larger request exits with
   `acquire_slots_exceed_environment`. Process workers come from `INGESTION_PROCESS_WORKERS`
   (design default `min(4, cpu)`), acquire threads from `INGESTION_ACQUIRE_SLOTS`. The
   acceptance Compose defaults are 4 acquire slots and 2 process workers on this 3.7 GB host;
   the documented production sizing for an 8 GB host is 4 process workers in a 4 GiB container.
   The defaults 8 and 4, the two-minute re-claim, the 1 s idle poll, the 30 s backoff cap and
   the 3,600 s default `compact` budget were chosen without a measurement behind them.
6. Memory. Each process worker is bounded to 1 GiB. `bounded_worker_memory` accepts a cgroup
   `memory.max` of at most 1 GiB, otherwise lowers the soft `RLIMIT_DATA` to
   `INGESTION_WORKER_MEMORY_BYTES` (default 1 GiB, accepted range 128 MiB to 1 GiB, so
   configuration can reduce the bound but not raise it). It never uses `RLIMIT_AS`, which breaks
   pyarrow's allocator (design §2); design §4.4 still says `RLIMIT_AS` and is the inconsistent
   text. One acquire process shares a single data limit across its threads.
7. ADR-0042 criterion for the two-container topology (package H). The memory report passes only
   if both an acquire (or live-acquire) container and a process container were sampled and every
   container shows zero `oom` and `oom_kill` events and an anonymous peak below its own
   `memory.max`. `memory.max` must equal exactly 1 GiB for the acquire containers; for the
   process container it must only be finite (2 GiB here, 4 GiB in production). The per-worker
   1 GiB bound inside the process container is `RLIMIT_DATA`, which the cgroup counters cannot
   see; the report therefore proves the container, not each worker.
8. Scheduling. `floatchat schedule` replaces Celery Beat: one UTC-daily admission run by cron or
   a systemd timer, serialized by advisory lock `(164993423, 2)`. Outcomes `created`, `existing`,
   `recover`, `overlap_skip`, `live_ingestion_disabled` and `schedule_already_running` exit 0;
   `acceptance_schedule_disabled` exits 2; `scheduling_failed_no_sensitive_diagnostics` exits 5.
   `beat_scheduler_already_running` is renamed `schedule_already_running`. The §10 admission
   lease, overlap record, watermark and live-disabled flag rules are unchanged.
9. Redis. Stage 1 workers and the acceptance project need no Redis. The Stage 0 API still
   requires it (`redis_url` configuration and the readiness check), so the dev Compose keeps
   `redis`; it no longer starts a worker service.

Rejected: issuing the `process` ticket only after the lease expires (a landed chunk would idle
up to 10 minutes and spend one of four processing claims per chunk); `multiprocessing.Pool`
(never completes a task whose worker was killed, which leaks the slot on an OOM kill); each
child claiming its own ticket (an idle queue would cost an interpreter start per poll); keeping
Celery on a speed argument (negligible overhead); two workers inside one 1 GiB cgroup (ADR-0043).

Unchanged: control epochs, fencing, 10-minute leases with 60-second heartbeats, the four
controller, processing and publication claims, the §8.1 recovery table, the state machine, run
bounds, credential handling, the 12-hour bound.

Verified on the integrated head (2026-10-08): migration 0012 applies on the foundation image and
`tests/stage1/test_queue_sql.py` passes inside the stage1 integration suite (114 passed, 0
failed, `docs/v4-packages/INTEGRATION-1.md`); offline, 160 tests passed for the queue,
controller, CLI and worker. Not verified: the acceptance Compose topology and the memory-sampler
wiring have not run under Docker (the next `prepare` is their first run); nothing watches the
process container during `execute`, so a dead parent stalls chunks until the run deadline;
tickets that lost their fence stay in the table (inert, bounded by claims).

## ADR-0048 - Adaptive upstream concurrency and thread-safe transport

Decision under ADR-0039 per the owner decisions of 2026-10-08 (adaptive parallel Argovis
requests on one key, start at 4, back off on HTTP 429, no multi-key rotation) recorded in
`docs/stage1-v4-execution-design.md`; contract version stage1-v4. Summarizes
`docs/v4-packages/E.md`. Amends the §9 concurrency/memory row ("1 credentialed upstream request
in flight"), the §9 I/O deadlines row and the §9 retry paragraph. The review
(`docs/ingestion-performance-review.md` candidate 10) asked that the owner check the Argovis
usage terms first; no report on this branch records that check or any Argovis-side rate limit.

Measured inputs:

- HTTP selection is 1.12-2.45 h of the serial 3.14-4.47 h run and metadata 0.55 h
  (`reports/stage1-perf-run-model.json`; role means from
  `reports/stage1-live-transport-8e8da1d4.json`: inventory_before 24.6 s, data=all 12.2 s,
  inventory_after 2.9 s). With one request in flight the optimistic floor for Jan-Mar through
  Argovis is about 0.8-1.1 h (review §1).
- No measurement of the effect of concurrency exists. `reports/stage1-v4-bench-E.json` uses a
  fake transport; the 33 thread tests in `tests/stage1/test_transport_threads.py` use
  socketpairs; the acquire threads were exercised only through fakes. The real Argovis
  behaviour at 4 requests in flight, including during a slow episode (ADR-0045), is unmeasured.

Decisions:

1. Up to N credentialed requests may be in flight, where N is the acquire process's `--slots`
   and at most `ingestion_environment.upstream_slots` (default 4). Each permit maps to advisory
   lock `(164993423, slot)` through `Repository.upstream_slot(authority, deadline, slot)`, so a
   second acquire process cannot exceed N. One key is used; there is no key rotation.
2. `UpstreamGovernor(permits, pause=60, restore_after=20)` paces the requests in process.
   `acquire` blocks and returns the lowest free slot; on HTTP 429 the permits halve (floor 1;
   a burst of in-flight 429s can go 4, 2, 1) and no new request starts for the larger of
   Retry-After and 60 s; every 20 consecutive non-429 completions restore one permit up to N.
   Only 429 reduces permits. Timeouts, 5xx and transport failures count as completions toward
   restoration. This is the stated behaviour, and the review's warning that concurrent requests
   amplify retries during a slow episode is not mitigated by the governor itself; the backoff of
   ADR-0045 is.
3. The governor is advisory pacing, not a retry owner. The durable controller and owner stay the
   only retry owner: at most four attempts per logical request, equal-jitter delays over maxima
   60, 180 and 300 s, Retry-After capped at 300 s (ADR-0045). Retry-After additionally lengthens
   the governor's pause.
4. The permit and the advisory lock cover the request only. They are released before any retry
   delay and before sanitization, publication and `finish_attempt`, which now run after the
   lock.
5. The transport is thread-safe and no longer uses a POSIX alarm. DNS, connect and TLS share the
   10 s budget; the 110 s idle read is re-armed with `settimeout(min(110, left))` before each
   read; the 120 s attempt bound (or the run bound) is checked after each read. Connect-phase
   timeouts and errors after the bound map to `io_deadline`; idle-read timeouts and other socket
   errors map to `upstream_transport_failure`; both stay retryable. `empty_receipt` lets
   `io_deadline` through instead of making it a permanent 404. One process-wide TLS context
   replaces one per connection. The numeric bounds of §9 are unchanged.
6. Known gaps of the timing model: `getaddrinfo` has no timeout, so a DNS overrun is rejected as
   `io_deadline` only after it returns; a single `read(65536)` that dribbles bytes inside the
   idle timeout cannot be interrupted until it returns, so the 120 s bound is exact between
   reads, not inside one; object writes are bounded per socket operation, not in total. Reads
   from the object store check the bound between 64 KiB parts (ADR-0050).
7. Each acquire thread owns its `Repository`, budget repository, `RequestOwner` and `Processor`;
   only the governor and the TLS context are shared.

Rejected: key rotation (owner decision); reusing HTTPS connections to the pinned address (review
candidate 14, not implemented: still `Connection: close`); single-flight per metadata pointer
(two threads that miss the same float both fetch it; the cache upsert only moves forward, so
this is harmless).

Unchanged: the pinned host, port 443, address validation and no redirects (§9), the credential
rules, the 16 MiB response bound, 50,000 HTTP attempts per run, the retry counts.

Not verified: the governor's counters (`snapshot()`: observed 429s, lowest permits, restored
permits) exist in process only; no report or persisted evidence carries them (package H did not
implement it), so a live run cannot show whether the governor engaged. Two acquire processes
both start at slot 1 and wait on its lock instead of trying slot 2 (correct, not optimal). No
wall-clock claim is made for this ADR.

## ADR-0049 - Float-metadata cache with per-chunk cache-origin manifests

Decision under ADR-0039 per the owner decisions of 2026-10-08 recorded in
`docs/stage1-v4-execution-design.md`; contract version stage1-v4. Summarizes
`docs/v4-packages/E.md` (cache logic) and `docs/v4-packages/D.md` (migration 0012 table and
function). Amends contract §3.2 (metadata pointer resolution), the §9 requests/data row and the
§11 raw-evidence rule that identical blobs may serve many attempts.

Measured inputs:

- About 2,000 `/argo/meta` requests per Jan-Mar run at a 0.99 s mean (103 samples) are 0.55 h of
  serial time, and each request costs four object-store operations and three or four database
  transactions: about 8,000 and 6,000 per run (review §3.5 and §4.4,
  `reports/stage1-perf-run-model.json`).
- `reports/stage1-v4-bench-E.json` (fake transport, 12 chunks, 16 distinct floats, 5 metadata
  requests per chunk, 3 selection requests per chunk): HTTP attempts in one run fall from 96 (60
  metadata) to 52 (16 metadata) with 44 attempts of origin `cache`; a second run created 20 days
  later needs 36 (no metadata request); a second run created 45 days later needs 52 again.
  The 16-of-60 repeat ratio is fixed by the scenario. The real share of repeated floats in a
  Jan-Mar run has not been measured, so the saving at 2,000 requests is unknown.

Decisions:

1. `app.float_metadata_cache(environment_id, pointer, raw_manifest_id, run_id, retrieved_at)`,
   primary key `(environment_id, pointer)`, restrictive foreign keys to the environment, raw
   manifest and run. `app.metadata_cache_put` upserts only forward in time and refuses a manifest
   that is not this run's in this environment (`invalid_metadata_cache_entry`). The application
   role has no privilege on the table. Only `/argo/meta?id=` requests of role `metadata` are
   cached.
2. Reuse predicate: a cache row is usable when `retrieved_at >= created_at_actual_utc - 30 days`
   of the current run, with no upper bound, where the anchor is the run row's actual creation time
   read once per owner. The reference time T bounds scientific eligibility, not evidence
   freshness: a first version bounded by T almost never hit, because chunks are fetched after T
   and an acceptance run's T (2025-04-01) lies a year before a live fetch. The design brief's
   wording (within 30 days before T) is replaced by this predicate. The 30 days are a policy value
   chosen pending measurement; the stated reason (metadata rarely changes) is not measured.
3. A hit is still a per-chunk landing. The owner reads the cached object back and verifies length,
   SHA-256 and versions, records an attempt with origin `cache` (`recorded_reserve`), and finishes
   it as `verified_raw` with a new manifest id that points at the same immutable object
   (`sanitization.input_origin = "cache"`, the cache manifest and inherited validation). No
   request, no object write and no `validate_raw` happen. Every chunk therefore owns a
   `verified_raw` attempt per metadata request, `verified_landing` finds it on reload, and replay,
   which resolves each chunk's own manifest by logical request key, keeps its identity. An
   unverifiable cache entry is a miss (refetch and replace), not `landing_unavailable`.
4. A hit is not an HTTP attempt: the 50,000 HTTP attempts per run count real requests only, and
   reports show hits as origin `cache` in `payload_accounting`.
5. Fixture and replay inputs and the GDAC source never consult the cache. Replay still resolves
   predecessor manifests.
6. A metadata raw manifest may point at an object landed by another chunk or another run
   (objects are content-addressed), which §11 already allows.

Rejected: bounding reuse by T (nearly never hits); reusing an object without a per-chunk attempt
(replay would fail with `replay_selection_unavailable`); caching the three selection roles
(only metadata is stable enough to share; the selections are the data).

Unchanged: the metadata bytes, canonical output and hashes (metadata affects `platform` only),
`argovis-core-v1` mapping, the four attempts per logical request.

Verified on the integrated head (2026-10-08): migration 0012 (table, function, `cache` origin)
applies on the foundation image and `request_owner_probe.verify_metadata_cache` executed inside
the combined processor integration case (`tests/stage1/processor_probe.py`, passed). Open:
`Repository.metadata_cache_get` returns no stored `sanitization`, so a hit manifest carries a
synthesized one rather than a copy of the original evidence.

## ADR-0050 - Verification by hash: write-once Parquet, Arrow-equality verification, checksum-verified upload, sampled audit

Decision under ADR-0039 per the owner decisions of 2026-10-08 recorded in
`docs/stage1-v4-execution-design.md`; contract version stage1-v4. Summarizes
`docs/v4-packages/C.md` (Parquet, objects, MinIO) and the validate-once part of
`docs/v4-packages/E.md`. Amends contract §7 publication steps 3-5 and the S1-RESOURCE-2
implementation note; keeps ADR-0037's certification reuse rule (the first payload is now the one
`write_snapshot` verified).

Measured inputs (87 profiles x 699 levels = 60,813 levels, synthetic clone, memory store, shared
host, so absolute times are noisy):

- stage1-v3 baseline (`reports/stage1-v3-bench-chunk-baseline.json`): `write_snapshot` 17.69 s of
  which `verify_snapshot` 10.85 s; `publish_verified` 9.83 s; `validate_raw` 2.05 s.
- stage1-v4 (`reports/stage1-v4-bench-chunk.json`): `write_snapshot` 3.117 s including a 1.065 s
  Arrow-equality scan; `publish_verified` 0.011 s; `validate_raw` 0.215 s.
- Package C (`reports/stage1-v4-bench-C.json`): `write_snapshot` 25.6 s to a best of three of
  2.75 s (the same code ranged 1.7-14.7 s under neighbours' load; interleaved in one session the
  v3 module took at least 16.29 s and the new one at least 2.12 s); `publish_verified` 12.0 s to
  0.013 s. Informational: an uncertified verifier call 9.4 s and `write_snapshot(audit=True)`
  10.2 s.
- Package C's offline emulation of the 1 GiB writer proof input (4 and 2 profiles of 10,000
  levels with a 65,536-byte sampling header) peaked at 257 and 290 MiB anonymous (v3 writer, 2
  profiles: 212 MiB) with identical Parquet bytes; this was a scratch run, not a report, and the
  integration test itself was not run.

Decisions:

1. `write_snapshot` builds Arrow arrays once (the mapper's `level_table` plus the per-profile
   columns) and writes with the unchanged `WRITER_OPTIONS`. The Parquet bytes, the
   `normalised/sha256/<hex>` keys, `membership_sha256`, `schema_sha256` and `storage_comparison`
   are identical to the stage1-v3 writer (permanent test
   `test_arrow_rows_equal_rows_oracle_and_file_bytes_equal_v3`). The spilled Arrow batches are
   re-cut to 64 rows from each row-group start, because Parquet page cuts depend on Arrow chunk
   edges.
2. Verification method `arrow-equality-v4` replaces the row-by-row first verification. The file
   is reopened and checked: schema equality including metadata, the total-row and row-group
   bounds, row-group sizes equal to the spill's, profile segments and their constant header,
   hash and alias, `level_index` equal to position, the profile hash recomputed from the stored
   header re-framed around the concatenated `canonical_level` strings (never re-encoded from
   dicts), and `Table.equals` against the spilled rows per batch. The verdict is raised after
   every profile hash has been checked and is named by the first differing column. Identity
   order, alias uniqueness and the resource bounds are applied while writing, from the strings in
   hand. Rejection categories keep their meaning.
3. Two checks of the old row-by-row pass now run only in the audit: each numeric column value
   re-derived from its exact text, and each level's embedded `level_index` against its column.
   On the Arrow path they hold by construction, because the float columns and the canonical text
   are both outputs of one `map_profile`/`level_table` and the read-back must equal those
   columns. A mapper that emitted a float column inconsistent with its canonical text would be
   caught by the audit only.
4. Certificate: `write_snapshot` returns a `PublicationSnapshotVerifier` certified for the file's
   exact SHA-256 and byte count. A certified verifier runs the light check (SHA-256, length,
   schema, row groups, counts); an uncertified one still performs the full first call. There is no
   payload cache, a certificate does not cross a process or an intent, and recovery or a rebuild
   writes and certifies a new file.
5. `publish_verified` validates the payload once, then `write_immutable`: one conditional PUT
   (`If-None-Match: *`) with `ChecksumAlgorithm=SHA256` and the payload digest, which the server
   verifies. `stat` (HEAD with checksum mode) must then report the byte count and, when the store
   returns one, the same SHA-256 (`object_checksum_mismatch`). No `tmp/<intent>/<id>` object is
   written any more and the temporary-to-final copy with a second read-back is gone; a
   `temporary_key` is still validated. A 412 (key exists) is not trusted: `stat` must agree on
   size and stored checksum, and when the server holds no SHA-256 the bytes are read back and
   hashed, which closes the equal-length hole of a length-only comparison. An existing key is
   never overwritten. The codes `BadDigest`, `InvalidDigest`, `XAmzContentChecksumMismatch` and
   `XAmzContentSHA256Mismatch` mean the bytes did not match and never fall back. A server that
   refuses the parameters (HTTP 501, `NotImplemented`, or a 400 naming the checksum) disables
   checksums for the life of the store and every later plain write is verified by a full
   read-back.
6. Raw objects use the same path. `raw` widens from a boolean to `.json` (true) or `"nc"`
   (`raw/sha256/<hex>.nc`, used by ADR-0052). Raw bytes are decoded by `validate_raw` once per
   landing; reloading an existing landing trusts the stored bytes, SHA-256 and versions. In the
   12-chunk scenario of `reports/stage1-v4-bench-E.json` the `validate_raw` calls fall from 384
   (baseline) to 156 (package E's modules) and to 52 (with package C's objects as well).
7. Audit. `write_snapshot(audit=True)` additionally runs `verify_snapshot` row by row and
   requires its four evidence values to equal the Arrow ones (`object_validation_mismatch`);
   `publish_verified(audit=True)` additionally reads the object back and revalidates. The review
   proposed running this on every Nth chunk or on every chunk in acceptance mode. This ADR does
   not set the cadence, no measurement supports a value, and nothing calls `audit=True` today
   (no processor setting exists): the periodic audit is a capability, not a running control, until
   the cadence is decided and wired.
8. The default path no longer charges the run counter for a verification re-encode (one fewer
   encode per profile); `audit=True` charges as before. Every canonical conversion actually
   performed is still charged (ADR-0037).
9. Categories. New or surfaced: `object_stat_failure` (added to `FAILURES`, so a transient HEAD
   failure after the PUT fails the chunk instead of quarantining it), `invalid_object_checksum`,
   and `io_deadline` from `MinioStore.read`, whose stream loop now checks the bound before every
   64 KiB part. The light certificate check reports `parquet_schema_mismatch` or
   `object_validation_mismatch` where it used to say `invalid_parquet`. `write_snapshot` no longer
   masks `object_size_limit` or `snapshot_deadline` at a group edge with a closed-file error.

Rejected: keeping the temporary object and its copy (two extra round trips for a proof the server
checksum now gives); a length-only comparison on an existing key; trusting a 412 without a stat;
dropping verification of the stored object (the stat after the PUT is required).

Unchanged: SHA-256 of the actual object bytes as the content checksum, immutable
content-addressed keys, raw verification, database fencing and the single atomic commit, the
Parquet schema (`core-parquet-v1`) and writer options.

Verified on the integrated head (2026-10-08): the pinned MinIO release
(`RELEASE.2025-10-15T17-29-55Z`) accepts `If-None-Match: *` together with the SHA-256 checksum,
rejects a wrong checksum and stores nothing, and returns the checksum on HEAD
(`tests/stage1/test_minio.py` integration case running `tests/stage1/minio_probe.py`, passed);
the 1 GiB cgroup writer proof in `tests/stage1/test_resources.py` passed on the v4 writer
(`reports/stage1-parquet-resource.json`). The chunk benchmark records `write_snapshot` 3.1 s and
`publish_verified` 0.011 s on 87x699 (`reports/stage1-v4-bench-chunk.json`).

## ADR-0051 - Per-chunk publication parts, slim staging with binary level COPY, jsonb-free commit, compaction, in-memory candidates

Decision under ADR-0039 per the owner decisions of 2026-10-08 recorded in
`docs/stage1-v4-execution-design.md`; contract version stage1-v4. Summarizes
`docs/v4-packages/F.md` (migration 0013, repository, spool, processor publish path, selector,
compaction) and its downstream effects on `docs/v4-packages/D.md` (`compact` command). Amends
contract §7 (the definition of a generation, publication steps 6-8), §7.2 (selection),
§9 (certified spool reuse), §11 (stored-snapshot reconciliation) and ADR-0044 (the commit-time
level content check). Supersedes ADR-0034's certified spool reuse for candidate bytes produced
in the same process.

Measured inputs:

- Review §3.2 and §3.4: staging repeated every level, 143.8 MB of NDJSON for 74.3 MB of canonical
  content (87 x 699); COPY 4.0 s; commit 16.5 s into an empty partition but 34.0 s into one
  already holding 15,378 rows (unexplained); a successor chunk in a populated slot paid a 19.9 s
  retained read-back (`reports/stage1-perf-db-probe.json`,
  `reports/stage1-perf-db-probe-87-alone.json`).
- Offline, no database (`reports/stage1-v3-bench-chunk-baseline.json` against
  `reports/stage1-v4-bench-chunk.json`): staged bytes 143,764,696 to 83,222,450;
  `spool.prepare` 4.852 s to 0.006 s; `spool.membership` 1.863 s to 0.0 s; the 2.359 s
  `spool.profiles` re-read no longer exists; `spool.write_candidates` 4.449 s replaced by
  `spool.candidates` 0.378 s plus `spool.level_tables` 0.263 s.
- Package F's scratch script (not under `reports/`): client side of the binary COPY 2.7-4.1 CPU-s
  and a 487 MiB peak RSS for 87 x 699.
- Not measured: the commit on the new path. It needs PostgreSQL, and `test_publication_scale.py`
  (10,000-level profile and an 87 x 699 chunk under 10 s) has not run. The expectation, from the
  work removed, is a commit under 10 s that does not grow with the retained slot size.

Decisions:

1. Parts. A chunk publishes one Parquet part per changed slot containing only its accepted
   profiles; the retained population is not read back. `dataset_partition` gains `kind`
   (`part` or `snapshot`) and `part_ordinal`; the unique `one_active_generation` index becomes
   `one_active_snapshot` (at most one active snapshot per slot) plus a non-unique active index.
   The catalogue state of a slot is its membership manifest together with the active parts and
   the at most one snapshot that hold those rows; this replaces §7's "a generation contains the
   full currently accepted stored profile/level set". Generations are allocated as
   `max(generation) + 1` per slot for parts and snapshots and no longer equal `slot_version`,
   because compaction adds a generation without a membership change. Every commit or compaction
   re-stamps all active objects of the slot with the new `slot_version`, so
   `committed_active_partitions` keeps its predicate and a stale object still never selects.
2. Incremental manifest. `commit_publication` edits `logical_partition_slot.membership_manifest`
   (drops replaced and moved-out ids, adds the chunk's entries, orders by profile id) and checks
   it against the stored population with the index-backed `app.audit_slot_manifest`. For every
   changed slot the generation must declare exactly this chunk's accepted profiles in the slot
   (`stored_snapshot_membership_mismatch` otherwise). Nothing is superseded except a slot whose
   manifest becomes empty (§7 outcome 3). Slots of generations and receipts are locked in one
   ordered statement, which removes a deadlock class between concurrent chunk commits.
3. Slim staging. `ingestion_staging.candidate` holds identity fields, `content_hash`,
   `revision`, `raw_manifest_id`, the canonical text and `level_count`, with no `levels` array.
   Levels go through binary `COPY` into the UNLOGGED `app.measurement_staging` (key run, chunk,
   fence, occurrence, level; 36 value columns; one statement-level trigger asserts the fenced
   authority per COPY instead of per row). The commit inserts levels set-based from that table
   with no jsonb expansion, then deletes them; `core_measurement.canonical_level` and
   `app.canonical_level_values` are dropped. UNLOGGED is deliberate: the rows are transient and
   every staging call restages both candidates and levels.
4. Rule change to ADR-0044. Stored floats are the staged Python values, not values re-derived from
   the canonical text in SQL. ADR-0044's positive-zero rule holds because `scientific_number`
   normalizes zero in Python. The per-level content comparison (`measurement_content_mismatch`)
   leaves the commit and becomes the sampled audit `app.audit_levels(chunk, sample)`; the
   commit keeps `level_set_mismatch` and `invalid_level_index`. As a result nothing in the commit
   path compares each stored float with its canonical text. `Repository.audit_levels` exists; no
   worker calls it, and its sample size and cadence are not decided here.
5. Selection and readers. `select_active_partitions` returns every active part and snapshot of a
   slot plus `Selection.manifests[slot]`; one unreadable object is a gap for the whole slot. A
   reader keeps a row of a part or snapshot only if its `(profile_id, profile_hash)` is in the
   manifest; the same pair in two objects (a profile reverted to older content) has identical
   rows, keep one. Rows of replaced or moved profiles stay in older parts until compaction. This
   binds Stage 2.
6. Compaction. `app.compact_slot`, `Repository.compact` and `floatchat compact` merge a slot's
   active objects into one snapshot in one transaction that proves the base version, manifest
   equality and that the active objects are exactly the superseded set. The snapshot row inherits
   `intent_id`, `run_id` and `chunk_id` from the newest part it replaces (the columns stay NOT
   NULL). Compaction reads all active objects of the slot (guard: 256 MiB), rebuilds profiles
   from Parquet rows with hash-checked `restore_profile`, charges no canonical budget (it has no
   run authority) and is CPU-heavy in Python. Nothing schedules it yet.
7. In-memory candidates. `ProfileSpool` keeps the module and class names but holds the chunk's
   candidates in memory: no SQLite, no re-encoding, no retained read-back. Canonical bytes
   produced by `map_profile` in the process are reused without a round-trip certification, which
   ADR-0034's certified reuse (§9) had required; stored profiles are compared by hash
   (`science_hashes`) and charge no budget. The certification cache of §9 no longer exists
   because no retained population is read. The Parquet part is verified by hash (ADR-0050).
8. Receipts. Python predicts the post-commit population (stored now, minus departures, plus
   arrivals) and reads stored counts only where unsure; SQL rechecks. Changed slots are protected
   by the generation base check and receipt-only slots by a new `base_version`; a mismatch
   rebuilds (`publication_base_changed`, four publication attempts) instead of quarantining as
   `coverage_disposition_mismatch`.
9. Failure classification. `SAFE_DATABASE_CATEGORIES` now contains every `RAISE EXCEPTION` name
   of migrations 0012 and 0013. Those used to surface as `database_failure` (chunk failed); none
   of them is in `FAILURES`, so `terminal()` now classifies them as quarantined. Whether
   `landing_retry_exhausted` or others should fail instead is open.
10. Reports. `reconciliation_snapshot` reads members from the manifest (parts overlap after a
    replacement); the persisted report adds `active_partitions`, `active_part_count` and
    `active_snapshot_count`.

Rejected: weekly slices (ADR-0041); nullable ids with a `LEFT JOIN` view for snapshots (kept the
columns NOT NULL and inherit); keeping jsonb levels in staging; reading back the retained
population at publish time.

Unchanged: per-profile hashes and canonical bytes, `core-parquet-v1`, identity resolution,
revision comparison, outcomes, coverage receipts, fences and leases, the one fenced transaction
per chunk.

Verified on the integrated head (2026-10-08): migration 0013 applies on the foundation image;
the v4 cases of `test_database.py`, `test_publication_scale.py` (87x699 chunk committed under
10 s), `repository_probe.py`, `processor_probe.py` and `capacity_probe.py` (five parts compacted
into one 40-profile snapshot, `reports/stage1-publication-capacity.json`) pass in the stage1
integration suite. Measured in a disposable database (`reports/stage1-v4-perf-db-probe.json`):
87x699 staging COPY 3.8 s plus commit 3.2 s against 4.0 s plus 16.5-34 s before (ADR-0044 path);
pooled COPY+commit 107 µs per level against 408; the successor chunk's slot reads take
milliseconds against the 20 s retained read-back. Memory: the in-memory set holds level dictionaries of about 2 KB per level, so at
the contractual cap (256 MiB canonical, 2,000,000 levels) a chunk would exceed the 1 GiB worker
bound and end in `MemoryError` or a cgroup kill rather than a clean category; the caps are
unchanged here and lowering them or staging Arrow instead of dictionaries needs a decision.
Existing slots must have manifests equal to their stored population or the commit fails with
`stored_snapshot_membership_mismatch`. `compact` enumerates slots with its own SQL against the
0013 view, which is unverified; `Repository.compactable_slots` is the alternative list.

## ADR-0052 - GDAC NetCDF bulk source with the gdac-core-v1 exact-text rule

Decision under ADR-0039 per the owner decisions of 2026-10-08 (build the GDAC bulk source now;
downloads from data-argo.ifremer.fr allowed) recorded in `docs/stage1-v4-execution-design.md`;
contract version stage1-v4. Summarizes `docs/v4-packages/G.md`; mapper hooks are in
`docs/v4-packages/B.md`. Amends contract §9 (the approved host and routes), §11 (fixtures and
evidence) and §3.2 (completeness and the three roles). Adds a second source population; the
Argovis source is unchanged.

Observed inputs (package G, 2026-10-08, scratch scripts, not recorded under `reports/`):

- The listing `https://data-argo.ifremer.fr/geo/indian_ocean/2025/01/` has one file per UTC day,
  `YYYYMMDD_prof.nc`, 31 files for January and 28 for February 2025, 2.8-8.0 MB each. The global
  index `ar_index_global_prof.txt.gz` is 58,734,918 bytes and 3,418,915 lines. The 2025 daily files
  were last modified between 2026-09-08 and 2026-10-07: they are regenerated upstream, not
  immutable.
- Download rates from this WSL host were 5-47 KB/s (the index took about 26 minutes, a daily file
  2-3 minutes); the production host is unmeasured, and a one-year backfill (about 365 files,
  1.8 GB) would take many hours at those rates.
- A basin file is larger than the project region: 79 of 97 (2025-01-15) and 61 of 77 (2025-02-14)
  profiles lie inside `[-60,30] x [20,120]`. For both fixture days the index rows equal the
  NetCDF profiles per tile for all 100 tiles.
- Offline cost: converting one 97-profile file 3.0 s; mapping its 97 profiles 10.6 s (about 0.11 s
  and 0.7-1.5 MB of canonical bytes per profile); scanning a synthetic 3.4M-line index for one
  month 6.4 s.
- The review (§4.9) could not verify the file layout, the download policy or the mirror choice
  offline. The layout is now observed for this one host. No report records a download-policy
  check beyond the attribution string, and no other mirror was examined.

Decisions:

1. Population. GDAC profiles are a separate source population: `source = 'gdac'`, mapping
   `gdac-core-v1`, hash `scientific-json-v2`, specification `gdac-netcdf`, logical keys
   `gdac/core/<yyyy-mm>/<west>:<south>/indian-ocean-v1/gdac-core-v1/scientific-json-v2`.
   Because `source` is a canonical field, a GDAC profile never hashes equal to the Argovis
   profile of the same observation. No cross-source identity rule is defined; Stage 2 must treat
   them as two populations or define one. Argovis stays the daily-increment source.
2. Acquisition. Month x tile chunks as before. The daily basin files are downloaded once into a
   cache shared by all tiles (an `flock` serializes each file) together with the global index
   used for completeness. The NetCDF files are preserved as `raw/sha256/<sha>.nc` through
   `publish_verified(raw="nc")`, once per file for all tiles (a `stat` first skips an existing
   object); they have no `raw_manifest` row and are referenced from the landing manifest
   (`derived_from`). Each chunk lands an Argovis-shaped wire array so the unchanged landing and
   inventory code runs.
3. Transport. A second pinned host, `data-argo.ifremer.fr`, HTTPS port 443, with its own path
   allow-list (the index, a month directory listing, a daily basin file), the same address
   validation and pinned connection with SNI check, no proxy, no redirect, no cookie, identity
   encoding, a streaming size limit (128 MiB default, `gdac_file_size_limit`) and an attempt bound
   of 3,600 s with a 60 s idle read. The Argovis credential is never sent. `gdac.fetch_file`
   reimplements the pinning because the `transport.py` versions are hard-wired to Argovis and
   capped at 16 MiB.
4. The exact-text rule. The "exact" text of a stored value is
   `numpy.format_float_positional(value, unique=True, trim="-")` of the stored numpy scalar: the
   shortest decimal that round-trips float32 (pressure, temperature, salinity and their errors)
   or float64 (latitude, longitude). `Decimal(text)` feeds `scientific_number`, `-0` becomes `0`,
   and the `rounded` flag is expected on most float32 measurements (shown on 3,000 random
   float32 values). The declared `_FillValue` (99999.0) becomes the token `99999` and `argo_fill`;
   stored NaN and Inf become the quoted nonfinite tokens of §5.1.
5. Remaining gdac-core-v1 rules. The canonical document has exactly the `argovis-core-v1` profile
   and level keys. Trailing levels where all six core arrays are fill are dropped; a profile with
   no non-fill level is excluded with a count (Argovis would quarantine a zero-level profile).
   The profile `DATA_MODE` (R, A, D) is the mode of all three variables: R maps the original
   columns, A and D the adjusted columns, with `*_ADJUSTED_ERROR` to `*_error` (non-null for A and
   D, a divergence from Argovis, which carries no errors); a blank or unknown mode with the
   variable present is `unknown_data_mode`. Source unit spellings map through the same table as
   Argovis. A blank QC becomes `""`. Time is `JULD` days since 1950-01-01 UTC rounded to
   microseconds. Identity is `gdac:<platform>_<cycle><direction>`. Revision is
   `Revision("gdac-date-update-v1", (("file", DATE_UPDATE),))`. Profiles with fill position or
   time are excluded and counted. Ownership uses `Tile.owns` and `Interval.contains` on the exact
   text, with no epsilon polygon, so GDAC chunks produce no `overlap_duplicate`. Every index row
   of the Indian Ocean owned by the tile and interval must exist among the chunk's profiles
   (`incomplete_inventory` otherwise); profiles absent from the index are tolerated.
   `profile_count_limit` and `decompressed_size_limit` split chunks as for Argovis.
6. Migration 0014 relaxes the `source` CHECKs (`argo_float`, `argo_profile`, `ingestion_scope`),
   makes the `(source, mapping_version)` pair `(argovis, argovis-core-v1)` or
   `(gdac, gdac-core-v1)`, lets `raw_manifest.object_key` end in `.json` or `.nc`, adds attempt
   origin `gdac` while keeping `cache` (ADR-0049) and input kind `gdac`, lets
   `app.reserve_recorded_attempt` accept `gdac`, and adds `app.gdac_owner_slot`.
7. Fixtures and attribution (§11). `tests/fixtures/gdac/` (10,590,378 bytes, under the 12 MB
   limit): `20250115_prof.nc` (5,632,396 bytes), `20250214_prof.nc` (4,402,816 bytes), an index
   excerpt `ar_index_indian_2025q1.txt` (555,166 bytes, 5,970 lines: 8 comment lines, the header
   and 5,961 rows of lat -60..30, lon 20..120, 2025-01-01..2025-03-31) and `manifest.json` with
   URL, SHA-256, size and retrieval time, created once by `scripts/gdac_fixtures.py`.
   2025-02-14 replaces the planned 2025-02-15, which is 8.0 MB and would have exceeded the budget.
   Re-running the script fetches the then-current upstream files, so the committed bytes are the
   baseline. Attribution: "Argo (2000). Argo float data and metadata from Global Data Assembly
   Centre (Argo GDAC). SEANOE. https://doi.org/10.17882/42182".

Rejected: reusing the Argovis mapper on GDAC data (the wire schemas differ; `map_profile` reads
revisions as `argovis-source-vector-v1` and requires `basin` and `date_updated_argovis`); the
per-profile index `date_update` as revision (the brief asked for the file stamp; not used);
using GDAC as a landing accelerator for the Argovis mapping (review §4.9 option b, not possible).

Unchanged: the Argovis source, `argovis-core-v1`, the canonical encoder and hash, the geometry
and ownership rules, the pinned Argovis host and its credential rules.

Not wired end to end (a grep of `processor.py`, `source.py` and `workers/` finds no GDAC
reference at this commit): `Processor.map` still calls the Argovis `map_profile`; routing for
`gdac` inputs to `gdac_map_profile`, the `ingest --source gdac` command and admission with
`prepare_cache`, the admission functions of migrations 0005 and 0010 (they hard-code the Argovis
scope row), and the publication SQL (it looks up `source = 'argovis'`, checks
`mapping_version = 'argovis-core-v1'` and calls the Argovis `app.owner_slot`) all still need
changes, as do the Python key builders in `objects`, `catalogue`, `coverage` and `reporting`,
which were not checked. The classification of GDAC rejection categories (for example
`gdac_index_changed`, `invalid_netcdf`) between failed and quarantined is undecided. Migration
0014 and the GDAC source have not run against PostgreSQL or a live host. Known risks: `DATE_UPDATE`
is a file-level stamp, so an upstream regeneration advances the revision of every profile in the
file; `DATA_MODE` is per profile, so a profile with mixed per-parameter modes would be
mis-selected (the merged files carry no `PARAMETER_DATA_MODE`); several profiles of one cycle in
one file would quarantine the chunk as `duplicate_inventory_id` (not seen in the two fixture
days); one `fetch_file` can block up to 3,600 s without a heartbeat (the source heartbeats per
file and in retry waits, so prefetch with `prepare_cache` before admitting a run); each acquire
thread may hold about three times 128 MiB of wire pieces; netCDF4/HDF5 parses downloaded files in
process, so a malformed file could crash it.

## ADR-0053 - Fast decode, encode and mapper; byte identity proven by tests/stage1/test_byte_identity.py

Decision under ADR-0039 per the owner decisions of 2026-10-08 recorded in
`docs/stage1-v4-execution-design.md`; contract version stage1-v4. Summarizes
`docs/v4-packages/A.md` (exact decode, sanitization, encoder) and `docs/v4-packages/B.md`
(mapper, `level_table`). Amends the S1-RESOURCE-2 implementation note in contract §7 and the §9
numeric/canonical output row (how the preflight is computed). Supersedes the "conservative
output preflight" and "allocates no unbounded encoded profile" wording of ADR-0037 for the
encoder. No scientific rule, limit or rejection category changes.

Measured inputs:

- `reports/stage1-v4-bench-A.json` (30 x 699 = 20,970 levels, 126,000 number tokens, interleaved
  best of 15, output identical to the vendored pre-v4 code asserted): `CanonicalBudget.encode`
  0.797 s to 0.251 s (3.17x); `exact_number` 0.267 to 0.053 (5.03x); `decimal_text` 0.139 to
  0.019 (7.21x); structural scan 0.066 to 0.004 (17x); `decode_json` of one document 0.011 to
  0.002 (5.29x); `documents()` 0.392 to 0.070 (5.64x); `sanitize_raw` 0.659 to 0.175 (3.77x).
- `reports/stage1-v4-bench-B.json`: the `map_profile` plus `budget.encode` stage, 87 x 699, went
  from 8.25 s (baseline given) or 8.661 s (measured at the start) to 5.368 s with the old
  encoder, 1.54x and 1.61x. Mapper-only figures of 4-5x on the tiled clone and 2.9x on data with
  every value distinct come from package B's scratch harness, not a report. Real profiles repeat
  fewer values than the clone (a recorded profile has 238 distinct of 501 salinity values and 472
  of 501 temperatures), so the memo helps less on real data.
- Whole chunk (`reports/stage1-v3-bench-chunk-baseline.json` to
  `reports/stage1-v4-bench-chunk.json`, 87 x 699, synthetic): `sanitize_raw` 2.329 s to 0.418 s;
  `validate_raw` 2.05 s to 0.215 s; one `documents()` decode 2.301 s to 0.507 s; map plus encode
  9.963 s to 4.617 s.

Decisions:

1. Rule. The execution model may change; the scientific rules may not. `scientific-json-v2`
   canonical bytes and hashes, `argovis-core-v1` semantics, `raw-sanitization-v1` output, the
   exact-decimal rules (§5, §5.1, §6) and every rejection category and its precedence are
   unchanged. The proof is `tests/stage1/test_byte_identity.py` against
   `tests/fixtures/golden/stage1_v3_goldens.json`, generated at `90e1e67` by
   `scripts/stage1_goldens.py` and never regenerated for these changes. It runs six tests: four
   recorded Argovis bundles (5 profiles, 30 labelled mutations) compare the input and sanitized
   SHA-256, canonical SHA-256 and length, content hash, level hash, identity, revision, owner
   slot and rejection category; two synthetic 3 x 699 clones (core6 and bgc24) additionally
   compare the Parquet snapshot's `membership_sha256`, `schema_sha256`, rows and profiles. It
   must pass after every package. Golden regeneration needs an ADR that changes a scientific
   rule.
2. Beyond the goldens, each rewrite is proven by a differential test against a verbatim copy of
   the pre-v4 code kept in the test file: package A for `exact_number` (6,000 tokens),
   `decimal_text` (20,000 random decimals), `decode_json` (8,000 generated and damaged documents,
   60,000 structural fuzz cases), the document splitter, `sanitize_raw` (every recorded fixture
   with and without a credential, 3,000 generated documents) and the encoder (every limit from 1
   to total plus 2, three scopes, seven contents); package B for `map_profile` against a verbatim
   stage1-v3 copy (42 tests, 1,500 seeded documents under both Argovis contracts).
3. Numeric preflight (§5.1: preflight length before expansion). A token without an exponent skips
   the normalized-length check because its normalized text cannot exceed the token (at most 128
   bytes), so the 512-byte check cannot fail. A token with an exponent has the normalized length
   computed arithmetically from `Decimal.as_tuple()`, without building the text. Grammar, bounds,
   precedence and the `canonical_output_limit` evidence are unchanged.
4. Structural prepass. A C-speed filter clears an input only when it proves the old byte loop
   would not raise; anything else goes to the old loop verbatim, which raises the old category in
   the old order. Three implementation thresholds choose the path and never an outcome: 262,144
   quotes and brackets, 8 MiB, and a peeling budget of four scans. `decode_json` and `documents`
   now require `bytes` (a `str` raises `TypeError`; the old loop silently did nothing).
5. Encoder. Each level is C-encoded in full and yielded if its length fits the remaining
   allowance; otherwise the level is streamed with `iterencode` so the first exceeding piece
   raises with the old scope, `used_bytes` and `requested_bytes`. `TypeError`, `ValueError` and
   `RecursionError` from the C call fall back to the stream. Charged bytes and precedence are
   identical at every boundary. This replaces ADR-0037's preflight before encoding: one level's
   C-encoded text (at most about six times its in-memory size) is now allocated even when it is
   then rejected, bounded by the object the caller already built; no further guard was added.
   `_small_json_bound` and the test that forbade C encoding before the limit are deleted.
6. Sanitization. Numbers are captured as `RawNumber` tokens, a `str` subclass; the sanitizer's
   decoder is `raw.raw_number`, and a numeric credential cannot match number digits because
   `clean` and `encode` test the type before `str`. Output bytes, the 128 MiB cap and
   `credential_in_source_content` precedence are unchanged.
7. Mapper. Per profile the mapper builds, once, the first level-independent rejection (in the
   original order), the columns and a level template that already has the final key order. Per
   profile memos for `scientific_number` and `qc` are keyed so the result is fully determined
   (QC by exact token text, because `qc(Decimal("1.5"))` and `qc(Decimal("1.50"))` differ);
   `True`, `1`, floats, `Decimal` subclasses and signaling NaN bypass the memo; rejections are
   never memoized; checks run in the original order. Canonical number dictionaries are shared
   between levels and only the encoder reads them. `budget.encode` still runs before
   `source_revision`, so `canonical_output_limit` keeps precedence. The mapper's garbage-collector
   pause was removed at integration: collector policy belongs to the worker process.
8. `argovis.level_table(profile)` returns the Parquet level columns (38 columns, same Arrow types)
   with `canonical_level` cut from `profile.canonical_bytes` at checked level boundaries, with a
   `json.loads`/`json.dumps` fallback identical to `parquet.rows()`. `gdac-core-v1` is accepted
   as a source contract by the column helpers; its `policy_versions` entry carries no
   `specification_sha256` because no GDAC specification digest is pinned (ADR-0052).

Rejected: vectorized mapping with Polars or Arrow (review candidate 15; Polars is not in the lock
file and the exact-decimal path is per token); dropping the structural prepass or the numeric
preflight; weakening any limit to gain speed.

Unchanged: all numeric, string, depth, array, profile, chunk and run bounds of §9, canonical field
set and order, hash version, rejection categories.

Decode once: the integrator added `Processor.documents_of(role)` (commit 65eb3fc) so each landed
payload is decoded once per role and reused by inventory accounting, the inventory triple,
metadata resolution and mapping; payloads above 8 MiB stream as before (the census maximum
chunk was 2.66 MB; decoded exact-decimal objects are several times the raw size and share the
process with the candidate set), and the cache is cleared when `process()` returns. The chunk benchmark
(`reports/stage1-v4-bench-chunk.json`) records 4.75 s single-counted for 87x699 against 58.2 s
for stage1-v3 (`reports/stage1-v3-bench-chunk-baseline.json`), and the run model
(`reports/stage1-v4-run-model.json`) projects 126.2 µs per level of worker CPU against 1,425.4,
worker CPU 0.10 h and captured replay 0.19 h for Jan-Mar 2025; the review's 650 µs target was a
no-ADR estimate, not a measurement. Package A reported that `test_canonical_encoding_certificate.py` needed an edit for
the new encoder; the tree no longer contains `_small_json_bound` or the test it named.

## ADR-0054 - stage1-v4 live-only defects found by the first live sessions

Status: accepted (owner authority, ADR-0039); 2026-10-09.

The first three live Jan-Mar 2025 sessions on the merged stage1-v4 code (`6c88a0a`) each exposed
one defect that the offline fakes could not show. Each session was stopped through the wrapper's
interrupt path, with science, objects and the database preserved and persisted budgets unchanged.

1. `689a21527ccf01de` (run `402c6eda`): every attempt ended as `upstream_transport_failure`.
   Argovis answers `Connection: close`, so `http.client` closes the socket once the body is read;
   the per-read idle-timeout refresh then called `settimeout` on the closed socket (EBADF).
   Fixed in `222f437`: the refresh skips a closed socket; the attempt bound is still checked.
   The fake wire now sends `Connection: close`.
2. `610e1592a7c98390`: every landed chunk failed as `live_ingestion_disabled` in the process pool.
   `RequestOwner.obtain` checked the live flag before the persisted-landing lookup, and the
   process pool runs with live ingestion disabled (ADR-0047). Fixed in `7bec2c0`: an owner built
   with `require_existing`, which cannot reach upstream, does not need the flag; an acquiring
   owner still stops when it is disabled.
3. `716d72e226e49f75`: 58 leaves (1,144 profiles, 884,135 levels) published in about 9 minutes
   with no quarantine, then three acquire chunks failed as `database_failure`.
   `commit_publication` holds the `ingestion_run` row from its first `assert_authority` to
   COMMIT; one 40-profile commit held it for at least 10 s while acquire threads waited on the
   same row for per-read byte accounting, past the fixed 5 s `lock_timeout`. Fixed in
   `d0e6565`: `lock_timeout` equals the transaction's existing statement and transaction bound
   (at most 60 s). PostgreSQL deadlock detection is independent of it. The restricted repository
   probe now waits behind a 7 s lock.

4. `a34ff8267e859b85`: 268 of 270 leaves complete in about 54 minutes (10:11 to 11:05 UTC),
   5,788 profiles and 4,124,043 levels committed, 27 source exclusions, 64 empty-delivery
   receipts per role, no quarantine; 1,529 verified HTTP payloads plus 1,464 metadata cache hits
   (stage1-v3 run `7153be63`: 3,009 HTTP attempts in 3.79 h). Two acquire chunks in
   transport-retry back-off failed together as `worker_execution_failed` at 10:53:12 UTC, the
   moment a publication commit released the run row: `RequestOwner.wait` heartbeated past the
   end of the retry delay and passed a negative interval to `time.sleep` (ValueError). Fixed in
   `b426f62`: the remaining sleep is clamped at zero. The run's 26 transport failures were
   spread through the run (connect-phase `io_deadline` at 10 s and idle reads near 116 s with no
   bytes received), all retried; these upstream slow episodes under four concurrent requests are
   not 429s, so the governor (ADR-0048) does not react to them.
5. The same session left no ADR-0042 memory evidence: both cgroup samplers exited at 10:23 UTC
   when one `docker ps` exceeded its 20 s timeout under load. Fixed in `499b821`: a failed listing
   keeps sampling the known containers and is counted as `missed_container_listings`.

Not changed: `assert_authority` locking, the per-read accounting cadence and the position of the
run-row update in `commit_publication`. Shortening the run-row hold is a follow-up if acquire
attempts start to reach `io_deadline` while waiting.

## ADR-0055 - Review of ADR-0047 through ADR-0053, deferred items and the contract label

Status: accepted (owner authority, ADR-0039; advisor review recorded 2026-10-09).

The advisor reviewed ADR-0047 through ADR-0053 against the live sessions of 2026-10-09 and agreed
to each, with the dispositions below. Evidence is session `302412131a7c99fb` (live run
`edebccd8`, replay run `8562e75d`) on `499b821`, see `docs/stage1-gate.md`.

1. ADR-0047: verified under Docker by sessions `716d72e2`, `a34ff826` and `30241213`. Open: no
   watchdog observes the process container during `execute`, so a dead pool parent stalls chunks
   until the run deadline.
2. ADR-0048: the first live measurement of four requests in flight. Runs `a34ff826` and
   `30241213` saw no HTTP 429; upstream slow episodes appeared as connect-phase `io_deadline`
   and idle reads near 116 s, which the governor does not react to, and all were retried.
3. ADR-0049: the live run of `30241213` resolved 2,194 metadata requests, 1,470 (67 %) from the
   cache and 724 over HTTP. Open: a cache hit manifest carries a synthesized `sanitization`, not
   a copy of the original evidence.
4. ADR-0050 and ADR-0051, audit: deferred. No cadence is wired. The property the audit guards
   (each stored float equals its canonical text) holds for this code because the float columns
   and canonical text are two outputs of one `map_profile`/`level_table` call, proven by byte
   identity (ADR-0053) and Arrow-equality verification (ADR-0050 decision 2); the audit guards
   future mapper changes. It was executed once on the acceptance population: `app.audit_levels`
   over all 206 committed chunks of `30241213` checked 5,814 profiles and 4,144,346 levels with
   no mismatch, at about 0.6 ms per level, too slow to run on every commit as written.
5. ADR-0048, governor counters: deferred; with no 429 observed there was nothing to count.
6. ADR-0051, memory at the chunk cap: deferred and recorded as a known limit. The largest
   Jan-Mar chunk held 87 profiles and 52,238 levels against the 2,000,000-level cap; the
   process container peaked at 673 MiB anonymous for two workers (limit 2 GiB). At the cap a
   chunk would exceed the 1 GiB worker bound. Decision 9 of ADR-0051 (new SQL categories
   quarantine rather than fail) stays open.
7. ADR-0052: the GDAC source is a capability outside this acceptance and stays uncertified; the
   source-aware SQL of migrations 0014 and 0015 (`admit_run`, `ensure_slot`,
   `commit_publication`) is verified by the Argovis acceptance run. ADR-0052's "Not wired end to
   end" paragraph predates package G2.
8. ADR-0053: shown on live data. All 5,792 profiles of the stage1-v3 live run `7153be63` have
   identical content hashes in `30241213`; the 22 further profiles are the leaf that `7153be63`
   quarantined for `missing_basin` (ADR-0046).
9. Contract label. Reports, `planning.RUN_POLICY` and the acceptance validator keep
   `contract = "stage1-v3"`: the scientific contract is unchanged and the canonical bytes are
   identical. `stage1-v4` names the execution amendment in `docs/stage1-contract.md` §1.

## ADR-0056 - Stage 2 scope: branch base, one environment and population, reference-time router

Status: accepted (owner authority, ADR-0039; Stage 2 plan review 2026-10-09).

Decision:

1. `codex/stage-2` branches from `main` at `91f7dd5`, the squash merge of PR #5 whose tree equals the
   Stage 1 head `a4d6a01`; the Stage 2 pull request targets `main`. Branching from `a4d6a01` would
   put every Stage 1 commit into the Stage 2 diff.
2. The query service serves the one `app.ingestion_environment` row of its database and only the
   `argovis` population (`source = 'argovis'`, mapping `argovis-core-v1`); every compiled statement
   binds that source. GDAC rows (ADR-0052, uncertified) are not visible through the API until a
   cross-source identity rule exists (`docs/ingestion-performance-review.md` §4.9).
3. The coverage router takes its reference time from the environment: the `run_reference_time_utc`
   of the latest completed run (acceptance data: 2025-04-01T00:00:00Z). Hot (3 months) and window
   (12 months) are labels computed from it and reported in coverage and provenance; routing uses
   committed coverage and cost, because Stage 1 retains all accepted science in PostgreSQL and in
   the catalogue with no destructive retention.
4. Partial coverage is labelled with the missing slots; Stage 2 creates no missing-data chunk, job
   or upstream request (PRD §8.3 step 6 and §8.4 belong to Stage 5).

Alternatives: branch from the local Stage 1 head (rejected, diff noise); union both populations
(rejected, different hashes and identities by design); wall-clock windows (rejected, they would
classify the only accepted data as outside every tier); creating jobs for gaps now (rejected, no
job schema or worker in Stage 2).

## ADR-0057 - qc-policy-v1 for query value selection and aggregation unit

Status: accepted under the owner's authority (ADR-0039); **owner to confirm**.

Contract §6 fixes two facts: Argovis delivers one variant per variable and data mode (R to the
original columns, A and D to the adjusted columns; the other variant is absent) and the ingestion QC
policy `core-good-v1` accepts QC 1 or 2 per value and never substitutes adjusted QC for original QC.
`qc-policy-v1` builds on them, per variable and per level:

- `science_ready` (default): take the variant the data mode delivered (`R` original, `A`/`D`
  adjusted); keep the value only if that variant's QC is `1` or `2`; otherwise null. The depth
  predicate uses pressure under the same rule; a level with a null policy pressure is excluded from
  depth-filtered operations. QC and mode are returned beside the value.
- `mode_selected`: the delivered variant with any QC; QC returned for the caller to judge.
- `raw`: no selection; all stored columns (original, adjusted, QC, errors, units, modes); only for
  profile reads.

Aggregation unit: `profile` (metrics per profile within the depth band, then across profiles; the
PRD §12.1 "profile-balanced" rule; `count` counts profiles) or `measurement` (metrics over levels).
The policy name and version are part of every provenance object; a changed rule is a new version.

Alternatives: prefer adjusted when both variants exist (no-op for this source); QC 1 only
(stricter, can be a later version); averaging all levels by default (rejected, dense profiles would
dominate monthly means).

## ADR-0058 - Read-only query access: floatchat_query role, query views, DuckDB over a verified local part cache

Status: accepted (owner authority, ADR-0039).

Decision:

1. A dedicated login `floatchat_query` (created by `scripts/bootstrap_db.py` with
   `DB_QUERY_PASSWORD`, `NOLOGIN` placeholder created by the migration when absent) with role-level
   `default_transaction_read_only`, `statement_timeout`, `idle_in_transaction_session_timeout`,
   `lock_timeout` and `search_path`. It holds `SELECT` on the `app.query_*` views and on
   `app.named_region` only; views are owned by `floatchat_admin`, so the role needs no privilege on
   base tables and cannot read ingestion control, raw manifests, staging or evidence tables.
   `floatchat_app` keeps its Stage 0 privileges and gets nothing on Stage 2 objects: `named_region`
   joins the bootstrap's withheld set (`REVOKE ALL`), and the bootstrap's grant loop never touches
   views (relkinds `r`, `p`, `S` only), so the migration's view grants survive it.
2. PostgreSQL compilation is SQLAlchemy Core over `Table` objects bound to the views, with allow-listed
   identifiers and functions and every value bound; `text()` and formatted SQL are forbidden in the
   query package by a test.
3. The DuckDB route runs in the API process, bounded (memory limit, two threads, per-query
   interrupt, byte budget, and a separate time budget with parallel downloads for the object
   fill, so a cold cache does not consume the execution deadline). Parts are fetched through
   boto3 into a content-addressed cache
   (`<sha256>.parquet`), verified by length and SHA-256 against `app.dataset_partition` before an
   atomic rename, and read by `pyarrow.dataset` registered into a DuckDB connection configured with
   `enable_external_access = false`, no extension autoload or autoinstall, and a locked
   configuration. DuckDB never opens a path or a network endpoint. Rows are filtered by a semi-join
   on `(profile_id, profile_hash)` against the slot membership manifests (contract §7.2, ADR-0051).
   This deviates from PRD §4.1, which places DuckDB scans in workers, for bounded hot-tier
   aggregates only; large scans stay with Stage 5 jobs.

Amendment (2026-10-09, Stage 2 fixes after the gate): the API warms the part cache in a
background thread at start-up (every active part of the environment, newest months first, bounded
by `object_cache_bytes` and `warm_cache_seconds`; readiness never waits on it), and a DuckDB
execution that exceeds its deadline immediately after a cold fill is retried once over the warm
files. Reason: run 1 of the latency matrix saw one cache-cold whole-quarter call exceed the 10 s
deadline on the 3.7 GB host, and every dashboard start would otherwise begin cold.
`scripts/stage2_route_check.py` makes the cross-route agreement on the dev dataset a committed,
reproducible check instead of a hand observation. Known and accepted: a request that arrives
while the warm-up is still filling may download a part the warm-up is also downloading; both
writes are verified and identical, so only bandwidth is spent twice.

Alternatives: reuse `floatchat_app` with per-connection options (rejected, privileges are the only
real read-only guarantee and the API will need a writable role later); DuckDB `httpfs` to MinIO
(rejected, extension download at runtime, offline CI, credentials inside DuckDB); DuckDB reading
local paths with `allowed_directories` (rejected, path allow-listing in DuckDB is a newer and less
tested boundary than giving it no file access at all); loading parts into Arrow tables in memory
(rejected, `profile_content` repeats per level and would multiply memory).

## ADR-0059 - Stage 2 development dataset copied from the preserved acceptance session

Status: accepted under the owner's authority (ADR-0039); **owner to confirm**.

The dev stack holds no science and the only copy of the accepted Jan-Mar 2025 data is session
`302412131a7c99fb` (live run `edebccd8`, 5,814 profiles, 4,144,346 levels, 206 parts,
301,781,882 bytes), preserved in its stopped `db-1` and `minio-1` containers without host ports.
`scripts/stage2_dataset.py import --session 302412131a7c99fb` starts only those two containers,
copies the science and catalogue tables with a data-only `pg_dump` over `docker exec` and the
committed active objects through a one-off container on the session network, verifies every
object's length and SHA-256 against the catalogue before and after the copy, restores into the
dev project as `floatchat_admin`, stops the session containers and writes
`reports/stage2-dataset-302412131a7c99fb.json` with the source identifiers, counts and digests.
The copy is derived evidence for development and the latency report; it is read-only for the query
roles, it is never pushed, and the preserved session is neither migrated nor attached to. The
`acquire`, `process` and `supervisor` containers are never started.

Alternatives: run the API against the session containers (rejected, migration 0016 would alter
preserved evidence and the session has no host ports); a fresh live acceptance run for Stage 2
(deferred, about 23 minutes on the Argovis key for byte-identical data; the fallback if the copy
fails); synthetic fixtures only (rejected, the latency report must use accepted data).

## ADR-0060 - Named regions from IHO Sea Areas v3 with recorded simplification; operational Indian Ocean definitions

Status: accepted under the owner's authority (ADR-0039); definitions **owner to confirm**.

Source: Flanders Marine Institute (2018), IHO Sea Areas, version 3, Marine Regions,
https://www.marineregions.org/, DOI 10.14284/323, CC-BY 4.0 (attribution in the API catalogue,
README and later the UI footer). Geometries are fetched once by `scripts/build_named_regions.py`
from the gazetteer geometry endpoint by MRGID, made valid, clipped to the `indian-ocean-v1`
envelope where they exceed it, simplified with `ST_SimplifyPreserveTopology` at a recorded
tolerance of 0.05 degree (about 5 km; 0.01 degree kept 72,000 vertices for the IHO Indian Ocean
and a 2.6 MB fixture), with parts and holes under 50 km² removed (islands and lagoons cannot
hold an ocean profile), dissolved into one valid multipolygon and committed as WKT with SHA-256 in
`named_regions.json` (337 KB); migration 0016 loads them into `app.named_region` and a test
verifies the digests in the database. Tests never fetch.

Regions and versions (`iho-v3-simplified-0.05-min50km2-v1` unless stated):

| Name | Kind | Source id | Note |
|---|---|---|---|
| Arabian Sea | IHO Sea Area | MRGID 4268 | inside the envelope |
| Bay of Bengal | IHO Sea Area | MRGID 4273 | inside the envelope |
| Laccadive Sea | IHO Sea Area | MRGID 4269 | inside the envelope |
| Andaman Sea | IHO Sea Area ("Andaman or Burma Sea") | MRGID 4274 | inside the envelope |
| Indian Ocean (IHO) | IHO Sea Area | MRGID 1904 | clipped to the envelope (IHO extent 20-146.9E, 60S-31.2N); excludes the marginal seas above by IHO definition |
| Indian Ocean | operational | `indian-ocean-v1` | the Stage 1 ingestion envelope `POLYGON((20 -60,120 -60,120 30,20 30,20 -60))`, same WKT and SHA-256 as the catalogue geometry; the only region whose coverage is exactly the ingested domain |
| Southern Indian Ocean | operational | `southern-indian-ocean-floatchat-v1` | the envelope south of 30S: `POLYGON((20 -60,120 -60,120 -30,20 -30,20 -60))`; a FloatChat definition, not an IHO area |

Membership is planar `ST_Covers` on geometry, the Stage 1 rule (contract §3.1). A simplified
polygon differs from the gazetteer polygon within the tolerance at the edges; the response reports
the region version so a result can be reproduced.

Alternatives: the full IHO polygons (rejected, tens of thousands of vertices per region in the
fixture and in every query); hand-drawn boxes (rejected, no citation); treating the IHO Indian
Ocean as "Indian Ocean" (rejected, users expect the marginal seas included, and most of the IHO
polygon lies outside the ingested envelope).

## ADR-0061 - Stage 3 scope: branch base, routes, library pins

Status: accepted under the owner's authority (ADR-0039; owner instruction 2026-10-09: build
Stage 3 on the accepted Stage 2 and Stage 2 fixes, deciding open questions without further
approval).

Decision:

1. `codex/stage-3` branches from `codex/stage-2-fixes` at `5cf262e` (PR #7), because the dashboard
   runs against the start-up warm-up and the cold-fill retry that branch adds. The pull request
   targets `main`; once PR #7 is squash-merged the branch is rebased onto `main` so the Stage 2 fix
   commits leave the diff (the ADR-0056 reasoning). The branch keeps the `codex/stage-N` name.
2. Scope is the build prompt "Stage 3" (PRD §2.1, §14): routes `/dashboard`, `/explore/map`,
   `/explore/profiles`; the other PRD §14.1 routes are stubs naming the stage that delivers
   them; `/` redirects to `/dashboard`. The map, the profile and T-S charts, the time series, the
   distribution view, the coverage panel and the provenance panel work against the local Stage 1
   data. No authentication, chat, jobs, exports, forecasts or cloud resource.
3. Pins (PRD §5.1 and §5.10 choices; no new framework): `react-router` 7.18.4 (React Router 8
   requires React 19.2.7 and the repository pins 19.2.0; the declarative API used is identical),
   `@tanstack/react-query` 5.104.1, `maplibre-gl` 6.13.0 (ESM-only, WebGL2-only; headless
   Chromium provides WebGL2 through SwiftShader on this host, probed 2026-10-09; the GitHub
   runner result is observed when CI runs), `plotly.js-cartesian-dist-min` 4.1.2 with `@types/plotly.js` 3.0.15 (the cartesian
   bundle covers `scatter` and `histogram`, every chart kind the contract emits except
   `scattergeo`, which the dashboard renders with MapLibre; Plotly 4 removed the Mapbox traces and
   tightened colour parsing, so colours are hex), `@types/geojson` 7946.0.16. No `react-plotly.js`
   (a 30-line `useEffect` wrapper replaces it) and no `supercluster` (MapLibre clusters GeoJSON
   sources itself).
4. The Vite dev server proxies `/v1` to the API as in Stage 0 (`API_PROXY_TARGET`); the
   production build is static and expects the same origin to serve `/v1` (Stage 8 decides the
   reverse proxy). The Compose service set is unchanged (`tests/test_compose.py`).

Alternatives: branch from `main` and cherry-pick the fixes (rejected, the fixes are under review
as one unit); React Router 8 with a React bump (rejected, unrelated churn in a dashboard stage);
the full Plotly bundle (rejected, 3.5 MB more for `scattergeo` the map already covers); Mapbox GL
or Cesium (rejected by the PRD).

## ADR-0062 - Offline basemap, clustering, bounded map payload

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. The basemap is a Natural Earth 1:50m land layer (public domain; Natural Earth,
   https://www.naturalearthdata.com/) clipped to 10-130E, 65S-35N by `scripts/build_basemap.py`
   from a downloaded copy whose source URL and SHA-256 are recorded in the committed JSON. The
   style has a sea background, land fill and outline, and a 10-degree graticule; it needs no
   tile server, glyph server or sprite, so the map renders in CI, offline and in the demonstration
   without any external request (working rule 7: tests never call upstream services).
2. Profile locations are a MapLibre GeoJSON source with `cluster: true`; clusters show counts;
   unclustered points carry the profile id, float, cycle and time. The selected float's
   trajectory is a line through its profiles in time order.
3. MapLibre renders text (`symbol` layers) only from a glyph server, which the offline style has
   none of. Cluster counts, coordinate labels and the selected profile's label are therefore DOM
   overlays (MapLibre `Marker` and `Popup` elements, HTML positioned by the map), cluster circles
   are sized by count, and the graticule is line layers only; no `symbol` layer exists in the
   style.
4. The map follows `/v1/profiles` pages up to 5,000 points (five pages of the 1,000 page bound)
   for the filters and labels "showing N of more" when truncated (PRD §14.4: bounded features,
   no million-row payloads). Finer selections come from the filters, not from a larger payload.
5. A list of the plotted profiles sits beside the map with keyboard-reachable buttons that select
   the same profile; the canvas is never the only way to reach a result (PRD §14.5), and the
   end-to-end test selects through the list. The dashboard never asks the API for the `map`
   chart kind; `/v1/profiles` is the map's source.

Alternatives: OpenStreetMap or MapTiler tiles (rejected, network dependency, terms and a key);
Natural Earth 1:110m (rejected, too coarse at Arabian Sea zooms); the unclipped 1:50m file
(rejected, 1.6 MB for coastlines outside the ingested envelope); server-side clustering
(deferred, PRD §14.4 allows it when payloads outgrow the cap).

## ADR-0063 - Dashboard test data: shared seed, seeded integration project, local acceptance

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. The Stage 2 seed (environment, completed run, chunk, attempt, raw manifest, floats, profiles,
   levels, slots, parts, receipts; `tests/stage2/conftest.py`) moves to `scripts/science_seed.py`,
   which the API image ships. The Stage 2 conftest imports the Stage 2 profile list unchanged, so
   the Stage 2 integration suite keeps its expectations.
2. `scripts/integration.py` seeds the disposable project after the Stage 2 empty-database checks
   (which keep running first): the database rows through the `db-init` service (admin URL) and the
   Parquet parts through the `api` service (storage credentials), with no credential in any
   argument. The seed refuses a database that already holds an environment row.
3. The Docker project's seed adds `STAGE3_PROFILES`: two more January 2025 profiles of float
   `5900001` and one profile of a new float `5900004`, all inside the Arabian Sea polygon
   (checked by `ST_Covers` against `app.named_region`), with levels in 0-100 dbar, so the
   end-to-end scenario (Arabian Sea, January 2025, 0-100 dbar) shows several points, a
   trajectory and a profile chart. The rows are synthetic and labelled so in the seed; they are
   test data, not Stage 1 evidence.
4. Acceptance against the imported Stage 1 dataset (ADR-0059) is a separate local run,
   `scripts/stage3_acceptance.py`, which executes the same Playwright suite against the dev stack
   and writes a report and screenshots under `reports/`; the gate cites it.

Alternatives: mocking the API inside Playwright (rejected, it would not exercise the proxy, the
API or the data path CI is meant to prove); copying the 300 MB acceptance dataset into CI
(rejected, size and the preserved-evidence rule); exporting a real-profile fixture from the dev
dataset (deferred, the synthetic seed already exists and is proven by the Stage 2 suite).

## ADR-0064 - API additions for the dashboard: typed responses, provenance on reads, view timestamps

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. The Stage 2 response models declared every nested object as a free dictionary, so the
   generated TypeScript saw `unknown` everywhere the dashboard binds. Stage 3 declares Pydantic
   models for the stable shapes (environment, intervals, geography, QC policy, slot and coverage
   summaries, result columns, the chart contract with its Plotly block left loose, provenance)
   with `extra="allow"`, so the OpenAPI artefact and the generated client carry the fields the
   PRD §5.1 contract alignment is meant to give. Additive: no field is removed or renamed.
2. `GET /v1/floats`, `GET /v1/floats/{platform_number}`, `GET /v1/profiles` and
   `GET /v1/profiles/{profile_id}` gain a `provenance` object (PRD §17, build prompt: a provenance
   panel on every result) built by `provenance.build_read` without a coverage resolution:
   environment, source, versions, geography, execution (route, run ids, rows), `result_sha256`,
   application commit, transformation, attribution.
3. Migration `0017_query_env_times` replaces the `app.query_environment` view with
   the same columns plus `latest_run_id`, `ingested_at` (the latest completed run's
   `created_at_actual_utc`, the actual UTC when ingestion started) and `source_retrieved_from`
   and `source_retrieved_to` (earliest and latest `raw_manifest.retrieved_at` of that run);
   `EnvironmentInfo.describe()` reports them as `latest_run`, `ingested_at` and
   `source_retrieved`. Additive; downgrade refused, as for 0016.
4. `APPLICATION_COMMIT` reaches the `api` container from Compose (`${APPLICATION_COMMIT:-unknown}`),
   set by `scripts/dev.py` and `scripts/integration.py` from `git rev-parse HEAD` when Git is
   available, so provenance names the commit that produced a result.

Alternatives: hand-written TypeScript types with runtime guards (rejected, duplicates the
contract and drifts); a client-side provenance panel assembled from loose fields (rejected,
§17 wants one object per result); reading timestamps from the ingestion tables directly
(rejected, the query login sees views only).

## ADR-0065 - Chart rendering rules in the browser

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. One unit per panel: a chart spec whose series carry different units (the contract's
   `line_chart` mixes `degree_C`, practical salinity and counts) is rendered as one panel per
   unit group, never as a dual-axis chart. Every axis title carries the unit; practical salinity
   (unit `1`) is titled "Practical salinity (PSS-78, dimensionless)" from the catalogue
   description rather than "(1)".
2. Series colours come from the validated reference categorical palette in fixed slot order
   (slot by series identity, never by rank, so a filter that removes a series does not recolour
   the rest); scatter forms use at most three slots before folding. Month and QC state are never
   colour-alone (text or shape beside the colour).
3. Every chart has a table view (PRD §14.5) and shows the contract's aggregation text and the
   provenance panel; pressure axes point downwards (`autorange: reversed`).
4. The browser renders only the allow-listed trace keys of the contract through a pure
   translation module (`charts/spec.ts`); nothing from the server is executed (PRD §11.3).

Alternatives: dual-axis charts (rejected: units on every axis is unreadable with two scales);
colour cycling (rejected: identity must be stable); server-rendered images (rejected by PRD §5.10).

## ADR-0066 - DuckDB engine: native Parquet reads, shared locked database, concurrency bound (amends ADR-0058)

Status: accepted under the owner's authority (ADR-0039; owner instruction 2026-10-11 to make the
dashboard faster with concurrency and proper DuckDB use). Advisor reviewed the plan on 2026-10-11.

Context: measured on 2026-10-11, a whole-quarter monthly aggregate took 2.6-2.9 s in-process. DuckDB
read through a registered pyarrow dataset that rediscovered 206 files' metadata per request, at 2
threads, on a new connection per request; and `POST /v1/query` ran on FastAPI's event loop, so
every other request waited behind it.

Decision:

1. One `DuckEngine` per `QueryService`: a long-lived in-memory DuckDB database configured once:
   `SET allowed_directories = ['<part cache>/']`, `SET parquet_metadata_cache = true`,
   `SET enable_external_access = false`, `SET lock_configuration = true` (in that order:
   `allowed_directories` can only be set on a running database, before external access is
   switched off). Extension autoload and autoinstall stay off. Verified on duckdb 1.5.6: the cache
   is readable, any other path raises a permission error, and no setting can change afterwards.
2. The aggregate template reads `WITH parts AS (SELECT <columns> FROM read_parquet($parts_files))`;
   the file list is a bound parameter, and the engine passes only resolved paths directly inside
   the cache directory whose names are `<64 hex>.parquet` (the SHA-256-verified cache entries).
3. Each execution uses its own cursor, its own interrupt deadline and registers its own `members`
   table; a semaphore (`QUERY_DUCKDB_CONCURRENCY`, default 2) bounds concurrent executions under
   the shared `QUERY_DUCKDB_MEMORY_MIB`; waiting for a slot counts against the same deadline.
4. `QUERY_DUCKDB_THREADS` defaults to 0, meaning every CPU the process sees. Inside a container
   that is the host's CPU count, not a cgroup quota; set it explicitly where a quota applies.
5. `POST /v1/query` runs the query in Starlette's thread pool; the other endpoints were already
   synchronous handlers (thread pool) and the health checks are asynchronous.

Evidence: `reports/dashboard_latency_2026-10-11.md` (whole-quarter median 2.7 s before, 0.63-0.92 s
after; `/v1/health/live` during aggregates 1.27 s median before, about 10 ms after);
`reports/stage2-route-check_2026-10-11.md` (10 of 10 plans agree, maximum relative difference
5.9e-14). Tests: `tests/stage2/test_cache_duckdb.py` (cache-only reads, path checks, the lock,
reuse across threads, the concurrency bound), `tests/stage3/test_concurrency.py`.

Alternatives: keep pyarrow scanning with more threads (measured 0.64-0.99 s, slower than the
native reader's 0.39-0.43 s); a worker process (PRD §4.1, Stage 5 territory; the bounded in-process
engine of ADR-0058 stays the design); raising the memory limit instead of bounding concurrency
(rejected: the host has 3.7 GB).

## ADR-0067 - In-process result memo for queries and coverage

Status: accepted under the owner's authority (ADR-0039).

Decision: `QueryService` keeps a bounded least-recently-used memo of finished `POST /v1/query`
answers (`QUERY_RESULT_MEMO_ENTRIES`, default 256; `QUERY_RESULT_MEMO_BYTES`, default 64 MiB) and of
coverage resolutions (`QUERY_COVERAGE_MEMO_ENTRIES`, default 512). Keys carry the dataset version
`(environment id, latest completed run id, completed run count)` from migration 0017 plus the
plan's SHA-256 (or the interval and geography for coverage), so a newly completed ingestion run
makes older entries unreachable. A served answer keeps its original `execution` record and adds
`cached: true` and `served_ms`. Values are deep-copied in and out.

This is not PRD §8.4's persistent result cache (Stage 5): it lives in one API process, and it is
correct between ingestion runs. Publication that changes data without completing a run is Stage
5's concern and must invalidate it then.

Alternatives: Redis (rejected for now: one API process, and serialising answers costs more than
it saves at this size); no memo (rejected: the dashboard asks the same two plans on every load).

## ADR-0068 - Browser persistence of finished answers; Plotly and MapLibre loaded on demand

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. TanStack Query's cache persists to IndexedDB through `@tanstack/react-query-persist-client`
   and `@tanstack/query-async-storage-persister` 5.104.1 (the same release as
   `@tanstack/react-query`; a small hand-written IndexedDB store, no extra library). Only the
   parameter catalogue, coverage summaries and plan results persist, for at most 24 hours; the
   environment and the profile lists (about 1.3 MB) are always fetched. A buster string versions
   the stored shape, and `DatasetGuard` drops persisted answers when the server's dataset version
   differs from the one last seen (marker in localStorage). IndexedDB rather than localStorage or
   sessionStorage: asynchronous, larger, and it does not block the page.
2. Plotly loads with the first chart and MapLibre with the first map (`import()` and
   `React.lazy`); the manual chunks are removed because they pulled shared helpers into the
   library chunks and made the entry preload them. The entry is 139 kB gzipped.

Alternatives: sessionStorage (rejected: per tab, synchronous, about 5 MB); persisting everything
(rejected: profile lists are large and change with every filter).

## ADR-0069 - Stage 4 scope: branch, routes, provider default, model pins

Status: accepted under the owner's authority (ADR-0039; owner instruction 2026-10-12: `main`
holds the accepted Stage 3 and the dashboard-latency work; build Stage 4 on a new branch and
decide open questions without further approval). The advisor reviewed the approach on
2026-10-12 before the plan was written; its amendments are folded into
[docs/stage4-plan.md](docs/stage4-plan.md) section 0.

Decision:

1. `codex/stage-4` branches from `main` at `dff185a`; one pull request into `main`.
2. Scope is the build prompt "Stage 4" (PRD §9.2, §10, §30.1-§30.3): the `/chat` route over
   `POST /v1/chat/messages`, `GET /v1/chat/conversations` and `GET /v1/chat/conversations/{id}`;
   the semantic corpus and `app.semantic_document`; the provider adapter; the golden benchmark and
   `make eval-nl`. The LLM produces exactly one artefact, a `stage2-plan-v1` document (or a
   clarification or a refusal), and a bounded narrative over an executed result; it never sees a
   database, an object key, a credential or raw SQL.
3. No LLM key exists on this host (2026-10-12). `LLM_PROVIDER` defaults to `gemini`; a missing
   key makes the chat endpoints answer `llm_unavailable` (503) while every other route and
   readiness are unchanged (PRD §22). The `offline` provider (a rule-based planner and hashed
   embeddings) is opt-in by configuration, used by the tests, the integration stack and the
   harness, and named wherever it answered (interpretation panel, audit record, report). It is
   never a silent fallback for a failing or unconfigured model.
4. Pins (configuration with recorded defaults): chat model `gemini-3.8-flash` with
   `thinkingConfig.thinkingLevel = LOW` (the newest stable Flash model on 2026-10-12; `MINIMAL`
   is not offered for it), embedding model `gemini-embedding-001` at 768 dimensions with manual
   L2 normalisation (the stable embedding model; `gemini-embedding-2-preview` is preview), REST
   `v1beta`. The second model for the ablation is any OpenAI-compatible chat-completions endpoint
   (`OPENAI_BASE_URL`, `OPENAI_API_KEY`, `LLM_SECOND_MODEL`). Prompt versions `planner-v1` and
   `narrator-v1`.
5. `API_VERSION` 0.3.0; `openapi.json` and `schema.d.ts` regenerated; the `/chat` stub and its
   "Soon" badge go.

Alternatives: build on a feature branch of the latency work (rejected, it is merged); a vendor
SDK (rejected by PRD §5.11, the adapter is a thin REST client); defaulting to the offline
provider so chat "always works" (rejected: the owner's dev stack would believe a rule-based
planner is the model); `gemini-3.5-flash-lite` as the default (not rejected, it is one
configuration value away and cheaper; the ablation compares models when keys exist).

## ADR-0070 - LLM provider adapter, resilience, cost ledger and caps

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. `floatchat_core/llm/provider.py` defines the interface (PRD §5.11): `structured(request)`
   returns parsed JSON conforming to a supplied JSON Schema plus `Usage` (input, output and
   thinking tokens) and the model version; `embed(texts, task)` returns L2-normalised vectors;
   `stream_text(request)` yields text chunks. Three adapters implement it:
   - `gemini.py`: REST `v1beta` read from the reference on 2026-10-12. `generateContent` with
     `systemInstruction`, `contents`, `generationConfig.responseMimeType = application/json`,
     `generationConfig.responseJsonSchema`, `temperature`, `maxOutputTokens`, `seed`,
     `thinkingConfig.thinkingLevel`; `streamGenerateContent?alt=sse` for the narrative;
     `embedContent`/`batchEmbedContents` with `taskType` (`RETRIEVAL_DOCUMENT`,
     `RETRIEVAL_QUERY`) and `outputDimensionality = 768`; usage from
     `usageMetadata.promptTokenCount`, `candidatesTokenCount`, `thoughtsTokenCount`; the key in
     the `x-goog-api-key` header only.
   - `openai_compatible.py`: `POST {base}/chat/completions` with
     `response_format = {type: json_schema}` and `POST {base}/embeddings`; usage from `usage`.
   - `offline.py`: the deterministic planner (`offline-rules-v1`) over the same prompt context
     (question, reference time, retrieved documents) and `hash-embed-v1`; no network.
2. `policy.py` wraps any adapter: per-call timeout (`LLM_TIMEOUT_SECONDS`, default 20), at most
   `LLM_RETRIES` (default 2) retries with exponential backoff on 429, 5xx and timeouts only, a
   circuit breaker (`LLM_BREAKER_FAILURES` consecutive failures open it for
   `LLM_BREAKER_SECONDS`), and the daily caps: `LLM_DAILY_USD_CAP` (default 1.00) and
   `LLM_DAILY_TOKEN_CAP` (default 2,000,000) over the UTC day, summed from the durable
   `app.llm_call` ledger (so restarts do not reset them). A cap reached or an open breaker
   answers `llm_budget_exhausted` (429) or `llm_unavailable` (503); the chat never retries past
   the cap.
3. `pricing.py` is a table keyed by model with USD per million input and output tokens, a
   `pricing_version` (`gemini-pricing-2026-10-09`, the page's "last updated" date) and the source
   URL; an unknown model is priced at the table's `default` entry and flagged in the ledger.
   Tokens are measured; USD is an estimate the owner confirms against the invoice.
4. Every call writes one `app.llm_call` row (feature, provider, model, prompt version, tokens,
   estimated USD, pricing version, latency, status, error code, conversation, message,
   correlation id) and one structured log line; secrets never appear in either.

Alternatives: a vendor SDK (PRD §5.11 rejects it in the query engine; a 300-line REST client is
smaller than the SDK's dependency tree); in-process daily counters (rejected, a restart would
reset the cap); a token-only cap (rejected, the build prompt asks for a spend cap) or a USD-only
cap (rejected, prices are not verifiable here).

Amendment 2026-10-13 (first live runs with the owner's key): the embedding call and the
planning call worked as written, but `gemini-3.8-flash`, `3.6-flash` and `3.5-flash` answered
503 "high demand" for minutes while `gemini-3.7-flash` answered the planner prompt correctly in
14 s. The policy wrapper therefore takes a configured fallback model (`LLM_FALLBACK_MODEL`,
default `gemini-3.7-flash`) with its own circuit breaker: after the primary's retries fail, or
while the primary's breaker is open, the fallback answers and the ledger records the model that
did. The timeout is 30 s, one retry per route, and a whole-call budget of 45 s: an overloaded
provider answers within seconds, so the user hears "busy, try again" within the budget, never
after minutes (the first live message waited 85 s across two models before this amendment).
The user-visible text names the failure class (busy, too slow, declined) with fixed strings. Embeddings keep one model. The operator log carries the provider's HTTP status and the
route; user-visible errors are unchanged. `gemini-2.5-flash` is closed to new API users (404) and
is no longer a fallback candidate.

## ADR-0071 - Semantic corpus, `semantic_document`, embeddings and retrieval

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. Migration `0018_semantic_chat` creates `app.semantic_document` (PRD §6.8): document type,
   key, title, text, metadata, content hash, embedding model and version, dimensions, a
   `vector(768)` column, validity period and access scope; unique
   `(doc_type, key, embedding_model)`. `floatchat_query` may read it; `floatchat_app` writes it.
   An embedding is recomputed only when the content hash or the embedding model changes.
2. One dimension, 768, for every model: `gemini-embedding-001` with `outputDimensionality 768`
   and manual L2 normalisation, and `hash-embed-v1` (hashed word unigrams, bigrams and character
   trigrams into 768 buckets, signed hashing, L2-normalised). Retrieval filters on the active
   embedding model, so vectors from different models are never compared.
3. The corpus (`floatchat_core/rag/corpus.py`) is generated from the live catalogue code and
   committed data: parameter definitions, units, QC policies and meanings, aggregation units,
   operations, presentations and limits; region records with hand-written aliases
   (`regions/aliases.json`); help texts; and the curated natural-language-to-plan examples in
   `floatchat_core/rag/examples.json` (at least 30). Numeric observations are never embedded (PRD §5.6).
4. Two retrievers share one ranking (cosine similarity, exact scan, top-k per document type with
   a floor): `PgVectorRetriever` (the API, `<=>` on pgvector) and `MemoryRetriever` (the harness
   and the unit tests, no database). A test proves they order the same documents the same way.
5. The curated examples are disjoint from the held-out split; a test fails if a held-out
   question (normalised) appears in the corpus.

Alternatives: FAISS or a vector service (rejected by PRD §5.6 for this corpus size); an index
(`hnsw`/`ivfflat`) now (rejected, the corpus is a few hundred rows; exact scan is correct and
cheap); a lexical BM25 fallback (not needed: the offline embedding is itself lexical).

## ADR-0072 - Chat flow, conversation store and client ownership

Status: accepted under the owner's authority (ADR-0039).

Decision:

1. The flow is PRD §9.2: classify -> retrieve -> plan -> validate -> execute -> sanitise ->
   narrate. Greetings and help are matched by rules without a model call. Every other message
   goes to one structured planning call whose answer carries the intent: `plan` (a
   `stage2-plan-v1` document), `clarify` (the missing essential constraints and one question) or
   `unsupported` (a reason: BGC, exports, forecasts, spans beyond `time_span_days`, non-ocean
   topics). This merges PRD §10.2 steps 1 and 6 into one call to halve the model cost per
   message; the classification is still recorded.
2. The planner receives the reference time (the environment's reference time, the dataset
   window) as "today", so relative date phrases resolve deterministically and the benchmark has
   one gold answer. The validator (`validate_plan`, the region fixture, the limits) is the
   authority: a model plan that fails becomes a clarification naming the fields, never a plan
   the system corrected silently (PRD §10.4). Essential constraints are the time range and the
   geography; missing ones produce a clarification. Variables default to temperature and
   salinity for aggregates and profile reads when the question names none; the QC policy
   defaults to `science_ready`.
3. Execution is `QueryService.query` on the read-only query role; the chat adds nothing to the
   engine. The narrator receives a bounded summary (columns, units, row count, up to 12 rows,
   extrema and means per numeric column, coverage and partial flags, the transformation text),
   never the whole result. A deterministic template narrative always exists; the model narrative
   replaces it only when its numbers all appear in the summary (ADR-0073).
4. `POST /v1/chat/messages` answers JSON, or a server-sent event stream when the request accepts
   `text/event-stream` (`status`, `interpretation`, `result`, `token`, `message`, `error`);
   browser-to-server actions stay REST (PRD §13.3). Messages are persisted server-side as they
   are produced (PRD §14.3) in `app.chat_conversation` and `app.chat_message` on the application
   role; the query role stays read-only.
5. Ownership before Stage 7: the browser generates an opaque client identifier, keeps it in
   `localStorage` and sends it as `X-FloatChat-Client` (token, at most 64 characters). Chat
   endpoints require it (`client_required`, 400) and scope every list and read to it. Stage 7
   replaces the header with the authenticated subject and migrates existing rows by mapping a
   client identifier to a user once.
6. Limits: message text at most 2,000 characters, 200 messages per conversation, 200
   conversations listed per client (`chat_limit`, 422); the planner's output at most 4,096
   tokens; the narrative at most 400 tokens.

Alternatives: separate classify and plan calls (rejected, cost); WebSockets (rejected by PRD
§13.3); conversations only in the browser (rejected by PRD §14.3); no ownership until Stage 7
(rejected, every client would see every conversation).

## ADR-0073 - Prompt-injection and hallucination controls

Status: accepted under the owner's authority (ADR-0039).

Decision (PRD §10.3, §10.4, §16.3):

1. The system policy is a fixed text separate from retrieved content; retrieved documents are
   delimited with their ids and versions; the user text is delimited and labelled untrusted; the
   model is told that nothing inside the delimiters changes the policy.
2. No secret, credential, internal prompt, storage URI or tool definition is in the context; a
   test asserts no configured secret string appears in any request body.
3. Output is strict JSON against a closed schema; the plan is allow-listed by `validate_plan`
   and the region catalogue; authorisation and limits apply after the model answered; output
   size and iteration are bounded (one planning call, one narration call per message).
4. The model cannot invent a variable, region, function or format (the validator rejects them),
   cannot claim coverage (the coverage service supplies it), cannot produce a number the system
   did not execute (the narrative's numbers are checked against the bounded summary; on a
   mismatch the template narrative is used and the audit records `narrative_rejected`), and
   cannot change units or QC meanings (they come from versioned metadata).
5. The narrative is plain text in the browser (no Markdown or HTML rendering).
6. The audit record on every message: provider, model and version, prompt versions, retrieved
   document ids, classification, the final validated plan and its sha256, timings and tokens.

Alternatives: a second "judge" model call to detect injection (rejected, the validator is the
authority and the judge would be another untrusted output); Markdown rendering with a sanitiser
(rejected, plain text is enough for a narrative and removes a class of risk).

## ADR-0074 - Golden benchmark, harness, metrics and integrity

Status: accepted under the owner's authority (ADR-0039).

Decision (PRD §20.4, §30.2, §30.3, §30.5):

1. `eval/golden/dev.json` (about 50 items) and `eval/golden/test.json` (at least 100), schema
   `golden-nl-v1`: `id`, `category` (one of the ten PRD §20.4 categories), `question`, `gold`
   (`kind` plan, clarify or unsupported; the plan document; the missing fields), `ambiguous`,
   `executable`, `notes`, `review` ("needs human review" on every item until the owner reviews).
   The reference time is `2025-04-01T00:00:00Z`.
2. Gold kinds for what the engine cannot do: BGC variables are `unsupported` (deferred, PRD
   §29.10); spans beyond `time_span_days` are `unsupported` naming the Stage 5 jobs; dateline
   bounding boxes are plan-only (`executable: false`). Every gold plan passes `validate_plan`
   (a test enforces it).
3. Metrics: plan exact match on the canonical plan; field-level accuracy for time range,
   geography, depth, variables, QC policy, operation and presentation; result accuracy (the
   executed result fingerprint of the predicted plan equals the gold plan's, computed against the
   dev dataset when `QUERY_DATABASE_URL` is set, otherwise reported as skipped);
   clarification appropriateness (asks when the item is ambiguous, not otherwise); latency p50
   and p95; tokens per query; a failure taxonomy (wrong time range, wrong region, missing
   clarification, unnecessary clarification, wrong operation, wrong variables, wrong depth,
   wrong QC, wrong presentation, invalid plan, unsupported mismatch, provider error).
4. Ablations: `schema_only` (policy and schema, no retrieval), `rag` (plus parameter, QC, region
   and help documents), `rag_examples` (plus curated examples); for every configured model
   (`offline` always; `gemini` with a key; the OpenAI-compatible model with a second key).
5. Integrity: prompts, the offline planner and retrieval are tuned on the development split
   only; the report records the commit, the provider and model, the prompt versions, the
   embedding model, the seeds, the split sizes and the reference time; a report produced with
   the offline provider says in its header that the provider is not an LLM and that no key
   existed; the README quotes the latest committed report with that label verbatim.
6. `make eval-nl` runs `python -m eval.nl.harness` with the in-memory retriever, the offline
   provider and no database by default and writes `reports/eval_nl_<date>.md`; `make eval` calls
   it. A pytest runs four items through the harness in CI.

Alternatives: YAML items (rejected, PyYAML is a dev-only dependency); generating items from
templates (rejected, each item is drafted and must be individually reviewable); reporting the
offline numbers as the Stage 4 result (rejected, they answer a different question).

## ADR-0075 - The model decides what a message is; conversational replies; chat as an app

Status: accepted under the owner's authority (ADR-0039), 2026-10-13, after the owner's review
of the live chat ("ola" was answered with a request for a period and an area).

Decision (amends ADR-0072 and ADR-0073):

1. With a model provider every message goes to the planner, which chooses one of `plan`,
   `clarify`, `reply` or `unsupported` (prompt `planner-v2`). `reply` covers greetings and small
   talk in any language, what FloatChat is and can do, what the dataset covers, and short
   explanations of Argo and ocean concepts. Retrieval runs as before, so a reply can draw on the
   catalogue, region and help documents. Off-topic requests stay `unsupported`.
2. The keyword rules of ADR-0072 now answer greetings and help only with the offline provider
   or when the model call fails with an `llm_*` error, so "hello" still gets an answer while
   the provider is overloaded.
3. ADR-0073 extends to replies: every number in a reply must appear in the prompt the model was
   given (dates, regions, limits); otherwise the fixed greeting or help text is shown and the
   interpretation records the rejection. A reply never states a measured value.
4. Replies are stored under the existing `help` message kind with
   `interpretation.kind = "reply"`; no migration. The interface shows no interpretation panel
   for greetings and replies, since no query ran.
5. The chat route fills the viewport: the thread scrolls in its own pane, the composer stays at
   the bottom (centred with the greeting before the first message) and the page footer is not
   shown. A question retried after an error shows once, with its latest outcome. Errors are one
   card with a retry button; the code and correlation id stay in a tooltip.
6. On a conversation's first message the same planning call also returns a two to six word
   title (no extra request on a rate-limited key); the store renames the conversation when the
   title is present and repeats only numbers from the prompt. Without a model the first message
   stays the title. Long titles fade out at the rail's edge instead of scrolling.

Alternatives: a separate classification call before planning (rejected, one more call per
message on a rate-limited key); widening the keyword lists only (rejected, every unlisted
greeting or language fails the same way); a new `reply` message kind (rejected, a constraint
migration for no behavioural gain).

## ADR-0076 - Light ocean theme, decorative copy removed, three.js float hero

Status: accepted under the owner's authority (ADR-0039), 2026-10-14, after the owner rejected
the dark "observatory" design as generic ("AI slop": numbered mono eyebrows, micro-captions,
an illustration hero, a dark navy field) and asked for a light palette, a real float on the
ocean built with three.js, components sourced from 21st.dev, and no lag.

Decision (supersedes the design notes behind ADR-0059 and later restyles; data semantics,
routes and API contracts are unchanged):

1. One light palette, `#03045e` through `#caf0f8`, as tokens on `:root` in `style.css`:
   pale surfaces, navy ink, `#0077b6` for every action and `#023e8a` for hover. Status colours
   are separate and never carry meaning alone. `ocean.css` is deleted; no component holds a
   colour.
2. Charts use the validated light categorical palette (slot 1 is the action blue; the
   data-viz checks for lightness, chroma, colour-vision-deficiency separation and the
   normal-vision floor pass; the three sub-3:1 slots are covered by the table view every
   chart already has). The offline map style uses a pale sea and light land from the same
   file.
3. Typography: Figtree for the interface, Source Serif 4 for titles, the hero and the chat
   reading face, both self-hosted through `@fontsource-variable` (SIL OFL).
4. Removed: numbered eyebrows, kickers, edition and footnote captions, taglines under every
   heading, the "Soon" navigation badges (the `/jobs` and `/forecasts` stubs keep their
   routes), the brand subtitle and the labelled SVG current study. Kept, as quiet secondary
   text: the float-count truncation note, the coverage disclaimer, the histogram bound notice,
   provenance, the chat footnote and the footer attributions.
5. The hero is a vanilla `three` scene (`oceanScene.ts`) in its own async chunk: a 150 × 110
   displaced plane with four directional sine waves, an analytic normal, crest colouring,
   a Fresnel mix to the sky, a clamped sun glint and distance fog into the CSS sky; an Argo
   float of six primitives that samples the same wave function on the CPU for its height and
   tilt. Budget: pixel ratio at most 1.5, `low-power` context, the loop pauses when the hero
   is out of view or the tab is hidden, one frame under `prefers-reduced-motion`, full
   disposal on unmount, and the CSS gradient under the canvas is the poster and the
   no-WebGL fallback. No react-three-fiber, drei, framer-motion or GSAP.
6. Component sourcing from 21st.dev: four crawls (heroes, backgrounds, the shader gallery,
   navigation/footer/stat/card blocks; 236 component pages) and a reviewer pass. The
   registry needs a paid key and the gallery pages hold no source, so components were
   rebuilt from their documented demos and previews, 21st.dev's own "copy the prompt and
   rebuild" path. Licence rule: only a bare MIT value on the component page counts; the
   catalogue's "MIT" text hits were the Tailwind banner. Taken: the bordered KPI grid with
   hairline dividers (shadcnui-blocks Stats 04, MIT), the `dl`-based stat semantics and
   tabular numbers (kuratlielia Stats Band, MIT, without its `motion` dependency), the
   two-column footer with a hairline credit row (arihantcodes Footer Section, MIT). Studied
   for structure only, no code copied, because their licence field is empty: GLSL Hills
   (designali-in) and Particle Wave (jahed). The shader gallery is skipped: its presets have
   no published source or licence, the dashboard already runs two WebGL contexts, and the
   `@paper-design/shaders` package behind the `paper-*` presets is Apache-2.0, which the
   owner has not accepted as equivalent to MIT.
7. Validation for this and every later restyle: Vitest, TypeScript, ESLint, Prettier, the
   production build (the `oceanScene` chunk must stay separate from the entry), the
   Playwright suite against the dev stack, and screenshots at 1440 px and 390 px, with and
   without reduced motion, checked for horizontal overflow.

Amendment (2026-10-15, owner's reference image): the hero is composed as a cross-section of
the sea, sky above and the underwater half below a wave-topped translucent water wall, with
the copy in white over the underwater half, low-poly clouds, bubbles, a white collar on the
float and a yellow hull (the one colour outside the palette, after the instrument itself).
The budget in point 5 is unchanged; the copy's top edge is kept below the waterline by the
camera pitch, checked numerically in the capture script. Later the same day: the float became
a GLB model authored in the repository (`apps/web/scripts/build-float-model.mjs`, served from
`public/models`), lit by a prefiltered environment and a shadow-casting sun; the clouds became
a procedural sky shader; the satellite was made small and distant; the hero fills the viewport
and the pitch follows the measured position of the copy block. `docs/web-design.md` has the
detail.

Alternatives: react-three-fiber with drei's water (rejected, 2 to 3 MB of dependencies and a
reconciler for one scene); a video of the sea (rejected, no offline guarantee and no
interaction with the page's width); a 21st.dev globe hero (rejected, 13 of 60 heroes in the
crawl are globes, and the site is about one ocean); keeping the dark theme with lighter copy
(rejected by the owner).

## ADR-0077 - Stage 5 scope: branch, PostgreSQL job queues, worker topology, no Celery

Status: accepted under the owner's authority (ADR-0039; owner instruction 2026-10-15 to
complete Stages 5 and 6 on separate branches and decide every open question).

Decision:

1. `codex/stage-5` branches from `design/ocean-light` at `b688cd9`, the owner's current line
   (Stage 4, the model fallback and the redesign are not merged into `main` yet); its pull
   request targets `design/ocean-light` so the review diff is this stage only. Stage 6 branches
   from `codex/stage-5`.
2. The PRD §21.2 queues (`ingestion`, `interactive-analysis`, `bulk-analysis`, `export`,
   `forecast`) are names, not brokers: `ingestion` is the Stage 1 ticket queue; the others are
   the `queue` column of `app.analysis_job`, claimed with `FOR UPDATE SKIP LOCKED`, a two-minute
   lease renewed by a thirty-second heartbeat, and at-least-once semantics through durable chunk
   states (PRD §5.9). A worker process serves the queues named on its command line
   (`floatchat jobs --queues export,forecast`), so queues can get their own processes, memory
   limits and concurrency without a broker. Celery and Redis stay out of the workers
   (ADR-0047 precedent; build prompt rule 8).
3. Dev stack topology: `acquire` (the only service that sees the Argovis key), `process`,
   `supervisor` and `jobs` from the API image beside the existing services;
   `tests/test_compose.py` now asserts this set and still that no Celery exists.

Alternatives: Celery with Redis (rejected: a second queue system beside the accepted
PostgreSQL one, a broker dependency and a new framework the owner did not approve); jobs inside
FastAPI background tasks (rejected by PRD §5.9); one job table without queue names (rejected:
§21.2 asks for separable workload classes).

## ADR-0078 - Historical ingestion runs for Stage 5 jobs

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Context: Stage 1 enforces the twelve-month eligibility window in SQL (the `ingestion_run`
trigger, `ensure_measurement_month`, `commit_publication`) and its planner covers the whole
`indian-ocean-v1` envelope (`persist_plan` rejects a plan that omits a tile). Stage 5 must fetch
ten years of one region.

Decision:

1. A third run mode `historical`: its reference time is the requested end (so the Stage 1
   window `[T minus 12 months, T)` is exactly the requested interval), its span is at most
   twelve months, its end is at or before actual UTC now, and it is admitted in a normal
   environment or a disposable acceptance environment. No eligibility rule of Stage 1 changes;
   the mode CHECKs, `admit_run`, the trigger and `persist_plan` learn the mode (migration
   0019). `query_environment` takes its reference time from non-historical runs only, so the
   dashboard's hot and window labels do not move; historical runs count in `completed_runs`,
   which invalidates the ADR-0067 memo when they commit science.
2. A historical run plans only the tiles its input descriptor names (`tiles`); coverage
   receipts and slots are per tile, so a partial-envelope run is sound. Fetch polygons stay
   the ten-degree tiles; the region filter applies at query and export time.
3. A ten-year job is one historical run per calendar year of missing months, executed one at a
   time (`admit_run` keeps one open run per scope; `overlap_skip` makes the job wait). The
   scheduled daily run (`floatchat schedule`) is unaffected: it stays normal mode.
4. Historical months are stored like any other: identity registry, levels in monthly
   `core_measurement` partitions (created on demand by `ensure_measurement_month`) and the
   Parquet part, in one commit. This deviates from PRD §8.4's Parquet-only tier for older
   months because the Stage 1 commit is one transaction over both stores and a second commit
   path is Stage 1 surgery this stage should not do. Measured consequence to record in the
   gate: PostgreSQL bytes per ten-year region. Trigger for a Parquet-only path: the
   PostgreSQL volume exceeding the host's capacity or the scale path of §21.3 step 6.
5. The dev stack runs the ingestion pool: `scripts/bootstrap_db.py` creates the
   `floatchat_ingest` login (member of `floatchat_ingestor`, `DB_INGEST_PASSWORD`) and, when the
   database holds exactly one environment, adopts it into the stack (bucket, queue namespace
   and compose project set to the stack's own values), because the imported acceptance row
   still named its session's bucket while its parts live in `floatchat-dev`. `acquire` gets
   `ARGOVIS_API_KEY` and `FLOATCHAT_LIVE_INGESTION_ENABLED` from the restricted configuration
   file; the integration project leaves both empty, so a fetch there ends with
   `live_ingestion_disabled` and the job is partial, which is the PRD §22 behaviour under test.

Alternatives: a Parquet-only historical commit (rejected for this stage, point 4); fetching
through a new direct Argovis client in the job worker (rejected: it would bypass landing,
validation, quarantine and the catalogue); the GDAC bulk source (kept as an option; its rows are
not visible to the query API, ADR-0056); lifting the window for normal runs (rejected: the
contract's retention semantics depend on it).

## ADR-0079 - Job model, idempotency and attachment, events, artefact lifecycle, signed downloads

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. Tables `app.analysis_job`, `app.analysis_job_chunk`, `app.analysis_job_event`,
   `app.analysis_artefact` (docs/stage5-plan.md §3 W1). Job states: `queued`, `fetching`,
   `exporting`, `completed`, `partial`, `cancelled`, `failed`; chunk states `pending`,
   `running`, `complete`, `reused` (coverage already committed), `failed`, `cancelled`.
   `version` is the optimistic concurrency field (PRD §13.2); cancel and claim compare it.
2. Jobs belong to the Stage 4 client identifier (ADR-0072) until Stage 7. `Idempotency-Key`
   (header or body) is unique per client: the same key returns the same job; a different key
   with an identical request (`request_sha256`) while that job is active attaches to it
   (`attached: true`, PRD §8.4). Another client's identical request is a new job that reuses
   the coverage the first commits; cross-client attachment waits for users and quotas.
3. Progress events are rows with a per-job sequence. `GET /v1/jobs/{id}/events` streams them
   as SSE with `id:` set to the sequence, resumes from `Last-Event-ID`, writes a comment
   heartbeat every fifteen seconds and closes after a terminal event. The chat's SSE writer
   is reused for the wire format.
4. Artefacts live under `exports/<job>/<artefact>.<ext>` in the application bucket with
   `expires_at` seven days after creation. The download URL is
   `/v1/artefacts/{id}/download?token=<expiry>.<hmac>` signed with `ARTEFACT_SIGNING_KEY`
   (generated locally, never in the repository) and valid fifteen minutes; the API streams
   the object. Expiry: the reconciler sets `expired` first, then deletes the object, then sets
   `deleted` (catalogue before object, PRD §8.4). An object the worker wrote whose artefact row
   was never committed is unreachable (no row, no URL) and is removed by the reconciler after
   one hour.

Alternatives: MinIO presigned URLs (rejected: the browser cannot reach MinIO, and the URL
would carry the in-cluster host); global attachment (deferred, point 2); Redis pub/sub for
events (rejected: PostgreSQL is the job authority, PRD §22 "Redis restart").

## ADR-0080 - Export content, manifest and provenance sidecar; DuckDB in the worker

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. An export is one long table, one row per measurement level: `profile_id`,
   `platform_number`, `cycle_number`, `direction`, `observed_at` (UTC ISO-8601), `longitude`,
   `latitude`, `pressure`, `temperature`, `salinity` (the qc-policy-v1 selected values, null
   when the policy rejects the level), then for each variable the original, adjusted, QC,
   adjusted QC and data-mode columns, so a reader can audit the selection. Variables not
   requested are omitted. CSV is UTF-8 with a header; Parquet is zstd-compressed.
2. Beside the data object the job writes `manifest.json` (schema `export-manifest-v1`:
   request, plan and its SHA-256, format, columns and units, row and profile counts, bytes,
   SHA-256, created and expiry times, coverage with the slots missing, partition ids and
   hashes, the Argo and Argovis citations, the application commit) and `provenance.json`
   (PRD §17 fields through the Stage 2 provenance builder). Both are stored with the data
   object and returned by the job detail; the manifest is also embedded in the artefact row.
3. The worker produces the files with DuckDB over the verified parts (members selected in
   PostgreSQL through `profile_slot_statement`, as the query route does) using `COPY ... TO`
   into a private export directory, with `enable_external_access = false`,
   `allowed_directories` limited to the part cache and that directory, a memory limit and two
   threads. The API never runs an export. Row and profile counts come from the same statement.
4. The jobs worker has its own part cache volume (4 GiB) so its fills and evictions never
   touch the API's cache.

Alternatives: pandas (rejected, PRD §5.8 memory); exporting through `POST /v1/query` pages
(rejected: the 366-day and row limits exist to protect the API); wide per-profile tables
(rejected: levels differ per profile).

## ADR-0081 - Stage 5 API, web routes, chat job offer, failure tests, ten-year report

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. Routes: `POST /v1/exports` (202), `GET /v1/jobs`, `GET /v1/jobs/{id}`,
   `GET /v1/jobs/{id}/events`, `POST /v1/jobs/{id}/cancel`, `GET /v1/artefacts/{id}/download`;
   codes `job_not_found` (404), `job_conflict` (409), `artefact_unavailable` (410),
   `token_invalid` (403), `jobs_unavailable` (503). The export request is `export-request-v1`:
   the plan fields without an operation, `format`, an optional `idempotency_key`; the span
   limit for jobs is twenty years (`JOBS_TIME_SPAN_DAYS`).
2. Web: `/jobs` and `/jobs/:jobId` replace the stubs; the dashboard's export button creates a
   job for the current filters; the chat shows an offer card when a plan fails only the span
   rule (`job_offer`, stored as kind `help` with `interpretation.kind = "job_offer"`, no
   migration, like ADR-0075's replies).
3. Failure tests (PRD §22) run over doubles in the unit suite and once for real in the gate
   checklist: worker killed mid-chunk (resume, no repeated chunk), upstream down (partial with
   missing slots), object written without a catalogue commit (unreachable, reconciled).
4. `reports/historical_jobs_<date>.md` is written by `scripts/stage5_report.py` from the job
   rows of two runs of the same ten-year request: chunks, duration, HTTP attempts and retries
   from the ingestion runs, the cache reuse ratio (slots reused over slots required), and the
   PostgreSQL and object bytes the region added.

## ADR-0082 - Stage 6 scope: branch, forecasts as jobs, the forecast tables

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. `codex/stage-6` branches from `codex/stage-5`; its pull request targets `codex/stage-5`
   (stacked: the jobs worker, the `forecast` queue and the historical runs are inputs).
2. A forecast request is a job of kind `forecast` on the `forecast` queue, served by the Stage 5
   jobs worker with the Stage 5 lifecycle (claims, leases, events, cancellation, client
   scoping). Chunks: `series` (build and snapshot the regular series) and `model` (backtest,
   select, forecast, publish). The job's result names the definition, the model version and
   the run.
3. PRD §6.9 tables (migration 0020): `app.forecast_definition` (the series definition, unique
   per client and definition hash), `app.forecast_model` (one row per trained version with its
   training snapshot, parameters, metrics, diagnostics and artefact key), `app.forecast_run`
   (one row per published, experimental or refused forecast with history, forecast, backtest,
   warnings, reason, seed). The application login writes them.
4. `statsmodels` (0.14.6, PRD §5.12) and `scipy` join `packages/core`; `uv.lock` is regenerated.

Alternatives: forecasting inside the API request (rejected: minutes of CPU, PRD §5.9); a separate
forecast worker process now (not needed: the queue name already separates the workload, and
`floatchat jobs --queues forecast` gives it its own process when wanted).

## ADR-0083 - The forecastable unit, the series builder, the snapshot and the missing-data policy

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. Unit (PRD §12.1): variable `temperature` or `salinity`; one named region; one depth band
   (default 0-100 dbar); monthly frequency; profile-balanced mean (the per-profile mean of the
   policy-selected values in the band, then the mean over profiles of the month);
   qc-policy-v1 `science_ready`; `min_profiles` per month (default 5, range 1-100). The
   definition hash is the SHA-256 of these fields.
2. Builder: DuckDB in the jobs worker over the verified parts of the definition's months and
   tiles, members from PostgreSQL (`profile_slot_statement`), the query engine's aggregate
   template (`group_by month`, `unit profile`, metrics `mean` and `count`), one execution per
   calendar year to keep the member table and the part list bounded. The number trained on is
   the dashboard's number for the same month.
3. Snapshot `series-snapshot-v1`: dataset version (environment id, latest completed run,
   completed runs), the partition ids and SHA-256 of every part read, the region version and
   hash, the policy versions, the months with mean and profile count, the missing-data
   treatment, and the builder's commit. Stored at `forecasts/<definition>/<snapshot>.json`
   and embedded in the model's `training_snapshot`; the six evaluation snapshots are committed
   under `eval/forecast/series/`.
4. Missing policy, recorded in the snapshot: a month with fewer than `min_profiles` profiles is
   missing; leading and trailing missing months are trimmed; interior gaps are filled by linear
   interpolation only when the missing fraction is at most 20% and no gap exceeds two months,
   otherwise the series is refused (`missingness_exceeds_policy`). Filled months are flagged in
   the history the UI shows.

Alternatives: measurement-weighted means (rejected by PRD §12.1); seasonal interpolation
(rejected: it would feed the model's own assumption back into its training data).

## ADR-0084 - Models, backtest protocol, metrics, selection, refusals, artefacts, seeds

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. Baseline: seasonal naive with period 12 (the value twelve months earlier); its intervals come
   from the empirical quantiles of its in-sample errors per horizon.
2. Candidates: `statsmodels` SARIMAX with trend `c` when `d = D = 0` else none, orders on the
   grid `p,q ∈ {0,1,2}`, `d ∈ {0,1}`, `P,Q ∈ {0,1}`, `D ∈ {0,1}`, `s = 12` (144 orders),
   `enforce_stationarity` and `enforce_invertibility` on, fits that fail to converge or raise
   dropped. All orders are fitted once on the first training window and ranked by AICc; the
   best three enter the backtest. This is the bounded search of PRD §12.2 step 9.
3. Backtest (PRD §30.4): rolling origin, expanding window, at least 12 folds, horizons 1, 2 and
   3 months, refit per fold; folds that fail to fit count as misses for that candidate.
   Metrics per horizon: MAE, RMSE, MASE (scale: the in-sample mean absolute error of the
   seasonal naive on the fold's training window), coverage of the 80% and 95% intervals.
4. Selection (PRD §12.2 step 12): among candidates whose mean MASE over the horizons is at least
   5% below the baseline's, the one with the fewest parameters (ties: the lower MASE); the
   selected model's full-history residuals must pass Ljung-Box at lag 12 (p > 0.05) and have a
   finite, near-zero mean, else the next candidate is tried. With no candidate left the run is
   `experimental`: the baseline forecast is shown, labelled as such, with every candidate's
   metrics in the table and no authoritative claim (PRD §22).
5. Refusals (PRD §12.3): fewer than 36 regular months (`history_too_short`), the missing policy
   (`missingness_exceeds_policy`), standard deviation below 1e-6 of the mean's magnitude or
   zero (`series_constant`), horizon above a quarter of the history (`horizon_disproportionate`).
   A refused run stores the history (when built) and the reason; no model row is written.
6. Artefacts: the selected model's parameters, order, training window, metrics and the snapshot
   id as JSON at `forecasts/<definition>/model-v<version>.json` (no pickles). Seeds: numpy
   seed 20261016 for any randomised step; SARIMAX fits are deterministic given the data.
7. Interpretation boundary (PRD §12.4): the run carries the fixed text "This is a statistical
   extrapolation of a derived observational series (ARIMA/SARIMA on monthly profile-balanced
   means). It is not a physics-based ocean forecast and must not replace an operational ocean
   model." The UI prints it on every run.

Alternatives: auto-ARIMA style stepwise search (rejected: less reproducible; the grid is small
enough); in-sample AIC as the selection criterion (rejected by PRD §9.5 step 5); exponential
smoothing candidates (deferred; recorded as future work).

## ADR-0085 - Forecast API, workspace UI, evaluation harness and report integrity

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Decision:

1. `POST /v1/forecasts` (202; `forecast-request-v1`: variable, region, depth_dbar, horizon 1-12
   default 3, min_profiles, idempotency key) creates the job and the definition;
   `GET /v1/forecasts` lists the client's runs; `GET /v1/forecasts/{run_id}` returns history,
   forecast with 80% and 95% intervals, the backtest table (baseline and candidates per
   horizon), the model, the snapshot summary, warnings, the reason when refused, and the
   boundary text. Code `forecast_not_found` (404). The job itself is read through `/v1/jobs`.
2. Web: `/forecasts` (form and the list of this browser's runs) and `/forecasts/:forecastId`
   (history and forecast chart with interval bands and the fill flags, metrics table, facts,
   limitations). The chart is never rendered without the metrics table on the same page.
3. `make eval-forecast` runs `python -m eval.forecast.harness` over the committed snapshots in
   `eval/forecast/series/` (at least six: three regions × temperature and salinity, plus any
   refusal case), with the fixed seed, and writes `reports/eval_forecast_<date>.md` and a JSON
   sidecar: commit, snapshot ids and dataset versions, per-series backtest metrics for the
   baseline and every candidate carried, the selected model, baseline wins and losses,
   refusals with reasons. `--rebuild` regenerates the snapshots from a running stack.
   `make eval` runs both harnesses.
4. The README results table quotes the committed report only; the "improvement over the
   baseline" is reported per series, never as one number.

## ADR-0086 - Quarantined slots are reported, not re-fetched; finalisation runs under its own budget

Status: accepted under the owner's authority (ADR-0039), 2026-10-16 (found during the Stage 5
historical runs).

Context: Stage 1 quarantines a whole month-tile when any upstream profile carries a data
warning it does not tolerate (ADR-0040/0046) and writes no coverage receipt for it, so the
catalogue reports the slot missing forever; the job runner fetched it three times per request
(the Arabian Sea tile 50:20 in 2017-02 was quarantined in four runs). Separately,
`finalize_run` captures whole-store evidence (`scientific_snapshot`, the availability counts of
`report_metrics_snapshot`) whose cost grows with the retained store; with the historical months
it reached about 75 s against the 60 s transaction bound and no run could close.

Decision:

1. Before every admission and after every run the job runner splits the still-missing slots of
   a fetch chunk into fetchable and quarantined, reading quarantined leaves of closed runs of
   the environment (`IngestionRuns.quarantined`). Quarantined slots are never admitted again;
   a chunk whose remaining slots are all quarantined completes with them listed
   (`quarantined_slots` in its evidence), the job result carries the list, the export declares
   the gap, and the job ends `partial`: the data is missing by policy, not by failure. The job
   page and the historical jobs report say so.
2. `Repository.finalize` runs under its own budget (`INGESTION_FINALIZE_BUDGET_SECONDS`,
   default 600 s, never below 60 s) instead of the per-statement bound of 60 s; nothing else
   changes its bound. The whole-store snapshots remain O(store) and are recorded as the next
   scalability item: incremental manifests for `scientific_snapshot`, run-scoped availability
   counts, or a cheaper evidence design (Stage 7 or a Stage 1 follow-up).

Alternatives: writing a quarantine receipt into the catalogue (a Stage 1 change to the coverage
contract; preferred long-term, out of scope tonight); treating quarantined slots as covered
(rejected: the data is absent and the manifest must say so); scoping the availability counts
to the run now (rejected tonight: it changes the Stage 1 gate's evidence semantics without a
review).


## ADR-0087 - Stage 7 identity: OIDC with PKCE, JWT validation in the API, roles in FloatChat's database, a local issuer for development

Status: accepted under the owner's authority (ADR-0039), 2026-10-16 (Stage 7 plan review).

Context: PRD §15.1 asks for Authorization Code with PKCE against a managed provider and for
FastAPI to validate signature, issuer, audience, expiry and claims; §15.2 asks for `researcher`
and `administrator` in v1 with administrators managing roles; §16.1 forbids a frontend rebuild
for rotation. The owner provides the provider account (build prompt, "Needs from Aayush").

Decision:

1. **Provider.** Auth0's free plan is recommended to the owner
   ([docs/stage7-oidc-setup.md](docs/stage7-oidc-setup.md)); the code depends only on OIDC
   discovery, a JWKS, RS256/ES256 JWT access tokens and a configurable audience, so any
   compliant provider works. The owner hands over `OIDC_ISSUER`, `OIDC_AUDIENCE`,
   `OIDC_CLIENT_ID` and `AUTH_BOOTSTRAP_ADMIN_EMAILS`; there is no client secret (public SPA).
2. **Validation.** `floatchat_core.auth.OidcValidator` fetches
   `{issuer}/.well-known/openid-configuration` and the JWKS lazily, caches them, refreshes on an
   unknown `kid` at most once a minute, and verifies with `PyJWT` + `cryptography`: signature,
   `iss` equal to the configured issuer, `aud` containing the configured audience, `exp`, `nbf`
   and `iat` with 60 s leeway, non-empty `sub`, `alg` restricted to RS256 and ES256. Failures are
   401 `unauthenticated` with `WWW-Authenticate: Bearer error="invalid_token"`; a discovery or
   JWKS fetch failure with an empty cache is 503 `auth_unavailable`. `OIDC_URL_REWRITE`
   (`from=>to`, a prefix pair) is applied to the discovery URL and to every URL read from the
   discovery document (`jwks_uri`, `userinfo_endpoint`); the dev stack sets
   `http://localhost:5556/dex=>http://dex:5556/dex`, which is a no-op for any other issuer.
3. **Accounts and roles.** `app.account` keys on `(issuer, subject)`. A first authenticated
   request provisions the row from the provider's `userinfo` endpoint (email, `email_verified`,
   name), refreshed at most daily; a provider without `userinfo` yields an account without an
   email. Role defaults to `researcher`; a verified email listed in
   `AUTH_BOOTSTRAP_ADMIN_EMAILS` becomes `administrator` at provisioning. Administrators change
   roles through the admin API; the last administrator cannot be demoted or disabled. Role
   checks run in FastAPI after validation (PRD §15.2); the LLM never sees or sets roles.
4. **Browser.** `oidc-client-ts` through `react-oidc-context`, configured from
   `GET /v1/auth/config` (public: issuer, client id, audience, scopes `openid profile email
   offline_access`). The user and tokens live in the library's default `sessionStorage` store
   (per tab, cleared when it closes; never `localStorage`), so a reload does not need a silent
   iframe renewal that third-party-cookie blocking breaks; renewal uses refresh-token rotation;
   sign-out uses the provider's `end_session_endpoint` when advertised. Every client
   sends `Authorization: Bearer`; SSE already runs over `fetch`, so the header reaches the
   stream routes too.
5. **Local issuer.** The dev stack runs Dex (pinned digest in `infra/images.json`) with a
   public PKCE client `floatchat-web`, `web.allowedOrigins` for `http://localhost:5173`,
   `:5174` and the `127.0.0.1` pair (the browser exchanges the code against Dex directly),
   `oauth2.skipApprovalScreen: true`, static users `admin@floatchat.local` and
   `researcher@floatchat.local` (development passwords in the compose file, not secrets),
   `oauth2.passwordConnector: local` so `scripts/dev_token.py` and the Playwright helper obtain
   tokens without a browser, and a healthcheck so `compose up --wait` covers it. CI's
   integration job uses the same container. Before anything is built on it, one password-grant
   call against the pinned image shows whether its access token is a JWT; if it is opaque, the
   dev stack validates the ID token instead and this ADR is amended. Unit tests sign
   tokens with a key generated in the test and inject the JWKS; no test fetches a network
   issuer. Setting the three `OIDC_*` values switches the stack to the real provider.

Alternatives: roles as provider claims through an Auth0 Action (rejected: provider-specific
setup on the owner's side, and §15.2 puts role management in FloatChat); Clerk (rejected:
session-token SDK rather than a plain PKCE flow against an API audience); self-hosted Keycloak
(rejected: not managed, and a JVM does not fit beside the stack on the 3.7 GB host); a cookie
BFF session (deferred: PRD §14.3 allows it, but it adds server-side session state and a
same-site requirement the Stage 8 split hosting does not meet); `python-jose` or `authlib`
(rejected: `PyJWT` is the smaller, maintained dependency with a JWKS client).

Amendment (2026-12-06, CI drift): after the provider's callback, `AuthProvider` set the
return address with `history.replaceState`, which React Router does not observe. The router
kept the `/dashboard` the index route had already redirected to, so a sign-in started from a
deep link (`/chat`, `/forecasts`, a filtered dashboard) landed on the plain dashboard. It now
dispatches `popstate` after replacing the address. The browser tests found this, together with
the integration stack's random web port, which Dex refused as an origin; that port is now 5173.

## ADR-0088 - Account scoping and quotas: dimensions, defaults, overrides, status codes

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Context: Stages 4-6 scoped conversations, jobs and forecast runs to a browser-generated
`X-FloatChat-Client` header (ADR-0073, ADR-0079), a placeholder for identity. PRD §15.3 lists
the quota dimensions; the build prompt picks requests per minute, concurrent jobs, maximum
date range and area, LLM tokens per day, and "429 with Retry-After".

Decision:

1. **Scoping.** `account_id` replaces the client header on `app.chat_conversation`, `app.job`,
   `app.forecast_run` and `app.llm_call`. Lists filter by the caller's account; a resource of
   another account answers 404 (no existence leak). Rows created before the migration keep
   their `client_id` and are not listed. The header is removed from the API, the web and the
   scripts; scripts authenticate with `FLOATCHAT_API_TOKEN`.
2. **Policy.** `QuotaPolicy` per role with per-account overrides in
   `app.account.quota_overrides` (administrator-editable):

   | dimension | researcher | administrator |
   | --- | --- | --- |
   | requests/min, `interactive` class | 120 | 600 |
   | requests/min, `chat` class | 20 | 60 |
   | requests/min, `jobs` class (create export or forecast) | 10 | 60 |
   | concurrent active jobs | 3 | 10 |
   | LLM tokens per UTC day | 200 000 | 1 000 000 |
   | interactive date range (days) | 366 (`QUERY_TIME_SPAN_DAYS`) | 366 |
   | interactive area (square degrees) | measured from the largest named region at implementation | same |

   Public unauthenticated routes are limited per client address at 60/min; the address is
   taken from `X-Forwarded-For` behind `TRUSTED_PROXY_HOPS` proxies (0 in development; Caddy
   and Cloudflare in Stage 8), otherwise from the socket. Global caps
   (`LLM_DAILY_TOKEN_CAP`, `LLM_DAILY_USD_CAP`, `QueryLimits`, `JobLimits`) stay.
3. **Mechanics.** Requests per minute: a Redis sliding window per account and class
   (`ZADD`, `ZREMRANGEBYSCORE`, `ZCARD` in one Lua script, 60 s keys); when Redis errors, an
   in-process token bucket with the same rate takes over and a counter records the fallback.
   Concurrent jobs: counted and reserved inside the job-creation transaction with the
   account row locked. Token-day: the sum of `app.llm_call` tokens for the account and UTC day,
   checked before planning. Date range and area: in plan validation, after the existing
   limits, using the resolved policy.
4. **Status codes.** Rate, concurrency and token-day rejections are 429 `quota_exceeded` with
   `Retry-After` (seconds until the window frees; the expected end of the oldest active job,
   at least 30 s; seconds to UTC midnight) and `X-RateLimit-Limit`, `X-RateLimit-Remaining`.
   Date-range and area rejections keep the existing envelope: 422 `plan_invalid` with the
   detail code `unbounded_request` naming the limit, and no `Retry-After`: time does not make
   the request valid, and RFC 6585 defines 429 for request rates. The gate report flags this
   reading of the build prompt.
5. **Accounting.** `app.usage_daily(account_id, day, route_class, requests, rejected,
   llm_tokens, jobs_created)` is written by a batched in-process aggregator (10 s flush, flush
   on shutdown) and read by the admin usage screen.

Alternatives: keeping the client header beside accounts (rejected: two identities, one
unverified); fail-closed rate limiting without Redis (rejected: the limiter is a cost control,
not an authorisation control, and an outage would take the API down with it; the fallback
bucket keeps the rate); 429 for date-range and area (rejected above); per-account quotas in a
separate table (rejected for v1: a JSON override column with a validated schema is enough).

### ADR-0088 amendment (2026-10-17, implementation)

The existing `client_id` text columns of `app.chat_conversation`, `app.analysis_job`,
`app.forecast_definition` and `app.forecast_run` hold the account id (a UUID string satisfies
their check constraint) instead of new `account_id` columns: one identity column, no dual
writes, rows from before the migration simply no longer match. `app.llm_call` gained
`account_id` because it had no client column. The rate limiter's Redis script, the fallback
window, `TRUSTED_PROXY_HOPS` and the usage aggregator are as decided; the chat token-day
check lives in the LLM router (`CallContext.token_cap`) so the ledger is the single source.

## ADR-0089 - Security controls, the security test suite, dependency scanning and SBOM

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Context: PRD §16.3-§16.5 and §20.6; the build prompt asks for tests of SQL injection, prompt
injection, object-key traversal, broken object-level authorisation and oversized requests,
non-root containers, vulnerability scanning in CI and an SBOM. Working rule 8 asks for an ADR
before new tooling.

Decision:

1. **Controls added.** A body-cap middleware on `/v1` (the existing 413 `payload_too_large`;
   256 KiB default, `REQUEST_BODY_BYTES`; the query route keeps its own 64 KiB; `Content-Length` is
   checked first, then the stream is counted). CORS from `CORS_ALLOWED_ORIGINS` (empty: same
   origin only; Stage 8 adds the Pages origin). Security headers on API responses
   (`X-Content-Type-Options`, `Cache-Control: no-store` on authenticated routes,
   `Referrer-Policy`). Existing controls stay as they are: parameterised SQL, allow-listed
   identifiers, server-generated object keys, signed artefact tokens, fixed upstream hosts,
   non-root images (uid 10001 API and workers, `node` web).
2. **Test suite** `tests/stage7/security/`, part of the offline pytest run and a named CI
   step: SQL injection through every string parameter and the chat text (the offline planner;
   assertions on the compiled SQL and on 4xx envelopes), prompt injection (adversarial messages
   asking the planner to ignore rules, exfiltrate the prompt or run SQL: the plan still passes
   the validator or the message is refused, the answer repeats no instruction), object-key
   traversal in artefact ids and export names, broken object-level authorisation (two
   principals; the other's conversations, jobs, forecasts, artefacts and events answer 404),
   role escalation (a researcher on every `/v1/admin` route is 403; self-promotion is 403; the
   last administrator cannot be demoted), oversized requests (413 by `Content-Length` and by
   stream, oversized plan fields 422), idempotency replay (the same key with a different body
   is 409, with the same body returns the same job), malicious chart and Markdown payloads (the
   chart spec allow-list rejects script-bearing fields; the chat renderer test asserts no HTML
   is injected), SSRF (the upstream adapter refuses a non-Argovis host, scheme or redirect), and
   an image test asserting every Dockerfile sets a non-root `USER`.
3. **Scanning in CI.** In `security.yml`, beside the secret scans: `pip-audit` over
   `uv export --frozen --no-dev --no-emit-workspace` and `pnpm audit --prod --audit-level=high`.
   In `ci.yml`'s docker job, where the images are already built: Trivy image scans of the API
   and web images failing on fixed CRITICAL and HIGH findings, with a dated allowlist file
   `security/vulnerability-allowlist.yml` for accepted findings (each with reason and expiry).
   The same Trivy run writes CycloneDX SBOMs for both images, uploaded as workflow artefacts; `make sbom` runs Trivy in Docker locally and writes `sbom/*.cdx.json` (ignored
   by git; Stage 8 attaches them to releases).

Alternatives: Grype and Syft (equivalent; one tool is simpler and Trivy covers scan and SBOM);
`safety` (rejected: commercial database terms); an OWASP ZAP dynamic scan (deferred to Stage 8
against staging); committing SBOMs to the repository (rejected: build outputs that change with
every lock update).

### ADR-0089 amendment (2026-10-17, implementation)

The body cap is pure ASGI and outermost: a declared `Content-Length` above the bound is
answered at once; a body without a usable length (chunked) is buffered up to the bound and
replayed to the application, because an exception raised from inside `receive()` surfaces as a
500 through the middleware stack rather than as the 413 envelope. CORS is installed only when
`CORS_ALLOWED_ORIGINS` names origins. Trivy reads accepted findings from `.trivyignore.yaml`.

Amendment (2026-12-06, CI drift): `aquasecurity/trivy-action` is pinned by commit
(`ed142fd`, v0.36.0). The action's tags were hijacked in March 2026 and the unprefixed tags,
including the `0.33.1` this ADR used, were deleted, so CI could no longer resolve it; release
tags can move, commits cannot. New advisories were fixed by version bumps: certifi 2026.11.20,
OpenTelemetry 1.45.2 / 0.66b2, pydantic-settings 2.14.2, vite 7.3.8, react-router 7.18.7. The
database image now installs PostGIS 3.6.4 from the PGDG archive with an exact version: the live
repository had moved to a 3.7.0 build for newer 17.x servers that fails to load on the pinned
17.6 server (`undefined symbol: heap_datum_check`), which broke every fresh image build.
Once Trivy ran again it failed on fixed Debian packages in the pinned Python and Node bases (47
in the API image, 7 critical) and on the `uv` binary left in the API image. Both images now run
`apt-get upgrade` at build time, and the API image removes `uv` after installing the
environment; nothing runs it at runtime. Base digests stay pinned; the upgrade step trades
byte-for-byte reproducible builds for current security fixes.
The web image's scan then failed on Node packages: vitest 4.0.18, undici and cross-spawn in
the lockfile (now vitest 4.1.12, undici 7.30.5, cross-spawn 7.1.2); tar, sigstore, pacote and
others bundled in pnpm 10.33.0 and in the base image's npm. pnpm is 10.34.9 everywhere
(`packageManager`, CI, the image), and the image deletes the bundled npm, which nothing in it
runs. pnpm 10.34.9 still bundles cross-spawn 7.0.6, whose advisory (CVE-2026-137199) is
command injection on Windows only; `.trivyignore.yaml` accepts it for corepack's copy of pnpm
alone, until 2027-03-06.
The next scan found two more Windows-only cross-spawn advisories and twenty tar advisories in
pnpm's bundled tar 7.5.22. They are fixed only in tar 8, and no pnpm release bundles tar 8 yet
(11.29.0 ships 7.5.23). The owner accepted all of them on 2026-12-06, again for corepack's copy
of pnpm alone and until 2027-03-06. pnpm uses that tar only at build time, on packages whose
sha512 the frozen lockfile pins, and the deployed web app is static files without pnpm.

## ADR-0090 - OpenTelemetry end to end: SDK, Jaeger and Prometheus in the dev stack, queue propagation, metrics and alerts

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Context: PRD §18 and §4 (vendor-neutral traces, metrics and correlated logs); the build prompt
asks for traces across API → queue → worker → storage, a metrics subset and four alerts. The
host has 3.7 GB of memory with the stack running (ADR-0086 context).

Decision:

1. **SDK.** `opentelemetry-sdk` with OTLP over HTTP in the API and every worker entry point,
   configured from `TELEMETRY_ENABLED` (default true in the stack, false under pytest),
   `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT`, `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`,
   `OTEL_SERVICE_NAME`. Instrumentations: FastAPI, psycopg, redis, httpx, botocore. Spans
   carry plan hash, route class, dataset, job id, chunk id, run id and account id (never a
   token, email or prompt text). Log records gain `trace_id` and `span_id`.
2. **Backends.** Jaeger all-in-one (OTLP 4318, UI 16686, in-memory with
   `--memory.max-traces` sized for the limit, 256 MiB) and Prometheus 3 started with
   `--web.enable-otlp-receiver` (metrics pushed to `/api/v1/otlp/v1/metrics`, 256 MiB limit,
   7-day retention, `otlp.promote_resource_attributes: [service.name]` so series keep their
   service label; instruments declare units and the first export is checked so the OTLP
   translation does not produce `_total_total`) as two dev-stack services with pinned digests;
   no collector. A new `python3 -m scripts.dev dev --lean` flag leaves them and Dex's
   companions out for heavy local runs; the full stack's memory is measured once early in W5
   and recorded.
3. **Propagation across the queue.** `trace_context` (W3C `traceparent`, optional
   `tracestate`) is written on `app.job` at creation and on `app.ingestion_run` at admission;
   the jobs worker starts the job span as a child of the stored context and each later run as
   a child with a link; the Stage 1 supervisor, acquire and process workers continue the run's
   context. One chat request that offers and creates a job is therefore one trace from the
   API through the workers to MinIO.
4. **Metrics and alerts.** The instruments listed in `docs/stage7-plan.md` §5. Rules in
   `infra/observability/alerts.yml`: `IngestionStale` (no completed daily run for 26 h),
   `QueueAgeHigh` (oldest queued job above 10 min for 5 min), `JobFailureSpike` (failed share
   above 25 % over 15 min with at least 4 finished jobs), `LlmStructuredOutputFailures`
   (failure share above 20 % over 15 min with at least 5 calls). They are visible in the
   Prometheus alerts page; notification routing (Alertmanager) is Stage 8.

Alternatives: an OpenTelemetry Collector in front (deferred to Stage 8 for tail sampling and
fan-out; one more process now); Grafana Tempo, Loki and Grafana (rejected on memory and
operating surface for this stage); Prometheus scraping a `/metrics` endpoint on every service
(rejected: workers would each need an HTTP listener; the OTLP receiver keeps one path);
`prometheus-client` directly (rejected: a second metrics API beside OTel).

Amendment (2026-12-06, CI drift): the run's trace context was written with a plain
`UPDATE app.ingestion_run`, which the ingestion role may not do (Stage 1 gives it writes only
through functions). The permission error was retried as a transient database failure, so a
historical export stayed `fetching` forever; the integration run found it once CI reached
that scenario again. Migration 0023 adds `app.set_run_trace(uuid, text)`, a security-definer
function that fills `trace_context` once and nothing else, and the repository calls it.

## ADR-0091 - Admin API and screens: accounts, usage, ingestion runs

Status: accepted under the owner's authority (ADR-0039), 2026-10-16.

Context: the build prompt asks for admin screens for usage and ingestion runs; PRD §15.2 gives
administrators users, roles, quotas and operational controls; PRD §9 (v2 note) says the admin
area is React over the same API with no Django admin.

Decision: `/v1/admin/*` routes behind `require_role("administrator")`: `GET /accounts`
(search, role, last seen, 7- and 30-day usage), `PATCH /accounts/{id}` (role, disabled flag,
quota overrides validated against the policy schema; last-administrator guard; every change
written to `app.audit_event` with actor, target, before and after), `GET /usage` (daily
series per route class, LLM tokens and jobs for a window, totals), `GET /ingestion/runs`
(environment, status, timing, chunk and profile counts, quarantined slots, admitted-by job)
and `GET /ingestion/runs/{id}` (chunks, attempts, events). Web routes `/admin/usage` and
`/admin/ingestion` under the existing `Layout`, listed in the navigation for administrators
only; a researcher opening them sees a 403 page. No operational controls beyond role and
quota editing in this stage (retry and cancel of ingestion runs remain CLI operations).

Amendment (2026-10-18): the application login receives `SELECT` on `app.ingestion_run`,
`app.ingestion_chunk`, `app.ingestion_event` and `app.ingestion_input` (migration 0022), the
only exception to Stage 1's withholding; writes stay with the ingestion pool.

Alternatives: a separate admin application (rejected: PRD §9); embedding Grafana for usage
(rejected: role model and memory); write controls on ingestion runs in the UI (deferred to a
Stage 8 runbook follow-up).

## ADR-0092 - Sign-in on FloatChat's own page, straight to Google

Status: accepted under the owner's authority (ADR-0039), 2026-12-06.

Context: the owner does not want users to see the provider's hosted login page, which does not
carry FloatChat's look, and wants Google sign-in. ADR-0087 keeps the API validating the
provider's RS256 access tokens for the registered audience; a browser app cannot hold the
client secret Google's own token endpoint requires.

Decision: Auth0 stays the issuer and Google is enabled as an Auth0 social connection. A new
optional setting `OIDC_CONNECTION` (for example `google-oauth2`) is returned by
`GET /v1/auth/config` as `connection`; the web app sends it on the authorize request as Auth0's
`connection` parameter, which skips Auth0's page and opens Google's account chooser. The login
page is FloatChat's own: the dashboard's three.js ocean (`OceanCanvas.tsx`, shared with the
hero) behind an opaque card with a "Continue with Google" button in Google's branding. Unset,
the page keeps its plain "Sign in" button and the provider's page (Dex in dev and CI).
Bootstrap administrators still match by verified email; Google marks Gmail addresses verified.
The scene (shared with the dashboard hero) now adapts to the device: multisampling only below
1.5x pixel density, and the resolution steps down by 0.25 after two one-second windows slower
than ~45 fps, to a floor of 0.75x, never climbing back within a visit; the size is read by the
ResizeObserver instead of on every frame. Measured on a CPU renderer (no GPU on the build host)
at 1440x900: 2x density 8.7 to 41.5 fps, 1x 18.5 to 25 fps; a 390x844 3x phone 28.8 to 50.5 fps.

Alternatives: Google as the issuer directly (rejected: needs the client secret in the browser
or a token-exchange backend, and Google access tokens are not JWTs for our audience); an
embedded username and password form (rejected: Auth0 discourages cross-origin authentication
and it brings password handling back into the app); branding Auth0's hosted page only (kept as
the fallback for the error pages Auth0 still shows).

