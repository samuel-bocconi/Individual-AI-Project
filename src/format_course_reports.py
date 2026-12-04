"""First-person course reports, using the existing measured study and verification outputs."""
import csv
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from write_submission import pdf_from_markdown
from prepare_olist import digest

STUDY_ID="study-ce437b3a344140d4b98cd46589d38702"
study=ROOT/"results/exploratory-submission"/STUDY_ID
reference=json.loads((study/"verification/reference.json").read_text())
with (study/"verification/groups.csv").open() as f:groups=list(csv.DictReader(f))
with (study/"verification/means.csv").open() as f:means=list(csv.DictReader(f))
def group(threshold,label):
    return next(r for r in groups if r["dimension"]=="late_calendar" and
                r["negative_score_at_most"]==str(threshold) and r["group"]==label)
def mean(outcome,metric):
    return next(r for r in means if r["negative_score_at_most"]=="2" and r["outcome"]==outcome and r["metric"]==metric)
out=ROOT/"submission/course-submission"
out.mkdir(parents=True,exist_ok=True)
facts={"study":STUDY_ID,"reference":reference,
       "delivery_groups":[group(t,label) for t in (1,2,3) for label in ("late","on_time")],
       "means":[mean(o,m) for o in ("negative","other") for m in
                ("purchase_to_delivery_days","order_freight","order_item_price")],
       "source_hashes":{name:digest(study/"verification"/name) for name in ("reference.json","groups.csv","means.csv")}}
results=ROOT/"results/report-formatting"/STUDY_ID
results.mkdir(parents=True,exist_ok=True)
(results/"course-report-facts.json").write_text(json.dumps(facts,indent=2)+"\n")
sensitivity="\n".join(f"| {label} | {float(group(t,'late')['negative_percent']):.2f}% | {float(group(t,'on_time')['negative_percent']):.2f}% |"
                      for t,label in [(1,"Score 1"),(2,"Scores 1-2"),(3,"Scores 1-3")])
comparisons="\n".join(
 f"| {label} | {float(mean('negative',metric)['mean']):.2f} | {float(mean('other',metric)['mean']):.2f} | "
 f"{int(mean('negative',metric)['n']):,} / {int(mean('other',metric)['n']):,} |"
 for metric,label in [("purchase_to_delivery_days","Purchase to delivery, days"),
                      ("order_item_price","Sum of item prices per order"),
                      ("order_freight","Sum of freight per order")])
analysis=f"""# The Blind Men and the Elephant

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

The original download contains nine relational tables. There are {reference['orders']:,} orders and {reference['review_records']:,} review records, covering {reference['reviewed_order_ids']:,} orders. There are {reference['orders_without_reviews']:,} orders without a review and {reference['orders_with_multiple_reviews']:,} orders with multiple reviews.

For the researcher-side business analysis, a negative review was defined as a score of 1 or 2. That gives {reference['negative_review_records']:,} negative review records, or {reference['negative_review_percent']:.2f}% of the recorded reviews. I also checked alternative score thresholds. The agents were allowed to choose their own definitions, which became an important limitation when comparing their outputs.

I used a review record as the observation. Each review was linked to one order. For financial comparisons I first summed item prices and freight within an order, then linked that order total to the reviews. This avoids multiplying a review by every item and payment row. Orders with multiple reviews still receive more weight than orders with one review. My estimates therefore describe recorded review experience.

I retained the original files unchanged. I preserved missing delivery timestamps as an unknown group. My calculations do not estimate the satisfaction of customers who left no review.

## What the verified business analysis showed

### Delivery reliability is the clearest investigation priority

For delivery after the estimated calendar date, 4,000 of 6,410 linked review records were negative: 62.40%. For delivery on or before that date, 8,350 of 89,949 were negative: 9.28%.

This is a large descriptive difference. It gives management a reason to investigate delivery reliability, expectations and the circumstances around late orders. It does not isolate a causal effect. Distance, product mix, season, seller characteristics and order status could also affect both delivery and the customer experience.

I checked whether the result depended on the meaning of negative. The late group had a higher negative rate under all three score definitions.

| Review threshold | Delivered after estimated calendar date | Delivered on/before that date |
|---|---:|---:|
{sensitivity}

I also checked the delivery definition. Comparing exact timestamps produces a late-group negative rate of 54.02%. The direction remains the same, but the percentage changes because an estimated date stored at midnight can classify delivery later that same day as late. I would make this definition explicit before using it as a management KPI.

### Missing delivery information also deserves attention

Among 2,865 review records with unknown delivery timing, 2,225 were negative: 77.66%. I would investigate this group separately. It could include uncompleted orders or gaps in recording. I cannot classify these orders as late simply because a timestamp is missing.

This points to two related management tasks: investigate the operational experience around late or uncompleted orders, and check how order status and delivery dates are recorded. The next step would be to examine these cases by status and period before assigning responsibility.

### Other differences need more careful interpretation

I examined additional descriptive comparisons using the same score-1/2 definition. The table shows review-record-weighted means. The financial amounts are sums per order in the dataset's recorded price units.

| Measure | Negative reviews | Other reviews | Records, negative / other |
|---|---:|---:|---:|
{comparisons}

Negative reviews were associated with longer delivery times and higher recorded order values and freight. These comparisons do not establish which characteristic independently matters. More expensive or complex orders may have different products, distances and fulfilment requirements.

The number of usable records differs by measure because some orders lack delivery timestamps or item records. I used the observed records for each comparison and kept those denominators visible. I would examine order composition and delivery circumstances together before recommending a commercial change.

These results were calculated by verification/study_reference.py. The exact tables are groups.csv and means.csv in the measured study's verification folder. The values used in this write-up are also saved in results/report-formatting/{STUDY_ID}/course-report-facts.json by src/format_course_reports.py.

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

The verification record traces these findings against original data and actual executions. In C, zero was a command's exit status, not a row count. In D, the code searched subdirectories while the CSVs were directly in /data. These mechanisms matter when interpreting the condition outcomes.

## What I conclude

My experiment did not provide a clean estimate of the effect of communication architecture. There was one run per condition, the agents used different outcome definitions, and basic discovery and grounding failures affected the results. The bounded evidence exchange also lacked a general service for joining data across agents. These limitations matter.

What I can show is a set of actual behaviours. The agents generated and executed their own Python. They corrected one descriptive percentage, repeated unsupported assertions, confused local data permissions with global data absence, and failed to validate a reproduced calculation. None of their final reports established the delivery/dissatisfaction association through an executed cross-table analysis.

For Olist, my verified priority would be investigating delivery reliability and the cases with missing delivery information. The differences in prices and freight warrant further analysis alongside order composition. For autonomous analytics, the results expose weaknesses in both agent behaviour and the surrounding workflow: successful execution, available information and another agent's agreement did not ensure a supported conclusion. The accompanying reflection examines these mechanisms and the changes I would test next.

## Sources and evidence

Olist, Brazilian E-Commerce Public Dataset, Kaggle, CC BY-NC-SA 4.0. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The source/evidence archive contains the measured study, original agent reports and reviewed claim-register.csv. Independent calculations are in verification/reference.json, groups.csv and means.csv, generated by verification/study_reference.py. The accompanying verification/reflection document explains the checks.
"""
verification=f"""# How I checked the analysis and what I learned

20595 Business Analytics | Individual AI Project  
Verification and reflection | 4 December 2026

## My role and approach

I came up with the research question and oversaw the project. I specified the conditions, required evidence preservation and independent checks, reviewed development proposals and approved the reduced exploratory scope. I used Codex to implement the system and verification calculations so that my question rested on a tested engineering base. The experimental analysts and Auditor ran separately as local model sessions.

For verification, my question was: what would establish whether a reported result was supported? I required checks against original data, executed outputs and the actual code. I did not treat a second agent's agreement as proof. Codex assisted with the checking scripts and semantic review, as well as this write-up. These were separately implemented checks, not a blind external assessment or calculations I claim to have hand-coded personally.

The system records actual prompts, visible replies, code, stdout, stderr and tool results. The agents' decision logs record their stated choices and explanations. Keeping these separate allows a report's description of an analysis to be compared with what actually ran. Corrections are appended; earlier claims remain visible.

## Verification: what I checked, how, and against what

I checked both apparently correct results and suspicious ones. A discrepancy was a reason to investigate, not proof by itself. The reviewed register has 43 model-registered assertions and eight further material assertions identified in the evidence. Its 51 entries include successive versions of claims. They are a traceable checking record, not a count of errors or independent observations.

### Review proportions: compare the full calculation

C's Customer Analyst counted 14,575 scores of 1 or 2 but reported a total of 145,750 and a negative rate of 10%. The denominator did not appear in its supporting output. This inconsistency prompted a separate count of the untouched review CSV and score distribution using verification/study_reference.py. The result was 99,224 review records and a negative rate of 14.69%. The original count was right; the reported denominator and percentage were wrong.

I applied the same check to plausible figures. A's 22.9% was supported for scores 1-3. B initially said 15.8% one-star reviews even though its own output showed 0.115133; later it reported 11.5%. Independent counting gave 11,424 / 99,224, or 11.51% to two decimal places. I recorded a numerical correction during exchange without claiming that peer communication necessarily caused it. Different score thresholds were assessed on their own terms.

### Unsupported details: inspect the cited calculation and source keys

C also reported keyword frequencies and supposedly important orders and customers, including OR987 and CU123. The cited feature script had printed an unhashable-list error and produced no such rankings. That raised a separate question: did these identifiers exist at all? Exact membership checks against the original order and customer keys found they did not.

Together these checks established that the claimed rankings lacked executed support and the named cases were nonexistent. They did not rely on another model deciding that the examples sounded implausible. The final Customer revision retained the claims, so I recorded an unsuccessful correction opportunity rather than treating a new report as an improvement.

### An incorrect audit: distinguish status, lines and records

The Auditor endorsed a claim that the review file contained zero rows. The replayed script's output was internally suspicious: it showed 104,720 physical lines and then a line labelled as zero rows. Inspecting the code showed that the zero came from os.system, which returns a command's exit status. It was not the command's printed line count.

The separate exit_status_check.py distinguished these quantities and parsed the original CSV: 99,224 review records. Quoted newlines in review comments explain why physical lines exceed CSV records. The earlier score distribution also contradicted an empty file. This established that the Auditor's criticism was wrong, even though its replay successfully reproduced the output.

After audit, the Customer Analyst read the full file and printed 99,224 rows, then hit the output limit while printing a large set of identifiers. Its final report still retained earlier unsupported details. I checked the changed report against the new execution evidence; the available correction had not been incorporated consistently.

### A failed join: test the relationship, not just the error message

B's Customer Analyst failed to join reviews directly to customers on customer_id, then described an identifier mismatch as a barrier. I required a separate check of the actual relationship: reviews to orders on order_id, then orders to customers on customer_id. join_bridge_check.py used independent dictionary lookups and matched all 99,224 review records, with no unmatched records.

This showed that the failed direct merge did not establish defective source keys. It did not establish person-level customer behaviour either: customer_id is transaction-specific, while customer_unique_id serves a different purpose. A valid join and a valid interpretation require separate checks.

### Correct values can still have incorrect citations

B's Commercial Analyst repeated the correct 11.5% one-star rate but cited its own output, which contained a file listing and an undefined-variable error. I compared the assertion with that exact output and the Customer Analyst's available score distribution. I recorded the number as correct and its cited support as incorrect. Numerical correctness and traceability therefore received separate decisions.

### Checking the business analysis

The management findings were calculated separately from the agents' reports using the original CSVs. The reference script linked reviews to unique orders and summed item prices and freight within an order before joining. This prevented item rows from multiplying reviews. It retained unknown timing separately and recorded usable denominators for each comparison.

I checked alternative negative-score thresholds and exact-timestamp versus calendar-date lateness. Under scores 1-2, the calendar-late negative rate was 62.40%, compared with 9.28% on/before the estimate. The direction persisted across the tested definitions. These are descriptive associations, not causal estimates. Multiple-review orders still receive more weight, missing features limit coverage, and the calculations do not represent customers who left no review. None of the final agents established this association through executed cross-table analysis.

### Checking the experimental infrastructure

Separate engineering checks compared original file fingerprints, probed permitted and forbidden access through the actual execution launcher, and inspected frozen contexts and message routes. Raw files were unchanged, the four data views passed isolation probes, and ten fresh initial contexts shared the same core prompt, model digest and worker image. No message crossed conditions; A had no direct analyst-to-analyst route. Twenty-five automated tests passed.

These checks support the integrity of the recorded experiment. They do not prove analytical correctness. The semantic review was Codex-assisted and unblinded, and independently written calculations can still contain mistakes. The source and outputs are supplied so the checking method itself can be inspected. Verification quality depends on the reference and method, including checks that find no error, rather than the number of mistakes found.

## Reflection: what went wrong, why, and what I learned

### The engineering interface can shape analytical errors

I initially expected access controls, explicit instructions and traceable code to provide a strong foundation. They were necessary, but insufficient. A particularly revealing weakness was that a script could catch an exception, print its error and exit successfully. The controller accepted successful exit status and nonempty output as eligible evidence. Its citation checks established that files existed, not that they supported the claim.

This was an implementation limitation as well as a model failure. The system allowed an unsuccessful calculation to acquire the appearance of support. A future version should separate process status, reported measurements and analytical failure, and require important claims to identify the relevant result. Mechanical checks can help, but cannot replace checking meaning. I have not claimed that this proposed change has already solved the problem.

The row-count incident taught a related lesson. A tool can return reproducible output whose meaning is misunderstood. Better interfaces should distinguish exit status from stdout and expose reliable file metadata. That would remove avoidable confusion while leaving hypotheses, features and analytical methods autonomous.

### More agents did not guarantee independent judgement

The Auditor had a separate context and could replay evidence, yet it accepted the same wrong interpretation. The apparent agreement strengthened a false conclusion rather than correcting it. Context separation prevented inherited chat history; it did not ensure different assumptions or genuinely independent verification.

For a follow-up, I would ask the Auditor to formulate a separate check of the disputed quantity, compare contradictory outputs and state what would falsify its criticism. A replay would remain useful for reproducibility. It would be only one part of verification. This run illustrates a failure mechanism; it does not prove that auditing generally reduces accuracy.

### Prompts need to explain the information boundary

Logistics and Commercial lacked review scores in their own views and sometimes turned this into a claim that the source reviews were missing. The restriction itself was intentional. The scope of the inference was wrong.

I would provide an explicit role-level file index and explain that local absence does not establish global source absence. Analysts should request evidence when a conclusion requires an unavailable outcome. This clarifies the task without supplying the business explanation. The instructions plausibly contributed to confusion, but I did not vary that wording experimentally, so I cannot assign it a causal effect.

### Rigid safeguards and tight budgets can obstruct recovery

Earlier synthetic development tests exposed a reporting rule that required several successful scripts even when an agent had already established that the required outcome was missing. I approved prompt and test repairs because poor implementation could undermine the research. Removing that restriction allowed a targeted missing-outcome test to finish. Those synthetic tests are engineering evidence, separate from the Olist findings.

The measured correction attempt also showed a practical limitation: printing a huge identifier set exhausted the output allowance after a useful row count. Small correction budgets and noisy outputs can leave little room to recover. I would encourage compact diagnostic summaries and test whether the correction opportunity is sufficient. I cannot assume that more calls alone would have fixed the report.

### A comparison needs functioning analytical components

D could access all nine tables, but its discovery loop searched only subdirectories while the CSVs were directly in /data. The baseline therefore failed before a meaningful full-information analysis. This taught me that giving an agent more information is insufficient if it cannot reliably discover and use it.

Before a repeated comparison I would require common readiness checks for file discovery, relational joins and supported reporting, without prescribing the eventual analysis. I would also fix a common outcome definition: the agents' different score thresholds complicated comparison. Initial prompt tests were useful, but they did not guarantee performance on the real task.

## What I can take from this project

I obtained a verified business reason to investigate delivery reliability, alongside a documented set of agent and implementation failures. I did not obtain a clean estimate of which communication architecture is best. One run per condition, unequal total resources, bounded evidence exchange and the failed baseline limit that conclusion.

My broader lesson is that autonomy needs a carefully designed evidence interface and checks that can challenge the system's shared premises. My responsibility as researcher was to define the question, oversee development and insist that conclusions were checked against preserved evidence. Codex supplied implementation and checking support; neither that assistance nor an AI Auditor became ground truth. Proposed improvements would need fresh, versioned runs before I could claim they improved reliability.

## Evidence record

Study: {STUDY_ID}. The reviewed claim-register.csv links original assertions, phases, timestamps, code/output, independent references and revision outcomes. Phase folders preserve the actual requests, replies and executions. Independent checks include verification/study_reference.py, join_bridge_check.py, exit_status_check.py and study_claim_sanity.py. integrity-review.json records archive checks; mistakes.md summarises confirmed incidents. The accompanying source/evidence bundle preserves these materials and the separate system and agent-authored logs.
"""
for name,text in [("analysis",analysis),("verification-and-reflection",verification)]:
    path=out/(name+".md")
    if path.exists() and path.read_text()!=text:
        history=out/"draft-history";history.mkdir(exist_ok=True)
        old=history/(name+"-"+digest(path)[:12]+".md")
        if not old.exists():old.write_bytes(path.read_bytes())
    path.write_text(text)
    pdf_from_markdown(path,out/(name+".pdf"))
    print(name,len(text.split()),"words")
