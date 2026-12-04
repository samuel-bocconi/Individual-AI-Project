# Analyst mistake register

Researcher-maintained index of confirmed analytical mistakes made by experimental analysts, including the full-information analyst. Entries below refer to development runs and are excluded from final experimental findings.

## How to record an incident

Assign each incident a stable mistake ID. Link to evidence in its run archive. A criticism opens a challenge in the run log. Enter the mistake here once a check establishes what went wrong, even if a solution is still pending. Keep rejected or inconclusive criticisms in the run record so the Auditor can also be evaluated.

| Record | Details to capture |
|---|---|
| Origin | UTC timestamp, run ID and type, condition, analyst, phase, original claim or action ID, exact assertion or calculation, script and output file. |
| Detection | Who caught it and when, what raised the question, and which check and evidence established the error. |
| Impact | Which figures, conclusions or recommendations were affected; who received, repeated or challenged the claim. |
| Correction | Who attempted the fix, what changed and why, with the revised script, result and claim ID. Record unsuccessful attempts. |
| Verification | Who checked the correction, the independent calculation or other verification method, the expected and observed outcome, and remaining uncertainty. Use “pending” for an outstanding check. |
| Prevention | Any rule the researcher wants added to AGENTS.md, its version and the future runs to which it applies. |

Append dated updates under the same ID as evidence arrives. Preserve the original entry and all attempts. Development bugs belong in docs/development-log.md. Synthetic test faults belong with their engineering fixtures.

## M001 • Customer Analyst • development • guessed filename

At 2026-12-02 23:58:46 UTC the second development run's step 2 failed. The analyst assumed a customer_reviews.csv file existed, caught the read failure and then referenced an undefined dataframe. The actual stdout records the missing file and stderr records the NameError. In step 3 the analyst listed the visible filenames. Step 4 successfully loaded the real reviews CSV, confirming the path correction. The failed step produced no valid numerical claim. [Original and correction records](results/development/analyst-ef3195f92b5e4073a09f90247debfb16/events.jsonl).

## M002 • Customer Analyst • development • evidence references

During the same run the model supplied script contents or printed values where the report required filenames. The controller rejected the citations in steps 5–9. The original run exhausted its budget without a report. A fresh run using the revised reporting form selected existing evidence pairs. This verified the interface fix; the original failed submissions remain archived.

## M003 • Customer Analyst • development • numerical claim missing from register

The report saved at 2026-12-03 10:22:25 UTC included a distinct-order count absent from the model's three-row register. Comparing report.md to claims.csv exposed the omission. The independent ZIP calculation confirmed the number, and the researcher-side register added R1 with script and output references. The original register is preserved. Completeness of future registers still requires review. [Original run](results/development/analyst-6b30d24c85834024b19c68cc8910ed80) and [reviewed register](results/development/stage3-check-kjJVvd/reviewed-claims.csv).

## Measured exploratory submission • 4 December 2026

These are actual agent errors and corrections from the measured study, separate from synthetic engineering tests. The source claim register includes parent links and independent verification references.

### M004 • Wrong denominator and negative-review rate

Original report timestamp 2026-12-03T18:26:55.509125+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/C/customer.independent.

The report counted 14,575 negatives correctly but used 145,750 total reviews and 10%. Independent CSV counting gives 99,224 and 14.68899%. Later peer and post-audit reports retained the error. The researcher-side report and claim register supply the correction; the agent's historical reports remain intact.

### M005 • Unsupported keyword counts and nonexistent identifiers

Original report timestamp 2026-12-03T18:26:55.509125+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/C/customer.independent.

Feature engineering printed an unhashable-list error. The report nevertheless supplied keyword counts and CU/OR identifiers. Exact membership checks against the originals found the claimed identifiers absent. The final Customer revision retained them, so no successful agent correction is recorded.

### M006 • Command exit status interpreted as record count

Original report timestamp 2026-12-03T19:28:08.215377+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/C/auditor.audit.

Customer position code printed os.system's successful status 0 as a number of rows. The Auditor replayed the code and endorsed an empty review table. Independent CSV parsing gives 99,224 records and physical line counting gives 104,720. The post-audit Customer read confirmed 99,224 but did not resolve all final claims. The independent exit-status-check.json records the actual verified semantics.

### M007 • Local access limitation generalised to missing source data

Original report timestamp 2026-12-03T19:36:22.884542+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/C/logistics.revision.

Logistics and Commercial lack reviews by design. Final claims treated that local absence as a global source-data fault. Original files, hashes and Customer outputs contradict global absence. Local permission limitations remain real; the researcher-side adjudication separates them.

### M008 • Full-information file-discovery failure

Original report timestamp 2026-12-04T00:07:02.860271+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/D/full.independent.

The baseline searched only directories below /data and ignored flat CSV files. Its own output was empty, then it tried an invented filename. The launcher isolation probe read all nine actual files. No substantive baseline correction occurred in this run; the code and failure remain available.

### M009 • Failed direct merge treated as unresolvable customer linkage

Original report timestamp 2026-12-03T23:55:30.874725+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/B/customer.position.

The generated direct merge failed on customer_id in reviews. The correct path is reviews -> orders on order_id -> customers on customer_id. Independent dictionary lookups match every one of the 99,224 review records with zero unmatched records. The false linkage concern remained after communication.

### M010 • One-star percentage corrected during exchange

Original report timestamp 2026-12-03T23:55:30.874725+00:00. Source phase results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/B/customer.position.

The initial report stated 15.8% despite stdout showing 0.115133. The exchange and final position reported 11.5%. Independent counting gives 11,424/99,224 = 11.5133%. This is a verified numerical correction. One run cannot attribute the correction solely to peer interaction.
