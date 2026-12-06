# Method, data and evidence

## Data access and granularity

The original Olist ZIP and nine CSVs are read-only source material. Preparation validates exact schemas, source fingerprints, archive membership and every projected cell. Customer receives customers/reviews and an order/customer bridge; Logistics receives orders/timing, geolocation and shipping deadlines; Commercial receives items/products/sellers/payments/translations. Full receives byte-identical copies of all nine CSVs. config/olist-views.json is the column allowlist. No source cleaning, imputation or outcome recoding is hidden in these views.

Orders, customers, sellers and products have their own keys. Items and payments can have many rows per order; reviews can repeat per order and geolocation can repeat per postal prefix. Joining these without checking grain can multiply observations. Review text/timestamps/categories can be missing. Agents must inspect relevant quality, record exclusions, preserve IDs as strings and print before/after counts with reasons.

## Execution and communication

Every Python action uses a fresh non-root Docker worker, read-only data/evidence, no network, limited memory/CPU/processes, disposable scratch and a private export directory. The controller supplies only role-visible metadata. Tools are Python, pandas and numpy. The local model chooses actions; no predetermined analytical script supplies its findings.

Actors may release features.csv with one available order_id per row and up to twelve derived features. Key, shape, link and size checks control transport, not analytical truth. The configured accepted ceiling is 32 MiB/200,000 rows, supporting whole-data order-level releases; per-worker-file size is capped at 64 MiB. Outcomes with repeated records need suitable counts/sufficient statistics or an explicit weighting change. Source code, stdout, definitions and hashes accompany releases.

Initial features remain private until findings freeze. A routes them through the Supervisor, which can explicitly relay evidence with questions. B/C share directly, investigate challenges and use an analyst editor plus peer review for a shared synthesis. The editor is an existing analyst, not an extra Supervisor. D has full data and no collaboration. The Supervisor/Auditor have no complete raw data mount. C freezes the preliminary report, runs audit, records responses and produces a separately reviewed final synthesis. Disagreement remains visible.

## Workflow and logs

Explore, Clean, Engineer, Analyse, Communicate/Synthesise, Verify, Revise and Report are explicit stages. Each action states a stage, rationale, evidence, assumptions, uncertainty and observation. Reports explain performed, unnecessary or blocked stages; the system records observed and unvisited stages without forcing a repetitive worksheet. Corrections identify the original event, problem, revealing evidence, attempted change, reason, claimed outcome and uncertainty. If an unchecked numerical draft is submitted with sufficient budget, the controller schedules one Python verification opportunity before finalising. Agent-requested checks and checks recorded in cited source phases are recognised. This is workflow evidence, not correctness: repeated flawed methods can still fail. An absent/failed check produces a visible warning rather than a rejection quota. A missing-outcome conclusion needs no pointless calculation.

System events preserve actual prompts, visible replies, generated code, stdout/stderr, process status, timeouts, resource use and revisions separately from agent-authored explanations. No private model reasoning is claimed. Hash seals are tamper-evident local records, not external immutable storage. Versions of assertions remain traceable. Recognised printed errors are excluded from eligible support; numerical excerpt checks flag mismatches. These checks are incomplete and do not establish meaning, representativeness or causation.

Replay uses the original script and originating data/evidence permissions. It establishes repeatability only. The Auditor can implement another check using released evidence, and its criticisms are themselves reviewed. Model and image digests, provider version, source fingerprints, actual configured limits and condition order accompany each run. Fixed seeds do not guarantee identical outputs on another platform.

## Resources and limits

The common model is local Qwen3 8B with temperature 0.2 and seed 42. The maintained configuration uses non-thinking mode, context 16,384 and prediction ceiling 3,000; actual outputs, completion status and failures must be inspected. Initial analysts have ten calls; discussion three, responses four, synthesis three, draft reviews one and Auditor five. Maximum totals are A=48, B=59, C=84 and D=10; actual totals may be lower. Unequal totals are a design limitation. Smaller data do not proportionally reduce model-generation time. The controller environment is Python 3.14.6; Docker dependencies are pinned.

## Evidence and comparison

artifacts/validation-summary.json is the readable engineering assessment. artifacts/validation-evidence.zip stores actual frozen synthetic inputs, prompts/replies, scripts/outputs, decisions and seals. Expanded local results are excluded from Git to keep the repository navigable. src/archive.py checks the export manifest and original seals without running a model. Synthetic tests do not establish scientific performance or become Olist findings.

Benchmark and main results are not yet produced. The final analysis will compare each scenario with the same-question researcher/Codex reference and discuss the research question. mistakes.md will document actual technical errors, detection evidence, causes and correction outcomes. Personal conceptual learning belongs in a separate reflection. A valid difference from the benchmark is not automatically an error.
