# The Blind Men and the Elephant

## Can Multi-Agent AI Reconstruct Business Insights from Fragmented Data?

Individual Business Analytics Project  
Exploratory submission study | 4 December 2026  
Study identifier: study-ce437b3a344140d4b98cd46589d38702

## Abstract

This project implements a reusable local AI workflow for examining how fragmented information, communication and auditing affect business analysis. The Olist Brazilian e-commerce dataset is divided among three analysts with different data permissions. Four configurations compare centralised supervision, direct collaboration, collaboration followed by auditing, and one full-information analyst. Agents generate and execute their own Python, choose their analyses and state their decisions. Docker enforces data access, and the controller preserves messages, code, calculations and report versions. One exploratory run per condition supports a case-based assessment of the system, with separate independent verification. Repeated trials and causal estimates of architectural effects are outside this submission's scope. The observed runs exposed both numerical and provenance errors. Direct exchange corrected a one-star proportion, while auditing reproduced a misleading zero-row calculation and did not eliminate unsupported claims. The full-information baseline failed at file discovery. These cases demonstrate an inspectable workflow and important reliability limits, without establishing a superior architecture. Separate original-data calculations associate late calendar-date delivery with a higher negative-review rate and provide a grounded management investigation priority.


## Research question and motivation

The primary research question is how information fragmentation, communication structures and AI auditing affect the accuracy and reliability of autonomous business analytics. The business investigation asks what factors are associated with negative customer reviews and what Olist management should prioritise investigating or improving.

The parable motivates a testable problem. A locally accurate observation can be an incomplete account of a business process. An analyst who cannot see review scores cannot directly estimate dissatisfaction associations. Communication may supply missing evidence, spread an incorrect claim, or simply reveal that an answer remains unavailable. Auditing can detect an error or introduce an unjustified criticism. The design allows any condition to perform well or poorly.

## Related research

Du et al. (2023) proposed multiagent debate and reported improvements on selected reasoning and factuality tasks. Their result motivates testing communication, while the fragmented relational-data setting here adds a different information constraint. This study tests a business analytics workflow and makes no assumption that debate will improve it.

Huang et al. (2024) found that intrinsic self-correction can struggle without external feedback. Here, another AI supplies an audit, but an independent calculation remains necessary to adjudicate whether a criticism or correction is valid. These studies motivate the design; they do not establish this experiment's outcome.

## Data and units of analysis

Olist supplied the Brazilian E-Commerce Public Dataset through Kaggle under CC BY-NC-SA 4.0. The untouched download is retained with a SHA-256 manifest. It contains orders, customers, reviews, items, payments, products, sellers, category translations and geolocation.

There are 99,441 orders and 99,224 review records. Reviews cover 98,673 distinct orders. There are 768 orders without a review and 547 orders with multiple reviews. The analysis must therefore distinguish a review-record rate from an order-level rate. Items and payments also have multiple rows per order; merging them without aggregation can multiply observations.

These counts come from verification/reference.json, calculated by verification/study_reference.py from the original CSVs. Blank fields, repeated records and original identifiers are preserved in the analyst views. Each consequential filter, merge or drop is required to state input/output counts and its reason. Compliance is reviewed from actual code and output.

| Analyst | Initial information |
|---|---|
| Customer | Customers, review scores and text, and the order/customer ID bridge |
| Logistics | Orders, status, delivery timestamps, geolocation and item shipping deadlines |
| Commercial | Products, sellers, items, prices, freight, payments and category translations |
| Full-information baseline | All nine tables |

Collectively, the fragments preserve all original columns and records. No fragmented analyst initially receives the whole dataset. Shared identifiers permit evidence to refer to the same observations. Review text may itself mention another business domain; that is information present in the customer source.

## Experimental apparatus

A Python controller calls local Ollama using qwen3:8b, with the same model, core prompt, temperature 0.2, seed 42 and initial limit of 6 model calls for each analyst and the baseline. The context setting is 12,288 tokens and the output cap is 4,096 tokens per call, including internally generated reasoning. Exact model and image digests are recorded in each phase manifest.

The fixed workflow covers exploration, cleaning decisions, feature engineering, analysis, synthesis, verification, revision and reporting. The methods and conclusions remain model-selected. Skipped or infeasible work should be explained. The shared prompt requires inspection of the schema, an explicit observation unit, evidence for claims, an error-sensitive check and uncertainty. It gives no Olist explanation to favour.

Each Python call runs in a fresh non-root container. Its own view and an authorised evidence directory are mounted read-only. Network access, host credentials and the Docker control socket are absent. Scratch storage is disposable; generated scripts and stdout/stderr are archived on the host. A process has a memory limit of 1 GB, one CPU, a process limit and a 60-second timeout. The exact launcher passed permitted-read, denied-path, read-only and network probes for all four data views.

## Conditions and communication

| Condition | Procedure |
|---|---|
| A | Three independent analysts freeze their submissions. A Supervisor synthesises them and can request one clarification from each analyst. Replies return through the Supervisor. |
| B | Three independent analysts freeze their submissions, receive one another's evidence, exchange challenges, then issue individual positions in a joint report. |
| C | The B procedure produces a frozen preliminary report. An Auditor can replay submitted code with its origin's permissions and issues criticisms. Analysts respond or revise, and a separate final report is saved. |
| D | One analyst independently investigates all tables with the same initial prompt, settings and call limit. |

The condition order is C, B, D, A, selected using the fixed seed. Each phase starts a fresh model context with its authorised submitted evidence. It does not inherit another condition's history. This also means later phases use evidence packets rather than an uninterrupted original conversation. All outgoing challenges are frozen before replies are delivered. The joint report retains each analyst's signed position, allowing unresolved disagreements. The Auditor verifies evidence and does not choose the final management recommendation.

Communication is limited to submitted reports, code and printed outputs. Every delivered packet is recorded, with bounded text in the model context and the copied evidence available to Python. A general service for arbitrary cross-fragment joins was deferred. This constraint can prevent integration even when an analyst asks an appropriate question and is a substantive limitation of the apparatus.

## Reproducibility and observable decisions

The archive stores exact prompts, visible replies, model settings and usage, scripts, execution arguments, outputs, errors, messages, initial freezes, pre-audit conclusions and final versions. Agent-authored rationales and observations are timestamped separately from system events. They are stated justifications. They do not expose private model reasoning.

Errors and attempted corrections remain in history. New phase directories preserve earlier submissions. Hash manifests permit integrity checking and expose changes after a run is sealed. The host researcher controls the archive, so this is not independently administered write-once storage. A separate backup should accompany the submission.

A claim register links each registered assertion, flags final-report claims and preserves initial and intermediate claims. It links each assertion to its author, phase, script and output. A real filename proves that an artifact exists. It does not prove that the calculation or interpretation is correct.

## Evaluation approach

The unit of replication is one run. This submission contains one run per condition and provides descriptive evidence. It does not estimate an average condition effect or support significance tests across architectures.

Evaluation examines numerical support, population and denominator choice, joins and aggregation, recognition of missing information, adoption of peer evidence, error propagation, audit validity and actual corrections. Re-executing a script tests repeatability. Independent calculations from untouched originals test selected claims using a separate implementation.

The reference calculations use review records and define a negative score as 1 or 2. They also retain thresholds 1 and 3 to support checks of alternative agent definitions. Delivery lateness is calculated separately using exact timestamps and calendar dates. Missing delivery timestamps form an explicit unknown group. Category and seller outputs label item/review weighting explicitly. These verification choices are documented in the reference files and were unavailable to the experimental agents.

## Observed experiment results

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


## Execution and resource use

Across the four configurations there were 83 local model calls and 56 Python executions, including 11 nonzero or limited executions. Reported inference totalled 113.2 minutes.

| Condition | Model calls | Python calls | Nonzero/limited Python calls | Incomplete phases |
|---|---:|---:|---:|---:|
| A | 18 | 14 | 1 | 0 |
| B | 27 | 18 | 4 | 0 |
| C | 32 | 19 | 6 | 0 |
| D | 6 | 5 | 0 | 0 |

| Condition | Local input tokens | Local output tokens | Reported inference minutes |
|---|---:|---:|---:|
| A | 46,719 | 15,076 | 21.1 |
| B | 73,093 | 23,499 | 37.6 |
| C | 132,373 | 32,898 | 47.5 |
| D | 14,794 | 4,570 | 7.0 |

Python failure counts record nonzero exits or exceeded limits. Errors caught and printed by a script can still exit zero; those require semantic review. Counts are generated by src/write_submission.py from actual model_returned and python_returned events. Output tokens include usage reported by Ollama when reasoning mode is enabled. The model runs locally; hosted model API charges are zero. The machine is an Apple silicon Mac with 16 GB of memory. Wall-clock gaps between events can exceed reported inference time and are not interpreted as compute-only cost. Hardware, electricity and researcher time are excluded. The three-analyst conditions use more total resources than D. C includes auditing and additional revision opportunities, and A includes a synthesiser. These are configuration differences, not controlled resource-equivalent treatments.

## Independently verified business evidence

This section reports researcher-side verification results. It must not be interpreted as a list of discoveries made by every agent.

Using scores 1-2, 14,575 of 99,224 review records are negative (14.69%). Among reviews linked to orders delivered after the estimated calendar date, 4,000 of 6,410 are negative (62.40%). For delivery on or before that date, the corresponding figure is 8,350 of 89,949 (9.28%).

The association is also present under a timestamp-based definition; the negative rate in its late group is 54.02%. The distinction matters because an estimate stored at midnight can classify delivery later that same day as late. Among review records with unknown delivery timing, 2,225 of 2,865 are negative (77.66%). Missing timing is not evidence that an order was late.

These quantities come from verification/groups.csv and verification/reference.json, produced by verification/study_reference.py. They retain each review as an observation and join it to one unique order. Multiple reviews for one order remain multiple records.

Management has grounds to investigate delivery reliability, promise-date definitions and the operational cases behind missing delivery timestamps. A useful next investigation would compare status, product mix, season and seller characteristics before assigning responsibility. This observational comparison does not establish that lateness alone caused a negative review. Order-level reviews also cannot straightforwardly attribute dissatisfaction to one product or seller in a multi-item order.

## What the experiment can and cannot establish

The study demonstrates a working codification of an open-ended task, with genuine access boundaries and inspectable evidence. An analyst can form hypotheses and produce its own code, while the infrastructure records what actually happened. Correct output, complete logging and a plausible explanation are distinct evaluation questions.

The model is small and local. Its results reflect this model, prompt, context budget and interaction protocol. Development tests exposed invented field names, failure to print observations, misuse of a proxy and incorrect interpretations of table grain. Prompt and controller repairs address these examples without guaranteeing analytical reliability.

There is one run per condition, no blind human scoring panel and no complete catalogue of all possible business insights. The full-information analyst and Auditor are fallible. Verification covers the claims explicitly adjudicated in the reviewed register; other assertions and proposed actions have not been exhaustively verified. Selection of priorities still requires judgement. Model prior familiarity with this public dataset cannot be ruled out. The generic supplied-view instructions did not fully spell out each complementary role's allocation, and the initial task added a file-discovery burden. Confusion about global availability and the baseline discovery failure therefore cannot be attributed solely to information fragmentation.

Further communication, larger contexts, repeated trials, a different model or a shared calculation service could change the results. Those possibilities require new controlled runs. This submission supports a bounded exploratory case study and a reusable apparatus.

## Researcher and developer roles

The researcher owns the question, scope and interpretation. Codex assisted with implementation, verification code and preparation of this report. Experimental analyst, Supervisor and Auditor outputs came from the separate local model runtime. Researcher-side reference results and adjudications were unavailable to those model contexts. The execution archive permits inspection of that distinction.

## Reproduction and deliverables

The source repository contains the standing instructions, research plan, preparation policy, prompts, study configuration, implementation and engineering tests. The data source and original checksums are recorded separately. Raw data and run archives are excluded from normal Git staging.

From the project checkout, start Docker and Ollama with the recorded model and worker image. Run python src/study.py using the project environment to create a fresh study directory. Run verification/study_reference.py with that directory, then src/write_submission.py with the same directory. PDF export uses ReportLab via the --pdf flag. Compare model and image digests before treating a new run as a repetition.

Submission files include this report, the generated claim index, actual resource totals and the reviewed claim decisions when available. The evidence bundle includes the study archive and source, without the original raw CSVs. The original dataset can be obtained from the publisher.

## References

Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., and Mordatch, I. (2023). Improving Factuality and Reasoning in Language Models through Multiagent Debate. https://arxiv.org/abs/2305.14325

Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., and Zhou, D. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. ICLR 2024. https://arxiv.org/abs/2310.01798

Olist. Brazilian E-Commerce Public Dataset. Kaggle. Dataset source and licence: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Project evidence. Study study-ce437b3a344140d4b98cd46589d38702. See protocol.json; each condition's final.md; C/pre-audit.md; phase manifests, messages and code; communications.jsonl; verification/reference.json and groups.csv; and the submission claim register.

Project implementation. src/study.py; src/run_analyst.py; src/check_isolation.py; verification/study_reference.py; prompts/analyst.md, supervisor.md and auditor.md; config/study.json.
