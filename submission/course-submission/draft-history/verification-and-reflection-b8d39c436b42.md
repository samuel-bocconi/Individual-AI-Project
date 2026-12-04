# How I checked the analysis and what I learned

20595 Business Analytics | Individual AI Project  
Verification and reflection | 4 December 2026

## My approach to verification

I treated the agents' reports as claims to test. Agreement between models, a plausible explanation and successful code execution were each insufficient on their own.

I kept two records. The system log contains actual prompts, visible replies, tool calls, code, stdout, stderr, errors and resource usage. The decision log contains the agents' stated choices, assumptions and interpretations. This lets me distinguish what an agent observed from what it later said it had observed.

My verification scripts used the untouched original Olist files and separately implemented calculations. They were also written with Codex assistance. This gives me inspectable independent code rather than an infallible second opinion. The semantic review was prepared with that assistance and remained unblinded to condition. I did not carry out a separate blind human scoring exercise.

The reviewed register contains 43 model-registered assertions and eight material assertions added from reports or calculations. It includes initial and intermediate versions, so its 51 rows are not independent experimental observations or a performance ranking.

## What I checked, how, and against what

| Check | Method and comparison | Outcome |
|---|---|---|
| Original data integrity | Compared original file fingerprints before preparation and after the experiment. | Raw CSVs remained unchanged. |
| Data permissions | Used the actual container launcher to read permitted files and attempt forbidden paths, writes and network access. | All four data views passed the isolation probes. |
| Review totals and proportions | Counted original CSV records and scores with separate code, then compared with reported values. | 99,224 reviews; 14,575 scores 1-2; 14.69%. The claimed 145,750 denominator was wrong. |
| Delivery association | Linked each original review to its unique order and grouped by delivery definition. | Negative rates of 62.40% after the estimated calendar date and 9.28% on/before it. |
| Customer linkage | Used independent dictionary lookups through order_id and customer_id. | All 99,224 review records linked with zero unmatched records. |
| Claimed identifiers | Checked claimed CU/OR identifiers against actual order and customer keys. | The invented identifiers were absent. |
| Auditor's row-count claim | Inspected the replayed code and separately compared process status, physical lines and CSV records. | Status 0 was not a record count. The source contained 99,224 CSV records. |
| Experimental separation | Checked manifests, initial contexts, frozen hashes and actual message routes. | Ten fresh initial contexts shared the same core prompt, model digest and image; messages stayed within their condition. |

The engineering checks are distinct from analytical correctness. Twenty-five automated tests passed, but the experimental reports still contained serious mistakes. The tests established properties such as routing, access and record preservation. They could not prove that every generated analysis was sensible.

## Case 1: a correct count became a wrong percentage

In C, the Customer Analyst correctly counted 14,575 reviews with scores 1 or 2. Its report then stated 14,575 out of 145,750, or 10%.

I checked the original CSV and the score distribution printed by its own script. The dataset had 99,224 review records. The correct proportion was 14.69%. The claimed denominator was absent from the supporting output.

This error remained in the post-audit Customer report. I recorded the independent correction in the reviewed register without rewriting the original report.

I learned that checking a numerator is not enough. I need to check the denominator, population and displayed percentage together. A partly correct statement can still give management a materially wrong picture.

## Case 2: the report supplied results after a failed calculation

The same analyst reported keyword frequencies and supposedly important orders and customers. Examples included OR987 and CU123 with large review counts.

The cited feature-engineering step had printed an unhashable-list error. It had produced no keyword ranking or customer/order counts. Exact membership checks also showed that the claimed identifiers did not occur in the originals.

The final revision retained these claims. The record therefore shows an unsuccessful correction opportunity. I do not describe the revised report as improved just because its wording changed.

This taught me to inspect the specific output behind a citation. A real script filename can make an unsupported assertion look more credible. I now distinguish an artifact that exists from an artifact that supports the claim.

## Case 3: replay reproduced the error

A later script checked whether the review file existed and ran wc through os.system. Its output included 104,720 physical lines, followed by a line labelled as zero rows.

The zero was the command's successful return status. It was not the command's printed line count. Physical lines also differ from CSV records because some comments contain quoted newlines.

The Auditor replayed the script under the originating analyst's permissions and concluded that the reviews were empty. This criticism was itself wrong. A separate CSV parse counted 99,224 review records. The existing score distribution also contradicted an empty file.

After audit, the Customer Analyst did read the full file and print 99,224 rows. It then tried to print a huge set of identifiers and hit the output limit. Its final report retained earlier unsupported details, while the other analysts continued to describe reviews as missing.

The lesson for me is that verification has to examine what a calculation measures. Replaying a script answers whether it produces the same output. It does not establish that the label or interpretation is valid. An AI critic needs the same scrutiny as the analyst.

## Case 4: a failed join was interpreted as a data problem

B's Customer Analyst attempted to merge reviews directly with customer data using customer_id. The merge failed because that field is reached through the orders table.

The final report described a customer_id/customer_unique_id mismatch as a barrier to linkage. My separate check used reviews -> orders on order_id, then orders -> customers on customer_id. It matched all 99,224 reviews.

The different identifier names served different purposes. The failed direct merge did not establish that the source data were unlinkable. I learned to check the relationship between tables before accepting a recommendation to repair the data.

## Case 5: a correction that did hold

B's initial report gave a 15.8% one-star rate. Its printed score distribution showed 0.115133. The exchange report changed the figure to 11.5%, which remained in the final Customer position.

Independent counting gave 11,424 one-star records out of 99,224, or 11.51% to two decimal places. I therefore recorded a successful numerical correction during communication.

The Commercial Analyst later repeated 11.5% with an unrelated own-role citation. I recorded the value as correct and the citation as incorrect. With one run I cannot identify exactly how much the peer interaction caused the correction.

## What went wrong in the workflow

Some failures reflected basic capability rather than a lack of relevant information. The full-information analyst searched only subdirectories and missed the flat CSV files it could read. This makes its failure a poor basis for estimating the benefit of fragmentation.

The supplied-view instructions also left room for scope confusion. Logistics and Commercial correctly lacked reviews in their own views, then treated that absence as a global problem with the source. A clearer explanation of role permissions and an explicit file index would reduce this avoidable burden in a follow-up.

I also saw how apparent caution can be misleading. A report that retreats to checking data integrity may sound responsible, but its premise can still be wrong. The measured study exposed mistakes despite the prompt tests and access checks. I cannot treat those development checks as a guarantee of analytical reliability.

I preserved these runs. I did not deliberately insert faults into the real experiment or select only successful outputs. The earlier synthetic exercises are labelled separately.

## What I would change next

I would make three changes before a stronger repeated study.

First, I would fix a common operational definition of negative reviews while leaving feature engineering and methods open. A used scores 1-3, B discussed score 1 alone and C used scores 1-2. Those choices can each be described, but they make direct comparison harder.

Second, I would supply a dependable file index and explain precisely what each role's permission boundary means. I would keep the actual access restrictions and test them again.

Third, I would require a critic to validate the meaning, unit and population of the result it checks. I would also repeat each condition and use a clearer, preferably blind claim-level review procedure.

I would keep the separation between experimental claims and independent calculations. The most useful outcome of this project was seeing where a seemingly supported business conclusion stopped being supported. I ended with a workflow whose actions can be inspected and a more cautious view of how much confidence an autonomous analysis deserves.

## How the evidence can be inspected

The source study is study-ce437b3a344140d4b98cd46589d38702. The claim register gives condition, phase, timestamp, original assertion, script/output, independent reference, review decision and related claims. Each phase folder contains the actual requests, replies and execution results.

The independent checks are verification/study_reference.py, join_bridge_check.py, exit_status_check.py and study_claim_sanity.py. The archive checks are recorded in verification/integrity-review.json. mistakes.md summarises the original errors, their detection and the correction outcomes. The source/evidence bundle preserves the measured study and reproducible code.

Codex assisted with implementation, these verification checks and drafting. I have kept that role separate from the local experimental agents. The source files allow me to review the checking method and its limitations before relying on the findings.
