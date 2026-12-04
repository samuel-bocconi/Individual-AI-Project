# The Blind Men and the Elephant

## Can AI agents reconstruct business insights from fragmented data?

20595 Business Analytics | Individual AI Project  
Analysis | 4 December 2026

## What I wanted to find out

I developed this project around the blind men and the elephant: could several AI analysts, each seeing part of a business dataset, put their findings together into a reliable account of the whole? My research question was how information fragmentation, communication and AI auditing affect the accuracy and reliability of autonomous business analysis.

I used the Olist Brazilian e-commerce dataset and gave every configuration the same business question: what factors are associated with negative customer reviews, and what should management prioritise investigating or improving?

I was the researcher and project owner. I set the question and experimental requirements, reviewed the proposed design, approved development stages and directed how the results should be checked. I used Codex as an implementation tool to build and test a dependable engineering base for my investigation, including access controls, execution records and verification scripts. The experimental agents ran separately through local Ollama using Qwen3 8B; Codex was not one of them. Codex also assisted with drafting this report.

I required comparable analyst instructions, genuine restrictions on data access, preserved initial findings and checks against the original data. I also requested prompt tests before extending the system, because an unreliable analytical setup could obscure the effects I wanted to investigate. Under deadline and resource constraints I approved a reduced exploratory study with one run per condition. I allowed every configuration to succeed or fail; I did not assume collaboration would be better.

My main conclusion is that this setup was unreliable at converting available evidence into supported business priorities. Communication sometimes corrected a number, but it also spread unsupported claims. The AI Auditor reproduced a calculation and still misunderstood what it meant. The separate original-data calculations I required, implemented with Codex assistance, identified a substantial association between delivery timing and negative reviews. I keep these researcher-side verified results separate from what the agents actually discovered.

## The data and my analytical choices

The original download contains nine relational tables. There are 99,441 orders and 99,224 review records, covering 98,673 orders. There are 768 orders without a review and 547 orders with multiple reviews.

For the researcher-side business analysis, a negative review was defined as a score of 1 or 2. That gives 14,575 negative review records, or 14.69% of the recorded reviews. I also checked alternative score thresholds. The agents were allowed to choose their own definitions, which became an important limitation when comparing their outputs.

I used a review record as the observation. Each review was linked to one order. For financial comparisons I first summed item prices and freight within an order, then linked that order total to the reviews. This avoids multiplying a review by every item and payment row. Orders with multiple reviews still receive more weight than orders with one review. My estimates therefore describe recorded review experience.

I retained the original files unchanged. I preserved missing delivery timestamps as an unknown group. My calculations do not estimate the satisfaction of customers who left no review.

## What the verified business analysis showed

### Delivery reliability is the clearest investigation priority

For delivery after the estimated calendar date, 4,000 of 6,410 linked review records were negative: 62.40%. For delivery on or before that date, 8,350 of 89,949 were negative: 9.28%.

This is a large descriptive difference. It gives management a reason to investigate delivery reliability, expectations and the circumstances around late orders. It does not isolate a causal effect. Distance, product mix, season, seller characteristics and order status could also affect both delivery and the customer experience.

I checked whether the result depended on the meaning of negative. The late group had a higher negative rate under all three score definitions.

| Review threshold | Delivered after estimated calendar date | Delivered on/before that date |
|---|---:|---:|
| Score 1 | 53.73% | 6.63% |
| Scores 1-2 | 62.40% | 9.28% |
| Scores 1-3 | 73.29% | 17.36% |

I also checked the delivery definition. Comparing exact timestamps produces a late-group negative rate of 54.02%. The direction remains the same, but the percentage changes because an estimated date stored at midnight can classify delivery later that same day as late. I would make this definition explicit before using it as a management KPI.

### Missing delivery information also deserves attention

Among 2,865 review records with unknown delivery timing, 2,225 were negative: 77.66%. I would investigate this group separately. It could include uncompleted orders or gaps in recording. I cannot classify these orders as late simply because a timestamp is missing.

This points to two related management tasks: investigate the operational experience around late or uncompleted orders, and check how order status and delivery dates are recorded. The next step would be to examine these cases by status and period before assigning responsibility.

### Other differences need more careful interpretation

I examined additional descriptive comparisons using the same score-1/2 definition. The table shows review-record-weighted means. The financial amounts are sums per order in the dataset's recorded price units.

| Measure | Negative reviews | Other reviews | Records, negative / other |
|---|---:|---:|---:|
| Purchase to delivery, days | 20.20 | 11.39 | 12,350 / 84,009 |
| Sum of item prices per order | 161.86 | 133.33 | 13,973 / 84,492 |
| Sum of freight per order | 27.42 | 22.04 | 13,973 / 84,492 |

Negative reviews were associated with longer delivery times and higher recorded order values and freight. These comparisons do not establish which characteristic independently matters. More expensive or complex orders may have different products, distances and fulfilment requirements.

The number of usable records differs by measure because some orders lack delivery timestamps or item records. I used the observed records for each comparison and kept those denominators visible. I would examine order composition and delivery circumstances together before recommending a commercial change.

These results were calculated by verification/study_reference.py. The exact tables are groups.csv and means.csv in the measured study's verification folder. The values used in this write-up are also saved in results/report-formatting/study-ce437b3a344140d4b98cd46589d38702/course-report-facts.json by src/format_course_reports.py.

## How I tested the analytical agents

I divided the data among three analysts. Customer received customers, reviews and an order/customer bridge. Logistics received order status, delivery information, geolocation and shipping deadlines. Commercial received products, sellers, prices, freight and payments. The fragments collectively preserved the complete information, and shared identifiers allowed findings to refer to the same orders.

The analysts used the same model, initial instructions, software and call limit. They chose their code and analytical methods. Python ran in containers that exposed only the permitted view and authorised submitted evidence. Fresh initial model contexts kept one condition's conclusions out of another.

| Condition | How it worked |
|---|---|
| A, centralised | Three analysts submitted initial findings to a Supervisor, which could ask for clarification and then synthesise a report. |
| B, direct exchange | The analysts shared findings, exchanged challenges and produced a joint report retaining their individual positions. |
| C, audited exchange | The same exchange process produced a preliminary report. An Auditor checked it, and the analysts had a correction opportunity. |
| D, full information | One analyst investigated all nine tables independently. |

I ran one exploratory instance of each condition in a seeded random order, C, B, D, A. I froze initial submissions before communication and kept C's pre-audit and post-audit reports separately. Later phases used fresh contexts supplied with authorised earlier evidence. The different configurations had different total resources, which I recorded.

## What happened in the experiment

| Condition | Main observation | What I can infer |
|---|---|---|
| A | The Supervisor reported 22.9% using scores 1-3 and requested no clarification. | The percentage was correct under its definition, but its recommendations did not establish factor associations. |
| B | An initial 15.8% one-star claim changed to the correct 11.5%. A false customer-linkage concern remained. | A correction occurred during exchange. A correct number could still be attached to the wrong citation. |
| C | The final Customer report retained a wrong 10% rate, unsupported keywords and nonexistent identifiers. The Auditor endorsed a zero-row claim. | The audit did not resolve the principal errors. A replay could give false reassurance about an invalid interpretation. |
| D | The analyst failed to identify the review file despite access to every table. | Full information was available, but a faulty discovery loop prevented useful analysis. |

A's 22.9%, B's 11.5% and C's claimed 10% concerned different definitions. I checked them against their actual score thresholds. A included score 3, B discussed score 1 alone, and C used scores 1-2.

B's initial score distribution showed 0.115133 for one-star reviews, but its report said 15.8%. Its later 11.5% claim matched the data. The Commercial Analyst repeated the correct value while citing an output that did not contain it. This showed me why numerical correctness and evidence traceability require separate checks.

C exposed a longer failure chain. A script printed the return status of a command as though it were a row count. The Auditor replayed the script and treated the zero as confirmation that the review data were empty. Independent parsing showed 99,224 review records. Later revisions did not remove the main unsupported claims. The separate verification record traces this case.

D's code searched for CSVs inside subdirectories of /data. The actual CSVs were directly in /data. I could therefore explain its failure without concluding that information fragmentation had helped the other agents.

## What I conclude

My experiment did not provide a clean estimate of the effect of communication architecture. There was one run per condition, the agents used different outcome definitions, and basic discovery and grounding failures affected the results. The bounded evidence exchange also lacked a general service for joining data across agents. These limitations matter.

What I can show is a set of actual behaviours. The agents generated and executed their own Python. They corrected one descriptive percentage, repeated unsupported assertions, confused local data permissions with global data absence, and failed to validate a reproduced calculation. None of their final reports established the delivery/dissatisfaction association through an executed cross-table analysis.

For Olist, my verified priority would be investigating delivery reliability and the cases with missing delivery information. The differences in prices and freight warrant further analysis alongside order composition. For autonomous analytics, the results expose weaknesses in both agent behaviour and the surrounding workflow: successful execution, available information and another agent's agreement did not ensure a supported conclusion. The accompanying reflection examines these mechanisms and the changes I would test next.

I have kept the source, decisions, messages, failures and report versions so this conclusion can be checked. Repeated trials, a common outcome definition, explicit permission explanations and a dependable file index would make a stronger follow-up. The present results support an exploratory study of reliability.

## Sources and evidence

Olist, Brazilian E-Commerce Public Dataset, Kaggle, CC BY-NC-SA 4.0. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Measured study study-ce437b3a344140d4b98cd46589d38702. The independent calculations are in verification/reference.json, groups.csv and means.csv, generated by verification/study_reference.py. Each condition's final.md preserves the actual agent conclusions. The reviewed claim-register.csv and the accompanying verification/reflection document link the important claims to their checks.

Codex assisted with implementation, verification code and preparation of the write-up. The experimental agents ran separately on local Qwen3 8B through Ollama.
