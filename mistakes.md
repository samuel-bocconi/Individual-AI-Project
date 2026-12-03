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
