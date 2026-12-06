# The Blind Men and the Elephant
## Analysis

In the parable, each man touches a different part of an elephant. Each can describe something real, yet none sees enough to identify the whole animal. I wanted to apply that idea to a business decision. A customer’s rating tells Olist how an order was experienced. The delivery record tells Olist whether it kept its promise. Could AI analysts, each working with only some of these records, bring the pieces together well enough to advise management?

I chose two linked questions. The business question was which factors were associated with negative reviews and what Olist should investigate first. The experimental question was whether analysts could identify and substantiate those factors under different arrangements for sharing and checking evidence. I directed the research and reviewed its development. Codex was used for implementation and documentation. The experimental agents ran separately on a local Qwen3 8B model, with Python available for calculations.

### Who could see what?

The analysts shared core instructions and chose their own hypotheses and methods. Each Python action ran inside an isolated Docker container with read-only access to the analyst’s permitted files and authorised shared evidence. This prevented access to another role’s raw tables. Order identifiers allowed evidence about the same purchase to be linked across roles.

| Label | Role | Starting information or responsibility |
|---|---|---|
| Customer | Customer data analyst | Customer and review records, plus the order-to-customer link. Could identify negative ratings. |
| Logistics | Logistics data analyst | Order status, delivery dates and fulfilment records. Could identify late deliveries. |
| Commercial | Commercial data analyst | Items, products, sellers, prices, freight and payments. Could describe what was purchased. |
| Supervisor | Decision coordinator | Read submissions, requested clarification where needed and wrote a management recommendation. |
| Auditor | Evidence reviewer | Examined released evidence and calculations and could request corrections. |
| Full | Full-information analyst | Had access to all relevant tables in the selected dataset. |

| Scenario | Arrangement | Question it was designed to investigate |
|---|---|---|
| 'A' | Three analysts submitted separately to the Supervisor. | Could one coordinator recognise a gap and obtain evidence from the right analyst? |
| 'B' | The three analysts exchanged evidence directly and prepared a joint conclusion. | Could peers reconcile their different views? |
| 'C' | An Auditor reviewed the preliminary conclusion, followed by analyst revisions. | Would a further check detect and correct errors? |
| 'D' | Full investigated alone. | What could one analyst establish with all the data available? |



### First trial on the whole dataset

I first ran each scenario once on the entire original Olist dataset. The purpose was to see how the initial system behaved on a real investigation. Different agents even adopted different definitions of a negative review, which made their reported percentages difficult to compare.

| Scenario | What the original reports said | What the trial revealed |
|---|---|---|
| 'A' | The Supervisor reported 22.9% negative using scores of three or below and suggested analysing comments and products. | Its score threshold differed from the later sample definition. The figure was an agent-reported result; proposed explanations still needed testing. |
| 'B' | Customer reported 11.5% one-star reviews. Analysts disagreed over access to reviews and how to link customers to orders. | The team had a valid linkage through orders. Its final positions did not resolve the disagreement. |
| 'C' | A revision reported 14,575 negatives among 145,750 reviews and listed specific orders and keywords. | Source checks contradicted the denominator and identifiers. Auditing had allowed unsupported claims to survive. |
| 'D' | Full reported that it could not locate the review data. | It searched the wrong location despite having permission. File discovery prevented analysis. |

These observations led me to specify a common review threshold, make permitted filenames visible and introduce explicit requests for tables linked by order ID. We also preserved code and its actual output so that a later reviewer could check a claimed calculation. Because the method changed, the full-data trial is development evidence. [Original reports and run metadata](historical-full-data.json)

### Why create a benchmark on a 5% sample?

I wanted a reference answer against which each agent’s conclusions could be examined. We selected approximately **5% of the original dataset’s orders**, then conducted a separate, researcher-led Python analysis of the same business question. This was the benchmark. It was independent of the experimental agents: they received neither its calculations nor its findings. Codex was used for implementation and documentation. Independence here refers to separation from the experimental agents; the same development assistant helped prepare both the benchmark and its checks. A different but valid agent finding could still be verified directly against the source records.

We selected 4,972 of 99,441 orders using a fixed ranking of order IDs without looking at ratings. Every review, item and payment belonging to a selected order was retained. Sampling each table separately would have broken these relationships. Fixing the selection meant the benchmark and all four scenarios referred to exactly the same purchases.

The observation counted was a review. Some orders received multiple reviews and others received none, yielding 4,961 review records. An order with three items could otherwise appear three times in a join, so the benchmark first summarised items and payments per order. A review was classified as negative when its score was one or two stars. [Executed benchmark notebook](../benchmark/human_benchmark.ipynb)



### What the benchmark found

Of the 4,961 reviews, 740 were negative (14.92%). I examined both the likelihood of a negative rating in each group and the number of complaints the group contributed. Management needs both measures to decide where to investigate.

| Question and population | Result | Interpretation |
|---|---|---|
| Among delivered orders with usable dates, how often was a review negative when delivery missed the promised calendar date? | Late: 205/317 (64.67%). On time: 406/4,481 (9.06%). | The gap was 55.61 percentage points. Resampling orders together with their reviews gave a 95% interval of 50.57–61.04 points. |
| Does that difference persist when customers submitted their reviews on or after receiving the order? | Late: 20/87 (22.99%). On time: 404/4,465 (9.05%). | The gap narrowed to 13.94 points (95% interval 5.08–23.40). The restriction selects a different group, especially among late orders. Customers still waiting may be describing a different experience. |
| Where did most negative reviews occur, and what distinguished orders that arrived on time? | On-time deliveries accounted for 406/740 negatives (54.9%). Within on-time deliveries, 126/500 multi-item reviews (25.2%) were negative versus 280/3,981 single-item reviews (7.0%). | Missed promises merit attention, but a delivery-only investigation would overlook most complaints. Multi-item fulfilment provides a second group of cases to examine. |

I would investigate what Olist communicated to customers whose orders missed the promised date. For on-time multi-item orders, I would compare comments and fulfilment records for incomplete or split deliveries. These are possible mechanisms to test. The observed associations alone cannot predict how many complaints either intervention would prevent.

### How the sample comparison was run

Each restricted analyst first worked alone. Before any exchange, its initial report, code and calculation outputs were saved, and file hashes recorded so later changes could be detected. These saved records were the **sealed investigations**. Under the deadline I decided to reuse the same three initial investigations as the starting point for 'A', 'B' and 'C'. This kept the initial evidence identical across those branches, including any early mistakes. For 'C', the Auditor received exactly the material saved at the end of 'B'. Full began a fresh investigation in 'D'.

To limit local generation time, the maximum length of later model responses was reduced from 3,000 to 1,050 tokens. The model had to fit its report, citations and decision fields into that space. A response cut off mid-record could not be accepted. The next comparison therefore considers both what the agents said and whether they completed the intended work.



### What the agents concluded on the same sample

| Scenario and outcome | Agent findings or recommendations | Comparison with the benchmark |
|---|---|---|
| 'A' — Supervisor report submitted | Suggested product quality, delivery time, customer service and analysis of review sentiment. Said missing review data limited the investigation. | Delivery was a relevant lead, but no rates were calculated. Customer had the scores. The Supervisor ended after one call without asking for them. |
| 'B' — Peer positions saved. Joint editor failed. | Customer proposed delivery time, payments and demographics. Commercial described an access gap. Logistics successfully obtained reviews from Customer. | The shared table contained only the 740 negatives. It could show which complaints involved delays but lacked other ratings needed to compare negative-review rates. No measured association supported the recommendations. |
| 'C' — Analyst revisions saved. Auditor and final editor failed. | Customer claimed 139 negatives among 740 total reviews (18.73%). Commercial described relationships its failed code had not established. | The 139 were two-star reviews within the negative-only release. The benchmark counted 740 negatives among 4,961 reviews. No accepted audit checked the claim. |
| 'D' — Independent report submitted | Recommended investigating delivery and reported that 33.6% of complaints involved late delivery. Proposed further work on prices and demographics. | It divided 249 item-expanded rows by 740 reviews. Using one count per review and the agreed date definition gives 205/740 (27.7%). Even that share answers a different question from the late versus on-time risk comparison. |

[Original scenario reports, resource totals and comparison evidence](sample-comparison.md)

### What the experiment established

Fragmentation placed a practical limit on what any one specialist could conclude. The Customer analyst had ratings and Logistics had delivery dates. Together they had enough information to test the delivery association. The successful table transfer shows that communication was technically possible. Selecting only complaints before sharing made the question harder to answer: even a perfect join afterwards could not recover the missing comparison group from that table. What analysts choose to share matters as much as whether they can share it.

Giving one analyst all the tables removed the need to negotiate access, but left the analyst responsible for understanding what a row represented. Its recommendation happened to point towards delivery. Its calculation gave management an incorrect estimate of the size of the problem. Agreement on a recommendation was therefore a poor measure of analytical reliability in this case.

The effect of auditing remains unanswered. A truncated audit and an opportunity to revise without accepted criticism do not show whether a functioning Auditor would have helped. The shared starting reports, unequal call budgets and single observed case also limit comparisons between architectures. The experiment demonstrates where evidence was lost or misread in this workflow. A stronger test of relative performance would require completed audit and reporting stages under stable budgets, followed by repeated runs.
