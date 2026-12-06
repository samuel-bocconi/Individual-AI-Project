# Verification
## What was checked, how errors were found and who corrected them

### Making the investigation inspectable

The experiment asked AI analysts to explain negative customer reviews at Olist. They wrote Python and exchanged findings under four arrangements. An earlier trial used the full dataset. The submitted comparison used a fixed 5% order sample, for which we also prepared our own analysis before running the agents. A benchmark can show that two answers differ. To determine why, we reconstructed what each analyst could see, what it tried, whether its code ran and which records entered the calculation.

I required the agents to log their actions and stated decisions. The system separately recorded actual model requests and responses, generated Python, standard output, error output, evidence transfers and execution status. Initial findings and pre-audit conclusions were preserved. Corrections were appended rather than substituted for original entries. These records allowed us to locate the step where a problem arose and distinguish a reported intention from an executed action. Agent-authored explanations were incomplete in places, so system records were also necessary.

Here, “we” means me directing the review and Codex helping inspect traces and write checking code.

The role labels and access are defined in the Analysis report. In this account, Customer held ratings, Logistics held delivery dates and Commercial held commercial records. Full had all tables. Scenario 'A' used a Supervisor, 'B' peer collaboration, 'C' an audit and revision stage, and 'D' Full alone.

We created concrete checks. reports/check_sample.py reads original CSV records for the frozen order IDs, counts reviews by rating and delivery group, recounts item/payment multiplicities and applies Customer's exact keyword list. reports/scenario-claims.csv records submitted citations and checks whether the quoted passage appears in the cited output. The benchmark verifier separately reads original records to recalculate specified results. These checks supplied evidence for review rather than automatically judging every analytical interpretation.

### Data preparation and method changes

An earlier full-dataset version exposed incorrect review counts, unsupported identifiers and linkage errors. Its Auditor also treated a shell command's success status as a record count. We identified these problems after execution through source-data counts, key lookups and inspection of the code. Later calculations corrected some values, but unsupported agent conclusions remained. The historical outputs were preserved and did not become accepted research findings.

### Where our engineering affected the experiment

We tested the workflow on small artificial datasets before the sample run. Because we knew the inputs and expected answers, we could distinguish a transport failure from a bad analytical decision. For example, a test with eight orders and twelve activity records had three positive orders. An agent counted five positive activity rows and divided by eight. Its second calculation repeated the error. This showed that a repeated script could pass a reproducibility check while still answering the wrong question. These trials informed the setup and were excluded from the business results.

| Problem in our setup | How we established the cause | What we changed and what was checked |
|---|---|---|
| The controller repeatedly rejected a report over its workflow labels. | Rejection logs showed that the prompt grouped communication and synthesis while the controller expected separate entries. The retries consumed the analyst’s calls. | We removed the blocking requirement and recorded the actual stages. A later synthetic collaboration trial completed its report phases. Its weak evidence integration remained visible. |
| A narrow request for a table became a second investigation. | The producer’s saved actions tried to analyse duration despite only holding an order identifier and a flag. Its budget expired without a release. | We narrowed the reply task to returning the requested table or explaining why it was unavailable. A later live test produced a table a peer could load and analyse. |
| The controller discarded a valid refusal. | The reply explained the missing measure, but the controller rejected its empty report field three times. The recorded reason showed that the agent had answered the request. | We changed the controller to preserve the refusal and its reason. A regression test checked the change. In the sample run, Commercial's refusal of an unavailable review file was recorded correctly. |
| Published tables could omit a comparison group. | A test release contained only positive cases. Its join succeeded, yet a mean for the other group could not be calculated. | We added visible group counts, blanks and lost order IDs. Tests confirmed that the warnings appeared. In the research run, a negative-only release was still misinterpreted. A warning could expose the problem but could not repair it. |



### Preparation, feature and access errors

**Customer's complete-case filtering.** Customer dropped reviews containing any missing field. Its output showed 483 remaining records. After the run, we counted complete records in the original sample and reproduced that number. The decision discarded reviews because optional comment fields were blank, without explaining why the whole review should be excluded. Later scripts reloaded the input. That reload was observed, but there was no explicit analytical justification reversing the cleaning decision. We therefore did not attribute the final text score to the 483-row subset.

**Customer's failed and weak sentiment analysis.** The agent attempted TextBlob, which was absent from our offline worker. The recorded import error established the execution failure. Customer then replaced it with keywords and later fixed a non-string-comment exception. That was an agent correction to execution. After the run, we extracted the exact English keyword list and counted its matches in the original comments. It matched 12 records, while 2,070 had comments. Missing comments and unmatched text both received zero. The agent did not validate the measure against ratings, so successful execution did not establish sentiment validity. Library availability was an environment constraint; choosing and validating the replacement measure remained the agent's responsibility.

**Logistics's invalid merge.** Logistics tried to join geolocation using order_id, a column absent from geolocation. The error trace and headers established the problem. It repeatedly checked column membership and correctly reported the missing key, but did not recover by computing delivery timing from the order table. We identified that missed alternative after reviewing its investigation. No analytical correction was made within the initial phase.

**Commercial's item/payment expansion.** Commercial directly joined two tables with multiple records per order. The diagnostics showed 5,723 item rows becoming 5,945 rows. Our original-data multiplicity count reproduced the expansion. For order-level comparisons, each side would need aggregation before joining. The agent did not repair the grain, but its initial preview was also not presented as a verified review-rate result.

**Supervisor's information and citation errors in scenario 'A'.** The Supervisor repeated Commercial's lack of review data as a team-wide limitation. We checked Customer's schema, the allowed request routes and the Supervisor's empty clarification list. Customer had the outcome and no request was attempted. We also compared a purported evidence quote with the cited stdout and found it absent. Both errors were identified after the run and remained in the original report.

**File and request mistakes in scenario 'B'.** Customer used a relative filename despite reviews being mounted under /data, then requested reviews from Commercial. Error output established the path failure and Commercial correctly declined because it lacked reviews. Logistics subsequently requested Customer evidence and received a table. This repaired the route for that request, while the later interpretation remained unresolved.



### Numerical errors and failed reporting

**Full's incorrect delivery figure in scenario 'D'.** Full initially counted 214 negative reviews as late. After joining items, it counted 249 rows but retained 740 reviews as the denominator, producing 33.6%. We detected the grain change by comparing its scripts and outputs before and after the join. The source-data checker reproduced the item multiplicities.

Its timing comparison also used full timestamps. Nine negative reviews concerned deliveries on the promised calendar date, but later than midnight. These had been classified as late. Comparing original calendar dates reduced the count to 205. The agreed result was therefore 205/740, or 27.7%. Missing actual delivery dates were also encoded as false in the binary flag and needed an unknown category.

These were errors in Full's generated method. The system had supplied the shared calendar-date definition and join diagnostics. Repeated agent calculations reproduced the same error. We caught and corrected the interpretation after execution, while preserving the original 33.6% report.

Full also filtered to negative reviews before concluding that late delivery was associated with dissatisfaction. That can describe the composition of complaints, but a relative comparison needs the negative-review rate within both late and on-time groups. The benchmark calculated 205/317 and 406/4,481. Full never supplied those comparisons.

**Customer's denominator error in scenario 'C'.** Customer reported 139 negatives among 740 total reviews and stated 18.73%. We checked the shared table's profile and original records. The table contained 601 one-star and 139 two-star reviews. Thus 740 was already the negative-only total. The overall rate remained 740/4,961, or 14.92%. Even 139/740 gives approximately 18.78%. Its attempted code failed on a relative evidence filename, leaving no successful calculation behind the statement. We identified the error after the run; Customer did not correct it.

**Commercial's overstated revision in scenario 'C'.** Its attempted sklearn import failed because that package was absent. The subsequent report described relationships as explored without successful calculations supporting them. We identified this by checking stderr and the execution record against the narrative. It remained uncorrected.

**Reporting failures caused by the shortened setup.** The final editor in scenario 'B', the Auditor in scenario 'C' and the later final editor failed to submit accepted reports. We inspected output-limit markers, incomplete JSON and exhausted phase budgets. Reducing the output allowance to 1,050 tokens while retaining extensive structured fields contributed directly. This was our configuration decision, not an error demonstrated by disagreement with the benchmark. We also checked the record for the final editor in 'C'. Its first response was truncated. Its last attempt to mark the matter unresolved lacked the required report text. Our controller rejected it, and the revision sequence ended. We preserved both responses and the missing report. The Auditor made no accepted correction. Individual revisions after its failed phase cannot be credited to a completed audit.



### Verification methods and what each established

The benchmark was one verification method. We also checked decisions against permitted information, calculations against their input rows, citations against actual outputs and controller behaviour against deliberately small cases with known answers. The following methods answer different questions.

| Method | What we examined and why | Evidence and limits |
|---|---|---|
| Original-data recount | Recomputed review counts, timing groups and item/payment multiplicities directly from the original CSVs selected by the frozen order IDs. | Established 740/4,961 negatives and traced Full's expanded numerator. A recount tests the stated definition, which must also be appropriate. |
| Benchmark comparison | Compared the agents' populations, methods and conclusions with a separate analysis of the same sample. | Revealed missing comparison groups and omitted findings. A valid novel agent finding would require checking rather than automatic rejection. |
| Code and execution review | Matched each claimed analysis with its generated script, execution status, printed observations and errors. | Exposed wrong paths, missing libraries and narratives describing failed analyses. Execution success alone does not establish correctness. |
| Source and citation checks | Compared quoted evidence with the actual cited stdout and inspected table headers and rating distributions. | Found the Supervisor's unsupported excerpt and the negative-only release later misread by Customer. |
| Known-answer tests | Used small artificial datasets with controlled joins, outcomes and intentionally absent groups. | Exposed repeated unit errors and tested whether warnings appeared. These were engineering tests, excluded from Olist business findings. |
| Isolation and communication probes | Attempted prohibited access and tested publication, loading and preservation of the original evidence for replay. | Established boundary and transport behaviour, including a real sample-table transfer. They could not ensure a useful analysis. |
| File integrity checks | Recomputed hashes of originals, prepared views, frozen reports and archived execution files. | Tested whether inputs or evidence changed. A preserved false claim remains false. |

Forty-nine offline tests checked controller behaviour using small fixtures. They covered data projection and sampling, permitted communication routes, publication validation, evidence loading, replay inputs, logs and benchmark calculations. Their purpose was to detect specified implementation regressions without model inference. Actual Docker probes then checked all four sample views, attempts to access other-role files and host paths, read-only evidence and restricted networking. All four passed.

The supporting benchmark's 892 checks included preservation of sampled records, review counts, group denominators, linked records and bootstrap results. Its checking implementation read original CSVs using dictionaries, separate date parsing and decimal arithmetic instead of reusing the analysis's SQL feature builder. The notebook's 410 comparisons checked its recalculated values against that reference. The same Codex assistant authored both implementations, allowing shared assumptions.

An earlier benchmark sensitivity demonstrated that risk. Both implementations initially used survey creation where customer response time was more relevant. The numerical checks agreed. Reviewing field meaning exposed the issue. We corrected the maintained comparison to use the customer-response timestamp before running the submitted sample comparison, while preserving survey creation as a distinct sensitivity. This was our benchmark error.

### What was and was not corrected

The agent corrected its handling of non-string comments, and the system successfully routed a later review request. We repaired controller refusal handling, request instructions and misleading workflow gates during development. After the research run, our source-data checks established corrected figures for the reports. Those corrections are documented beside the original outputs; they did not become agent-authored successes.

The reduced response allowance remained a defect of the shortened experiment. We did not rerun it with a repaired budget, so there is no evidence that the final reporting or audit would then succeed. No accepted Auditor criticism was available to drive the observed revisions. Likewise, library availability and path usability remained constraints that should be resolved and tested before another comparison.

The verification record is therefore a reconstruction of errors and corrections, with explicit unresolved outcomes. Hash verification established preservation of the archived evidence. No fresh-machine end-to-end reproduction has been completed. [Recount code](check_sample.py) · [Results](sample-checks.json) · [Technical register](../mistakes.md)
