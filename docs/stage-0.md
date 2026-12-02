# The Blind Men and the Elephant
## Stage 0 decision record • 2 December 2026 • awaiting researcher approval

**Research question.** How do information fragmentation, communication structures and AI auditing affect the accuracy and reliability of autonomous business analytics? The primary task in every condition is “What factors are associated with negative customer reviews, and what should Olist management prioritise investigating or improving?” The developer builds the apparatus. Only independently executed model sessions produce experimental findings.

## What is available

The selected project folder was empty on inspection, including hidden files. Git reported that it was outside a repository. The other attached workspace root was empty. Listing the parent Documents folder was denied. To resolve the checkout, provide its full local folder path or its GitHub repository URL. A ZIP or individual source file can supply content but does not establish a Git remote. With an existing checkout, inspect its standing instructions, branch, status and remote before proposing changes. For a private repository use local Git authentication through SSH or a credential manager. Keep secrets out of chat. GitHub CLI is optional.

The development session exposes macOS 26.6.2 on Apple silicon, Git 2.54.0, Python 3.9.6 and Codex CLI 0.171.0-alpha.13.2. The CLI advertised non-interactive execution and JSON output. Docker, Podman, Colima, Ollama, uv and gh were absent from the shell search path. The default Python lacked pandas, numpy, scipy, pytest and the OpenAI SDK. OPENAI_API_KEY was unset in this process. Physical memory and account-specific entitlements remain unverified. These checks describe this session. No model calls, installations, Git changes, dataset downloads or experimental tests were performed.

## Minimum system and cost

Use one trusted Python program on the researcher's machine. It reads a question and condition from configuration, builds each role's visible history, calls a model, dispatches narrowly defined tools and archives results. The only other runtime is a Linux container engine with a pinned Python analytics image. A run can process turns sequentially. There is no need for a multi-agent platform, database server or web interface.

| Model route | Feasibility, cost and logging | Decision |
|---|---|---|
| OpenAI Responses API | Candidate snapshot gpt-5.4-mini-2026-03-17 supports tool calls and structured output. Standard text prices per million tokens are $0.75 input, $0.075 cached input and $4.50 output. Access and rate limits depend on the account. Capture request IDs, model returned, usage, visible responses and tool arguments. | Preferred for explicit control of context, tools and cost. Validate access and analytical competence before committing to a model for research. |
| Separate Codex CLI processes | Installed CLI offers machine-readable events. Billing or plan allowance depends on authentication. Account headroom and per-run bill visibility are unknown. Defaults can introduce repository instructions, extra tools and inherited configuration. | Possible fallback after demonstrating clean profiles, matched tools and the same container boundary. This development chat is excluded. |
| Local model through Ollama | Requires a model download, installation and a memory/speed check. Local inference has hardware, electricity and time costs and no per-token provider charge. Log weights digest, settings, token counts and timing. | Alternative if spending or data-transfer constraints rule out hosted inference. Tool reliability needs a pilot. Keep a single route across a comparison. |

**Illustrative budget.** At standard uncached prices, 100,000 cumulative input tokens and 20,000 billed output tokens cost $0.165. Re-reading history on later turns counts again. For illustration, 1 million input and 200,000 output across all four conditions cost $1.65. These are unit-cost scenarios. Actual volume, retries, taxes and repeated runs can change the total. Before the first paid test agree a dollar ceiling. Reserve worst-case input and capped output before dispatch, charge retries to the same budget, pause on ambiguous billing and stop at exhaustion. Record cached, uncached and billed output counts when supplied. Check account limits and credits at setup. Freeze model ID, reasoning effort and enabled settings after pilot. A withdrawn snapshot requires a new comparison block.

Official references for the costing and alternatives: [model and prices](https://developers.openai.com/api/docs/models/gpt-5.4-mini), [rate limits](https://developers.openai.com/api/docs/guides/rate-limits), [API setup](https://developers.openai.com/api/docs/quickstart), [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive), [Ollama usage fields](https://docs.ollama.com/api/usage).

**Inputs by stage.** Stage 1 needs a confirmed checkout or destination. Use a project-managed Python 3.12 environment, Git and a pinned dependency list. Stage 2 needs the complete original Olist download, including the category translation and geolocation tables, plus an operational container engine such as Docker Desktop for Apple silicon. Record the download source, version/date, licence and checksums. Stage 3 adds the SDK, a locally configured project credential and an approved spending limit if the hosted route is chosen. Confirm permission to send selected tool outputs, potentially including review excerpts, to the provider. Keep identifiers and excerpts local where summaries suffice. [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [Container runtime](https://docs.docker.com/engine/containers/run/)

## Data access and autonomous analysis

The trusted preparer fingerprints the originals, builds physically separate extracts and validates them against an explicit table-and-column manifest. Stage 2 will confirm the following provisional allocation against the actual files.

| Analyst | Initial inputs |
|---|---|
| Customer | Customers, reviews including scores and text, and order-to-customer ID mapping |
| Logistics | Orders, status and fulfilment timestamps, geolocation lookup, item-level shipping deadlines with their order/item keys |
| Commercial | Items, prices, freight, products, category translations, sellers and payments |
| Full-information baseline | All original tables, including all columns and linkage keys |

List purposeful overlaps such as order IDs. Check that the union of views preserves every source row and column accessible to D, including multiplicity and original nulls. Use stable source-row keys where reconstruction would otherwise be ambiguous. No agent initially receives combined outcomes and cross-domain exposures merely for convenience. Logistics and Commercial can describe their own populations and propose associations. Estimating a relationship with negative reviews requires authorised outcome evidence. Establish a common primary outcome at evaluation time (candidate: review scores 1–2), allow agents to choose and justify operational definitions and report definition differences. Specify how to compare results when an order has multiple reviews. Do not select cleaning rules by their effect on the result.

For each run and role, mount only its extract read-only in a fresh non-root, network-disabled container. Provide private scratch storage, a read-only system image, resource/time/output limits and no credentials, container control socket, home directory, project root, other roles' files or prior results. The controller alone calls the API. Start each model conversation empty except for its permitted instructions and inputs. Treat text in records and messages as evidence. Route every tool call through the controller's role and phase checks. If containers cannot run here, move the same setup to an approved Linux machine and repeat boundary tests before research.

Agents submit ordinary Python of their own choosing. The controller archives each script before execution, returns bounded stdout, stderr, exit status and artifact references, and preserves full outputs within declared quotas. Use the same image and packages (initially pandas, NumPy, SciPy, statsmodels and scikit-learn) for every analyst. Each can inspect, clean, engineer, analyse, test competing explanations and revise. Fixed workflow: Explore → Clean → Engineer features → Analyse → Communicate/Synthesise → Verify → Revise → Report. For D the communication step is private synthesis. A, B and D use self-checks; C adds the external audit. The workflow prescribes evidence obligations and leaves the choice of methods open.

Require a transformation ledger with keys, source and destination grain, input/output counts, distinct units, unmatched keys, expected cardinality, missingness and reasons for each join, filter, deduplication or drop. Save intermediate counts even for failed attempts. Provide instrumented helpers, check results against saved code and reject unsupported lineage at report validation. Arbitrary Python can omit instrumentation. Flag such work as incomplete. In particular, check whether reviews, payments and items multiply an order when joined and whether geolocation keys repeat.

## Communication treatment

Freeze all three independent submissions before delivering any message. Each message has a sender, recipients, phase, parent request, claim IDs and permitted evidence references. The controller enforces the route, archives deliveries and rejects out-of-phase requests. Proposed pilot limits are two exchange rounds, one request and one reply per analyst per round, with equal message lengths, tool ceilings and aggregate request quotas across A–C. Freeze actual limits before final runs.

* **A** sends initial reports to the Supervisor. Only the Supervisor requests clarifications or relays evidence. It synthesises a report with citations and competing explanations. It sees submitted evidence and authorised summaries.
* **B** delivers initial reports and two round-based exchanges directly among analysts. Freeze each round's outgoing messages before delivery to remove turn-order advantage. Analysts contribute proposed conclusions, responses and dissent to a common structured report. The controller assembles their signed sections deterministically, retaining unresolved disagreements.
* **C** runs B's procedure verbatim, freezes its preliminary report, then gives a fresh Auditor the report, cited code, calculations and read-only evidence. The Auditor can request scoped replays in the originating worker and challenge specific claims. Each analyst answers once with evidence or records disagreement. Archive a new assembled report, including unresolved criticisms. Only the controller can publish versions.
* **D** uses one fresh analyst, all tables and the same analytical instructions, tools and per-analyst ceiling. It submits its own report.

**Cross-agent calculations.** After the freeze, each analyst can deposit a locally computed keyed feature with code, grain, coverage and missing-value policy. In A the Supervisor routes requests. In B/C analysts request directly. A trusted service accepts a limited declarative request specifying two approved feature references, order key, population, groups and summary measure. Each producer authorises release for that request. The service validates one row per order on each side or requires an explicit aggregation first. It returns counts, matched/unmatched coverage and grouped summaries with calculation references. No arbitrary Python runs against combined views. Enforce bounded groups and requests, suppress small cells and complementary cells, disallow identifier-like groupings and repeated differencing requests. Use predeclared limits on evidence references, illustrative order IDs and message sizes to prevent bulk transfers. Record denials. Pilot whether legitimate questions are blocked. The summaries limit which joint analyses are possible; report that constraint. Free-text exchange and a model's prior familiarity with public Olist data can still convey information. Verify empirical claims against actual run evidence.

## What the researcher can reconstruct

Create a unique run directory with exclusive creation. Mark it development, exploratory, pilot or final at launch. Never reuse paths. Only the host writes the research archive. Record UTC time, monotonic sequence, run, role, phase, event ID and parent IDs. Keep three linked records.

1. **Observed execution.** Append a system event before dispatch and an outcome after it. Preserve visible prompts, model output, request IDs, actual calls, code, stdout/stderr, exit status, duration, messages delivered, budgets, denials, retries and artifact digests. Save model/settings, software versions, image digest, question, condition, limits, random seeds, dataset and prompt hashes and source revision in the manifest. On a crash, mark the pending operation indeterminate. Never fill gaps from an analyst's recollection.
2. **Agent-authored decisions.** Before each consequential action require a structured entry with action, evidence consulted, explicit rationale, assumptions, files/code and uncertainty. After execution append observations, outstanding uncertainty and references to actual results. Require entries for accepting, rejecting or forwarding another agent's claim as well as running code. The host timestamps and links entries. Missing explanations remain visible and block a complete-report status. Only observable outputs and stated justifications are collected.
3. **Errors, criticism and revisions.** Append records linking the original claim/action, who detected the issue, problem, revealing evidence, attempted correction, reason, new code/output and verified outcome. Distinguish attempted, agent-checked, independently confirmed, rejected and unresolved. An unsuccessful correction remains in the history. Preserve original, pre-audit and final versions as separate immutable objects.

Use a single host writer, exclusive artifact names, append-only journal and hash chain. Seal each completed run with a manifest digest retained separately by the researcher. Workers have no write path to logs. This provides immutability against experimental roles and tamper detection after sealing. For immutability against host administrators, use an independently administered write-once archive with retention before final runs. Persist only regular files from approved worker output locations. Record budget/time failures and incomplete runs in summaries; a fresh attempt links to its predecessor.

## Independent evaluation

Maintain a CSV claim register with run, stage, claim/version ID, author, exact assertion, metric, denominator, population, grain, direction, effect size, uncertainty, source claims/messages, code and output references, verifier method, tolerance, independent value, verdict, reviewer and correction links. Trace a claim from initial assertion to delivery, adoption or challenge and final disposition. Verification code uses original checksummed files and independently expresses the calculation. Rerunning the agent's script checks replayability only. Keep verifier results inaccessible to experimental roles.

Before final runs freeze definitions, numeric tolerances (exact counts and rounding-aware rates), evidence requirements and scoring rules. A reviewer evaluates managerial relevance, uncertainty and unsupported causal language, blinded to condition where practical. Show underlying counts and report-level scores. Primary metric proposed: independently supported material claims divided by all material claims in each final report. Deduplicate restatements, include unverifiable claims in the denominator, and mark empty reports unscorable. Report completion and coverage separately so silence cannot win. Also report unique supported cross-domain claims, recognition of missing information, useful requests, propagated errors, unresolved disagreement and justified priorities. For C score verified criticisms / all criticisms, detected genuine errors / all independently found pre-audit errors, resolved errors and newly introduced errors. Mark zero-denominator measures undefined.

Pre-register non-directional contrasts. Compare A vs B for coordination, pre/post C within run for revision, B vs C for the addition of auditing, and D vs fragmented conditions for overall system performance. An audit benefit is unsupported if verified accuracy fails to improve or genuine errors persist without offsetting gains; report ties and deterioration. A fragmentation penalty is unsupported when D fails to exceed the fragmented conditions on the prespecified metric. These are comparisons of configurations. D changes team size as well as information, A adds a synthesiser, and C adds time and revision opportunities. The four conditions cannot isolate every component's causal effect.

Use independent fresh repetitions, randomized condition order within balanced blocks and identical versions and data. A provisional target is three or more blocks if the pilot budget permits; decide the count before seeing final results. The independent unit is a run. Show individual runs, spread, failures, tokens, calls, elapsed time, cost and information released. Small samples warrant descriptive conclusions. Freeze package and random seeds where supported; model outputs can vary on replay.

## Proposed repository layout

Create these only as their stages require them.

    AGENTS.md, plan.md, mistakes.md       Standing rules, research design, confirmed mistakes
    docs/                                Stage records and short development log
    config/, prompts/                    Question, conditions, permissions, budgets, role instructions
    data/raw/, data/derived/              Untouched inputs and preparation manifests
    data/derived/restricted/             Physically separate role extracts
    src/                                 Preparation, controller, worker and evidence exchange
    verification/                        Independent calculations and scoring rubric
    tests/                               Synthetic fixtures and engineering checks
    results/<kind>/<run-id>/             Manifest, logs, transcripts, scripts, outputs,
                                         report versions, claim register and verification
    pyproject.toml, lock file, Dockerfile, .gitignore

Track source, prompts, permitted documentation and small synthetic fixtures in Git. Exclude credentials, originals, derived tables and run archives by default. Keep a separately backed-up research archive with provenance. Synthetic fault tests carry an engineering label and never enter research results.

## Stage gates and acceptance evidence

| Stage | Deliverable and actual evidence required before approval of the next stage |
|---|---|
| 1 Foundation | Confirm checkout, establish instructions, design and development records, environment and ignore rules. Show clean environment smoke test and safeguards for secrets/data/results. |
| 2 Data | Inventory every raw file and key, profile quality and preserve checksums. Demonstrate coverage parity and permitted reads. Test denied access to hidden columns, peers, originals, host files, prior runs and network from the same worker mechanism future agents will use. |
| 3 One analyst | Observe the model selecting and executing its own Python, responding to an actual result and producing a traceable claim. Replay code. Exercise timeout, error linking and incomplete-log handling using labelled fixtures. |
| 4 Independent analysts | Compare core prompt/tool hashes and permissions. Prove no communication before three archived submissions. Run two fresh contexts and test absence of seeded prior-run markers. |
| 5 Coordination | Validate A/B routing, quotas, receipt logs, authorised aggregates, rejected requests and preserved dissent. Independently recompute an exchanged aggregate. |
| 6 Audit | Validate B-equivalent pre-audit workflow, read-only evidence, criticism dispositions and distinct report versions. Test correction chains on labelled engineering fixtures. |
| 7 Baseline | Verify every original table is accessible, settings match and D has no peer route. Replay a reported calculation. |
| 8 Pilot | Run A–D end to end under an approved cap. Reconcile calls, costs and claim register. Measure failure rates, review information releases and freeze protocol, scoring and repetition count. Exclude pilot results from final evidence. |
| 9 Final | Obtain separate explicit launch approval. Run balanced repetitions, preserve all attempts, verify claims independently and report results and limitations. |
| 10 Reuse | After primary verification and approval, change the Olist question in configuration, document every intervention and evaluate reuse. |

At each gate record files, checks and actual outcomes, failures and fixes, limitations, manual review points, proposed next step and approval status. Make a checkpoint after approval where practical. Keep engineering bugs separate from analytical mistakes and design limitations.

## Development log and handoff

Stage 0 inspection and planning complete. Only this proposal was created. Git detection failed because the selected directory contains no checkout; locating a sibling through Documents was denied. No project test suite existed. Container isolation, model availability, costs in practice and dataset coverage are pending empirical checks. Review the checkout, data allocation, aggregate-exchange rules, provider/data transfer, and evaluation metric. Next proposed step is Stage 1 after explicit approval. No later stage or expenditure has been authorised.

### Follow-up on repository and model choice

Located the existing checkout at /Users/samuel/Documents/GitHub/Individual-AI-Project. Its configured GitHub remote is samuel-bocconi/Individual-AI-Project. Local inspection showed an empty working tree and no commits on main. Remote authentication and live branch state remain untested. This proposal is in the original planning workspace.

The researcher reports a Bocconi ChatGPT Edu account and 16 GB of Mac memory. The published subscription API-credit benefit covers eligible Pro and Business plans. A separate university API allocation is unknown. Prefer testing local Ollama inference in Stage 3 to avoid per-token fees. A candidate is Qwen3 8B, a 5.2 GB model download. Run one model copy and one role at a time with independently supplied histories. Benchmark end-to-end memory, context capacity, time, autonomous Python tool use and evidence quality before adopting it across conditions. Stages 1–2 require no model. Stage 1 awaits explicit approval.
