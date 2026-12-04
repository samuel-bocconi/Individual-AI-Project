# Experiment method and evidence guide

## Scope and responsibility

The researcher originated the question and oversaw design, development and verification. Codex supported implementation, checking and report preparation. The experimental agents were separate local Qwen3 8B sessions through Ollama. This is an exploratory study, with one run per condition; it does not establish architectural superiority. The course brief's model/tool list was treated as guidance, as clarified by the researcher.

Question: what factors are associated with negative customer reviews, and what should Olist management prioritise investigating or improving? The study uses Olist exclusively. The original replication and secondary-question ambitions were reduced under deadline/resource constraints; secondary investigations, a general cross-agent computation service and an interface were deferred.

## Information and execution

Customer sees customers, reviews and an order/customer bridge. Logistics sees order status/timing, geolocation and shipping deadlines. Commercial sees sellers, products, prices, freight and payments. Full sees all nine CSVs. The fragments collectively preserve the full relevant source information. See [data-guide.md](data-guide.md) and config/olist-views.json for exact columns and grain.

Python runs in fresh non-root Docker workers with only the permitted data and authorised evidence mounted read-only. Workers have no network, no host/project or peer data access and disposable scratch space. The actual study launcher was probed, not just its nominal configuration. Scripts can use Python, pandas and numpy. Agents choose hypotheses, features and methods; the controller imposes workflow, permissions, communication and budgets.

The analysts share a core prompt, model settings and initial call ceiling. Initial contexts are fresh. Later phases use fresh contexts with authorised prior evidence packets. Source, prompts, model/image digests, configuration and source-data fingerprints are saved with the study. A seed is fixed where supported; identical seeds do not guarantee identical model outputs across environments.

## Conditions and communication

| Condition | Protocol |
|---|---|
| A | Three independent analysts, frozen initial findings, Supervisor synthesis. One clarification opportunity per analyst is allowed; none was requested in the measured run. Analysts do not communicate directly. |
| B | Three independent analysts, frozen findings, bounded direct evidence exchange with challenge/reply, then individual final positions assembled into a joint report. Disagreement is retained. |
| C | B's process, frozen preliminary conclusion, independent Auditor review with an actual origin-scoped replay, then one analyst correction opportunity and a separate final report. |
| D | One analyst with all nine source tables and the same core analytical instructions, without collaboration or audit. |

The initial analyst ceiling is six model calls; exchange phases use one and reply/correction phases two. The Auditor has three calls. Submitted evidence packets are bounded at 14,000 characters; authorised scripts and stdout remain available as evidence. There is no unrestricted full-data joining service for fragmented analysts. An analyst without review scores cannot directly calculate a review association until appropriate evidence is communicated. Total resources and revision opportunities differ across conditions and are reported, rather than claimed equivalent.

## Recorded study

The measured archive is results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/. Seeded condition order: C, B, D, A. It contains ten independent initial contexts, 27 phases, 83 model calls and 56 Python executions, including one Auditor replay. Eleven Python executions ended nonzero or hit a limit. Caught-and-printed errors require semantic review separately from process exit status. Resource totals are in submission/course-submission/resource-usage.json.

| Record | Purpose |
|---|---|
| protocol.json, source/, manifests and seals | Frozen configuration, implementation and integrity evidence |
| A/ through D/, step requests/responses, scripts and stdout/stderr | Actual autonomous actions and their results |
| events.jsonl and decision records | Separate system-observed actions and agent-stated explanations; no private reasoning is claimed |
| initial-freeze.json, communications.jsonl and C/pre-audit.md | Preserve initial findings, actual information exchange and the preliminary audited conclusion |
| verification/ | Independent original-data calculations, claim adjudications, sanity checks and review seals |
| submission/course-submission/claim-register.csv | Reviewed assertions, supporting artifacts, reference calculations, status and revision links |

Corrected findings do not replace original experimental evidence. System records are append-only during execution and sealed with hashes; these are tamper-evident local records, not an external immutable storage service. Archived historical source snapshots remain unchanged even where they reference former development documents.

## Verification and limitations

Checks use original CSVs, separately implemented calculations and exact executed outputs. Verification includes apparently correct claims, not just detected errors. The review was Codex-assisted and unblinded; neither the Auditor, baseline nor developer review is ground truth. The claim register includes versions and repeated assertions, so its 51 rows are not independent samples or an error tally.

The verified business comparisons use review-record weighting, item totals aggregated within order, visible usable denominators, alternative review thresholds and separate calendar/timestamp delivery definitions. They are descriptive and observational. Verified researcher-side findings are distinguished from agent discoveries.

Development and synthetic runs remain in results/development/; an earlier incomplete study attempt is also retained under results/exploratory-submission/. They are excluded from research comparisons. The concise development log identifies the principal checks and fixes. Reports describe failures honestly, including D's discovery failure and the Auditor's incorrect interpretation. Future changes require fresh versioned runs before any improvement claim.

The frozen completed study and supporting preparation/report facts are eligible for Git tracking. Most development runs remain local and are included in the evidence ZIP; see README.md for the distinction.
