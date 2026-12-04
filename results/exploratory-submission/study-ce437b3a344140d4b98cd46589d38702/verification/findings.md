### Condition-level observations

| Condition | Observed outcome | Verification and interpretation |
|---|---|---|
| A, centralised | The Supervisor reported 22.9% negative reviews using scores 1-3 and proposed further investigations. It requested no clarification. | The percentage is correct under that definition. Its sparse-customer assertion uses transaction-specific customer_id values, which limits person-level interpretation. No factor association was established. |
| B, direct exchange | The Customer Analyst's initial one-star percentage changed from 15.8% to 11.5% during exchange and remained in the final joint report. | 11.5% is correct. The Commercial Analyst repeated it with an unrelated own-role citation. A claimed customer-linkage failure persisted despite a valid join path. |
| C, audited exchange | A wrong 10% rate, unsupported keywords and nonexistent identifiers were retained in the Customer Analyst's final revision. Other analysts continued to describe review data as missing. | The correct score-1/2 rate is 14.69%. The Auditor replayed a script and endorsed its incorrect zero-row interpretation. The correction round did not resolve the principal errors. |
| D, full information | The analyst returned no substantive business answer because it did not identify a review file. | The container had all nine CSVs. The generated discovery loop searched only subdirectories and ignored files directly under /data. Its full information was available but not used effectively. |

The percentages concern different definitions. A included scores 1-3, B discussed score 1 alone, and C used scores 1-2. They are checked against their stated definitions and cannot be compared as competing estimates of the same outcome. The code choices were autonomous.

### A correct figure with limited business integration

A's Customer Analyst used the available order bridge to connect reviews with customers and calculated the score-1/2/3 proportion. The Supervisor retained the correct rounded percentage. The customer-count output was based on customer_id, a key associated with an order's customer record. Person-level concentration would require customer_unique_id. The recommendation to examine text, products and delivery remained a proposal for investigation. The Supervisor made no optional clarification requests, so this run tests its synthesis behaviour more directly than its clarification capability.

### Correction and citation are separate outcomes

B's initial Customer report stated 15.8% one-star reviews even though its actual score-distribution output showed 0.115133. The exchange report corrected the figure to 11.5%; the final Customer position retained it. This is an observed correction during the communication phase. One run cannot establish that peer communication alone caused it.

The Commercial Analyst also reported 11.5%, which was available in shared Customer evidence. Its final claim cited its own earlier output, which contained a failed sample-read attempt and no review proportion. The number was independently correct while its citation was wrong. A separate data-linkage assertion was false: the original reviews can be joined to orders by order_id and then to customers by customer_id. Independent dictionary lookups matched all 99,224 review records with no unmatched records. customer_unique_id serves a different purpose and does not invalidate this path.

### A reproducible error survived auditing

C provides the clearest observable failure chain. The initial Customer report correctly counted 14,575 score-1/2 reviews, then reported a fabricated denominator of 145,750 and a 10% rate. It also supplied keyword frequencies and identifiers such as CU123 and OR987. The cited feature calculation had printed an error and produced no such counts. Exact membership checks found none of the claimed CU/OR identifiers in the original order or customer keys.

During collaboration, a file-integrity check ran wc through os.system and printed the command's return status as a row count. The output included 104,720 physical lines and a separately labelled zero. The zero represented successful process completion. CSV records also differ from physical lines because comments can contain quoted newlines. The original source has 99,224 review records.

The Auditor replayed that exact script under the Customer Analyst's permissions. It reproduced the output but endorsed the false empty-dataset conclusion. This demonstrates that replayability and analytical validity are different checks. The Auditor also invalidated prior analyses using that false premise. It did not identify the wrong denominator or establish that the claimed keywords and identifiers were genuine.

After audit, the Customer Analyst's new Python output showed the review file with 99,224 rows. It then attempted to print a huge set of order identifiers, triggering the output limit. Its final report retained the old wrong denominator, rate and invented identifiers. Logistics and Commercial continued to describe the reviews as missing. Text changed across report versions, but the main numerical and availability errors remained. These naturally generated mistakes were preserved; no faults were inserted into the experimental data or code.

### Full information did not ensure successful analysis

D's failure occurred at file discovery. A probe using the same isolation mechanism read the nine permitted files, while the model's generated loop selected directories under /data and then searched within them. The CSVs were stored directly in /data. The model repeatedly reused the unsuccessful pattern and tried an invented filename. The baseline therefore provides no substantive estimate of factors associated with negative reviews.

This limits the comparison. A full-information agent's failure is not evidence that fragmentation is beneficial. It shows a procedural capability failure in this local run. Similarly, the partial analysts' claims that a missing local file implied a global data problem must be distinguished from their correct observation that their own view lacked review scores.

### Evaluation coverage and answer to the research question

The reviewed register covers 43 model-registered assertions across initial, intermediate and final phases, plus eight material assertions added from reports or consequential calculations. It links error propagation and corrections to their source artifacts. These rows include repeated claims and versions. They are not independent statistical observations and are not used to construct an architecture league table.

The development assistant prepared the unblinded semantic adjudications and independent calculation code for researcher inspection. Exact membership checks, proportions and key coverage are reproducible. Qualitative judgements about usefulness or adequate support remain open to researcher review. No external blind scoring panel was used.

The study supplies concrete cases in which communication carried both a corrected figure and unsupported claims. The audited run shows that a second AI can reproduce a calculation and still misunderstand it. All configurations struggled to turn the available evidence into tested business priorities. None of their final reports established the delivery/dissatisfaction association using an executed cross-table analysis. The next section supplies that result from independent verification, with its source and definition explicit.

The evidence supports caution about autonomous evidence handling under this model and protocol. It does not isolate a causal effect of fragmentation, supervision or auditing. A stronger next study would standardise the outcome definition, explicitly explain role permissions, provide a dependable file index, repeat the conditions and use blind claim-level adjudication. Those changes would require new runs.
