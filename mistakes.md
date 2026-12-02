# Analyst mistake register

Researcher-maintained index of confirmed analytical mistakes made by experimental analysts, including the full-information analyst. No analyst runs have taken place. There are no entries yet.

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
