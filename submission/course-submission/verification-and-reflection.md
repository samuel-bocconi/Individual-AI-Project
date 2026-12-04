# How I checked the analysis and what I learned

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

Study: study-ce437b3a344140d4b98cd46589d38702. The reviewed claim-register.csv links original assertions, phases, timestamps, code/output, independent references and revision outcomes. Phase folders preserve the actual requests, replies and executions. Independent checks include verification/study_reference.py, join_bridge_check.py, exit_status_check.py and study_claim_sanity.py. integrity-review.json records archive checks; mistakes.md summarises confirmed incidents. The accompanying source/evidence bundle preserves these materials and the separate system and agent-authored logs.
