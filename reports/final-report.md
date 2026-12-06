# The Blind Men and the Elephant
## Can AI reconstruct business insights from fragmented data?

*Submission draft for Samuel's review. Codex assisted the implementation, calculations, verification and drafting. The reflection below is a proposed account of the documented process and should be revised to reflect my own experience.*

## Research question and approach

I developed this project around the question of whether AI analysts can reconstruct a useful business picture when each sees only part of the evidence. I wanted to investigate how information fragmentation, communication and AI auditing affect the accuracy and reliability of autonomous business analytics.

The business question was what factors are associated with negative Olist customer reviews and what management should investigate first. I chose it because the relevant information is distributed across reviews, orders, delivery records and commercial tables. I directed the research question and reviewed the development stages, using Codex as an implementation and checking tool. The experimental agents ran separately through local Ollama using Qwen3 8B.

The comparison and benchmark used the **same frozen 5% order sample**, containing 4,972 orders, 4,961 reviews, 5,723 items and 5,162 payments. Orders were selected using a deterministic seed-42 hash ranking without examining their outcomes. All linked records were retained. Geolocation records were retained by relevant postal prefixes, so each table was not independently sampled at 5%. Earlier full-data work was development history and is excluded from this comparison's findings.

Three analyst roles received restricted views. Customer had customers and reviews, Logistics had order and delivery information, and Commercial had items, products, sellers and payments. Docker enforced these boundaries. Analysts could write and run Python, request authorised evidence and publish tables. Their prompts specified the workflow and evidence requirements while leaving analytical choices open. Original data remained untouched.

A used a Supervisor, B direct collaboration, C collaboration followed by auditing and revision, and D one full-information analyst. Local generation proved too slow for the available deadline. I prioritised completing an exploratory case, and Codex implemented a shorter paired continuation. A–C reused the same three sealed initial investigations. C received B's exact preliminary dossier. D began in a fresh context. Later responses had a reduced output limit of 1,050 tokens, compared with 3,000 initially.

This departure from the original design is consequential. Resources differed, the fragmented conditions shared their starting mistakes, and several reporting stages failed. The results describe one constrained case and cannot identify a general architecture ranking.

## Analysis

### Benchmark findings

I defined a negative review as one or two stars and preserved review records as the outcome observations. Items and payments were aggregated per order before joining to reviews, preventing multiple items from multiplying a review's contribution. The benchmark was prepared with Codex assistance and is fallible.

Overall, 740 of 4,961 reviews were negative, or 14.92%. Among delivered orders with usable timing, 205 of 317 late-order reviews were negative, compared with 406 of 4,481 on-time reviews. These rates were 64.67% and 9.06%, a difference of 55.61 percentage points. The order-cluster bootstrap 95% interval was 50.57–61.04 points.

I then considered whether customers had already received their orders when they responded. Restricting to responses on or after delivery reduced the rates to 20/87 (22.99%) and 404/4,465 (9.05%). The difference was 13.94 points, with an interval of 5.08–23.40. This restriction selects a different population. It shows why the larger retrospective difference needs careful interpretation.

On-time deliveries accounted for 406 of all 740 negative reviews, or 54.9%. Within on-time deliveries, multi-item orders had 126/500 negative reviews (25.2%), compared with 280/3,981 (7.0%) for single-item orders.

My management priorities would therefore be to investigate missed delivery promises and communications during delays, alongside negative experiences with on-time multi-item orders. Missing items, split deliveries or product mix are possible explanations to test through comments and fulfilment records. These descriptive comparisons do not estimate the effect of an operational intervention. [Executed notebook and tables](../benchmark/README.md)

### Scenario results against the benchmark

| Scenario | Observed outcome | Comparison with benchmark |
|---|---|---|
| A — Supervisor | Accepted report, no evidence request | Repeated a role-local information gap as an overall limitation. Offered delivery, quality and service as leads without calculating their associations. |
| B — Direct collaboration | Review-table publication succeeded; final editor failed | Analysts produced suggestions but no supported cross-domain comparison. The shared table contained only negative reviews. |
| C — Auditing | Auditor and final editor failed; individual revisions saved | No accepted audit was available. A revision incorrectly reported 139 negatives among 740 total reviews. |
| D — Full information | Accepted report | Identified delivery as relevant but reported 33.6% using item-expanded rows and a different timing definition. |

A's Supervisor could request Customer's review evidence but submitted after one call. B showed that transport could work when Logistics requested Customer evidence, yet the team did not integrate it into the benchmark's comparisons. C's Auditor produced truncated responses and executed no verification calculation. Consequently, the subsequent revisions cannot demonstrate the effect of a completed audit.

D made the most concrete business claim. Its 33.6% described 249 item-expanded rows divided by 740 reviews. Under the agreed calendar-date definition, 205/740 negative reviews involved late delivery, or 27.7%. D also failed to compare the negative-review rate between late and on-time deliveries.

Across the new phases there were 32 model calls, in addition to 30 common initial calls. The original interrupted exchange requested one further call without a recorded response. The extra revision opportunities and unequal budgets prevent treating outcomes as equally resourced independent trials. [Unedited outputs, detailed comparison and resource totals](sample-comparison.md)

## Verification

I treated verification as reconstructing a claim's evidence and calculation. Matching the benchmark was insufficient if an agent used a defensible different population. Code, stdout, stderr, publication profiles and original CSV recounts were examined with Codex assistance. The record distinguishes automated checks from researcher review.

| Error or limitation | How it was detected and checked | Correction and outcome |
|---|---|---|
| D's duplicated numerator | Compared its counts before and after the item join, then recomputed item multiplicities from source CSVs. | Researcher-side recount established 205/740. D repeated its expanded calculation and retained the error. |
| D's lateness definition | Compared full timestamps with calendar dates. | Nine promised-date deliveries had been classified as late. Missing dates also needed an unknown category. |
| C's denominator | Inspected the released table's score counts and original sample. | 139 was the two-star count within 740 negative reviews. The overall rate remained 740/4,961. The agent output remains unchanged. |
| Unsupported sentiment feature | Inspected the keyword script and recounted matches. | English positive keywords matched 12 records, while 2,070 had comments. Its validity was unestablished. |
| Report and audit failures | Inspected output-limit markers, malformed JSON and phase outcomes. | Preserved failures. No accepted audit or final synthesis was invented. |

Other failures included unavailable libraries, incorrect relative paths and a complete-case filter that temporarily retained only 483 reviews. Later scripts reloaded the data, so that early filter was not assumed to determine the final analysis population.

The infrastructure passed 49 offline tests. The supporting reference passed 892 numerical and sample-preservation checks, and the notebook passed 410 comparisons. Actual sample access probes passed for all four views. Hash verification checked the sealed execution archive. These checks cover engineering and specified calculations; they do not establish exhaustive analytical correctness. Both benchmark implementations were authored with the same Codex assistant, limiting independence. [Full technical error record](../mistakes.md) · [Original-data recounts](sample-checks.json)

## Reflection

My initial emphasis was on giving analysts complementary information and a way to communicate. The process showed me that communication has several prerequisites. An agent must recognise what it owns, identify who has the missing variable, ask for useful evidence and interpret the returned population correctly. A successful transfer can still leave the business question unanswered.

I also learned that making a workflow more explicit has costs. Requiring decisions, uncertainty and evidence links improved traceability, but long structured responses competed with the output budget. The shortened configuration caused truncated reports. That failure belongs in the account of the system's design, alongside the agents' analytical mistakes.

Verification changed how I interpret apparently convincing results. D's repeated calculation reproduced its error because the observation unit was already wrong. The benchmark's timing sensitivity also changed the magnitude substantially. I would now begin a numerical check by asking what each row represents, which observations were excluded and what was known at the time of the outcome.

The project leaves a more limited answer than I originally intended. Full information did not ensure accuracy, and the observed collaboration did not recover the available business picture. Auditing remains unresolved because its execution failed. If extending the project, I would first validate that the structured reports fit their output allowance, improve path and library usability, and then repeat all conditions under a stable design with adequate budgets. This would make it easier to distinguish model behaviour from constraints introduced by the implementation.
