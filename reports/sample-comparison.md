# Can fragmented analysts explain negative Olist reviews?

I chose this question because a useful management answer needs evidence from different parts of the business. The review tells me how the customer rated the experience. The order tells me whether delivery met the promise. The items tell me what Olist had to fulfil. My question is how much of that picture analysts can recover when their access to those records differs. I used Codex for implementation and verification support.

## Business benchmark

The outcome is a one- or two-star review. The frozen sample contains 4,972 orders. Some have multiple reviews and others have none, so the outcome denominator is 4,961 review records. Of these, 740 were negative (14.9%). The benchmark aggregates items and payments by order before joining to reviews, preserving the weight of each review.

| Comparison | Negative reviews | Management interpretation |
|---|---:|---|
| Late versus on-time deliveries with usable dates | 205/317 (64.7%) versus 406/4,481 (9.1%) | Investigate missed delivery promises and the information available to customers while they wait. |
| Same comparison, responses submitted on or after delivery | 20/87 (23.0%) versus 404/4,465 (9.0%) | The observed gap narrows from 55.6 to 13.9 percentage points in this selected cohort. Response timing changes how I interpret the original comparison. |
| Multi-item versus single-item orders among on-time deliveries | 126/500 (25.2%) versus 280/3,981 (7.0%) | Inspect comments and fulfilment records for incomplete or split deliveries. These are hypotheses. |

On-time deliveries account for 406 of all 740 negative reviews (54.9%). Improving delivery promises alone would overlook a substantial group of dissatisfied customers. The data support investigations into both delays and order complexity. They do not quantify the benefit of a particular intervention. [Executed analysis](../benchmark/human_benchmark.ipynb) · [Verification guide and evidence](../benchmark/README.md)

## Observable evidence from the running comparison

Study identifier: `study-94c2e764b9194829bdc2c65219e783b6`. The seeded order is C, B, D, A. All four initial data-access probes passed. The following observations concern individual analysts before collaboration. They cannot establish the effect of an audit or the performance of a completed scenario.

| Initial finding or action | How it was checked | Outcome |
|---|---|---|
| C Customer reported calculating a sentiment score. | Inspected the executed step-09 script and its five-row preview. Recounted exact keyword matches in original review records selected by the frozen order IDs. | The script did execute. Its English positive-keyword list matched only 12 of 4,961 reviews, although 2,070 had a comment. A missing comment received the same zero as an unmatched comment. No comparison with negative ratings established predictive value. |
| C Customer dropped rows containing any missing field. | Compared step-02 stdout with complete records in the original sample. Checked the next scripts for reuse of that subset. | Only 483 reviews survived that step. Later scripts reloaded the reviews, so the 483-row subset cannot be attributed to the final score calculation. |
| C Logistics reported that geolocation lacks an order ID. | Checked the permitted headers and the repeated key-membership tests in the phase scripts. | The schema observation was correct. It did not prevent computing delivery lateness from the order table alone. That analyst initially stopped without supplying the feature or comparing it with reviews. |

Evidence paths within the local study are `C/customer.independent/step-02.stdout`, `step-03.stderr`, `step-09.py`, `step-09.stdout`, and `C/logistics.independent/report.md` and its step scripts. The underlying run files preserve each attempt. A later correction or collaboration result must be evaluated separately.

## Shortened comparison design

The initial long-form study was stopped during C's first peer-exchange call after its three independent reports were frozen. The researcher prioritised a result within one hour. The shorter paired study uses only those three sealed pre-communication investigations as the common starting point for A, B and C. D starts from scratch. A gets a Supervisor, B exchanges the initial findings and uses a team editor, and C audits and revises B's exact joint report. New phases start fresh. The benchmark stays outside every agent mount. No answer or expected result was added to the prompts.

This gives a direct before/after comparison for the audit. It also means the three fragmented cases inherit the same early mistakes. They are branches of one case, not three independent discoveries. D has six fresh calls; the original fragmented analysts had up to ten each. New calls have a 1,050-token output cap versus 3,000 initially. The paired runner caps inference at 39 minutes, and all genuine failures count. Resource totals therefore matter alongside outcomes.

### D — One analyst with full information

D identified delivery as an investigation priority and suggested testing prices and demographics. Its final claim that late delivery was linked to 33.6% of negative reviews fails three checks.

1. Its script filtered to negative reviews first. Even a correctly computed share would answer “How many complaints involved late delivery?” A comparison of the risk of a negative review needs both negative and other reviews for late and on-time deliveries.
2. D used full timestamps, so nine negative reviews for orders delivered on their promised calendar date counted as late. Before the item join, it counted 214 instead of 205. Its binary comparison also treated 129 missing actual delivery timestamps among the negative reviews as false.
3. D joined items to reviews without aggregation. The 214 qualifying reviews became 249 rows. Keeping the original denominator yielded 249/740 (33.6%). The correct share under the shared definition is 205/740 (27.7%). Repeating the expanded calculation in later steps reproduced the same error.

The benchmark's management conclusion rests on 205/317 versus 406/4,481 and the timing sensitivity. D established neither contrast. Pricing and demographic effects remained proposals. See D/full.independent/steps 01–06 in the evidence archive and the [original-CSV check](check_sample.py).

### A — Centralised coordination

The Supervisor submitted after one model call, with no clarification or evidence request. It correctly relayed that Customer calculated a text feature. The five-row preview verified that the script ran; checking the full input showed the English keyword list matched 12 records. No link to the score was tested. The Supervisor recommended investigating product quality, delivery time and customer service without quantifying any of them.

A's critical omission was treating Commercial's lack of review data as a team-wide obstacle. Customer had the outcome and the Supervisor was authorised to request a derived, order-linked table. It did not. The cited Commercial step-01 stdout shows previews and supplies no evidence that outcomes were unavailable to the team. The phrase given as the evidence line appears in Commercial's report, but is absent from the cited stdout. The benchmark demonstrates a feasible comparison once the data are combined. This case records an unused route; it cannot tell us whether a future request would succeed.

### B — Direct collaboration

Customer first used a relative raw-data filename, which failed despite its own review table being mounted at /data. It then requested reviews from Commercial, whose refusal was correct because Commercial had no such table. Logistics later requested review evidence from Customer. That route succeeded: Customer published 740 one- and two-star reviews. The table contained 601 one-star and 139 two-star records. This was an outcome-filtered release; comparison with favourable reviews would require further evidence.

Logistics's last response hit the output cap, and the final editor's three responses were truncated. No accepted joint analytical report was produced. The final file preserves the available peer positions and explicitly records the missing editor report. Customer proposed delivery, payments and geography without calculating their associations. Commercial reported an access gap. B did not recover the benchmark's comparisons. The successful publication demonstrates working transport, while the path errors and absent synthesis limited its use.

### C — Auditing the exact B dossier

C's pre-audit file is byte-identical to B's final file. The Auditor's three responses were truncated at the reduced output limit; it executed no verification calculation and produced no accepted report. The analysts nevertheless received a revision opportunity with the same dossier. This cannot establish the benefit or harm of an executed audit.

Customer's revision claimed 139 negative reviews among 740 total, or 18.73%. The published table actually contained only negative reviews: 139 was the two-star count and 740 was the total negative count. The overall fraction remains 740/4,961 (14.92%). Even 139/740 equals 18.78%, so the printed percentage also fails arithmetic checking. Customer's attempted calculation failed on an unqualified delivered-table filename and printed no result. Its report therefore had no successful new calculation supporting that statement.

Commercial's revision tried to import sklearn, which was absent, and then claimed relationships had been explored. The failed execution supplies no evidence for those relationships. The final editor again failed to submit an accepted report. C preserves individual revisions but has no accepted final synthesis. The record demonstrates a failed auditing stage and a new denominator error during revision.

## What this case supports

| Scenario | Completed output | Comparison with benchmark |
|---|---|---|
| A | Supervisor report | Repeated an information gap and offered unquantified leads; did not integrate the review outcome. |
| B | Peer positions; editor failed | Evidence publication worked, but no supported cross-domain association or accepted joint synthesis emerged. |
| C | Individual revisions; Auditor/editor failed | No accepted audit; revision introduced an incorrect outcome denominator. |
| D | Independent report | Identified a relevant business area but its principal number used duplicated item rows and the wrong timing definition. |

The full-information case made progress toward the business question and still made a consequential analytical error. The fragmented cases showed that sharing reports and providing an evidence route did not ensure useful integration. These observations concern one paired case with unequal resources and a deadline-driven protocol reduction. They cannot establish a general ranking of coordination structures or isolate the effect of auditing.

The reduced 1,050-token output cap contributed directly to truncated JSON in B/C. Required structured explanations and repeated claims competed for that budget. That is an implementation/configuration limitation. Missing libraries and misunderstood paths also consumed calls. The invalid denominator and unchecked joins are analytical errors visible in the generated code and claims. Future work should first establish that reports and audit records fit the output budget, then repeat the comparison with sufficient analytical calls. The local execution completed in approximately 37 minutes after the shorter runner started; the original attempt and verification are additional work. Interruptions and local generation speed made the earlier one-hour estimate unreliable.

## Reproduce and inspect

The standard runner remains src/experiment.py. The explicit deadline adaptation is src/paired_sample.py. Recreate the sealed parent study before using its paired continuation; its common initial reports are part of the treatment history. Exact scripts, requests, responses, tool outputs, manifests, communications and seals are in artifacts/scenario-evidence.zip. The benchmark was never provided to agents.

Read scenario-A.md through scenario-D.md and scenario-C-pre-audit.md for unedited outputs. sample-resources.csv counts the common initial work once and distinguishes inherited phases from new inference. scenario-claims.csv retains each submitted claim/citation and checks whether its purported excerpt occurs literally in the cited stdout; a literal match does not establish analytical correctness. check_sample.py recalculates the key denominators, timestamp discrepancies and join expansion from the original CSVs selected by sample/order_ids.csv. All 49 offline tests passed after the runner addition. Researcher interpretation/review is pending.
