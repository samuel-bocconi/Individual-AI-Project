# The Blind Men and the Elephant

Can AI analysts reconstruct a reliable business picture when each sees only part of the data?

This Business Analytics research project takes its inspiration from the parable of the blind men and the elephant. Three AI analysts receive different parts of the Olist Brazilian e-commerce dataset. They investigate the same question independently, then exchange findings under different communication rules. A fourth configuration gives one analyst all the information.

The research question is: **how do information fragmentation, communication structures and AI auditing affect the accuracy and reliability of autonomous business analytics?** The business investigation asks: **what factors are associated with negative customer reviews, and what should Olist management prioritise investigating or improving?**

The researcher developed the question, oversaw the design and directed verification. Codex supported implementation, checking and report preparation. The experimental agents ran separately through local Ollama using Qwen3 8B. Codex was not an experimental agent.

## How the experiment works

Customer, Logistics and Commercial Analysts receive different permitted tables and columns. They share the same core analytical instructions, model and tools. Each chooses its own features, hypotheses, Python code and analytical methods. Docker enforces data access restrictions outside the model. Shared identifiers allow findings about the same orders to be exchanged.

| Condition | Information and communication |
|---|---|
| A: centralised | Three analysts submit independent findings to a Supervisor, which synthesises the conclusion and can request clarification. Analysts do not communicate directly. |
| B: decentralised | Three analysts exchange findings, challenge one another and produce final positions. Disagreement is retained. |
| C: decentralised with audit | B's process is followed by an Auditor review and an opportunity to correct the analysis. Preliminary and final conclusions are preserved separately. |
| D: full information | One analyst investigates all nine tables independently, without a Supervisor or Auditor. |

The workflow is explore, clean, engineer features, analyse, communicate/synthesise, verify, revise and report. The analytical choices remain open. System logs preserve observable actions and tool results separately from agents' stated decisions; they do not claim to record private model reasoning.

## Current results and limits

One exploratory run of each condition has been completed. The records contain genuine analyst errors, an incorrect Auditor criticism and a full-information analyst that failed to discover the available files. Communication corrected one percentage but also propagated unsupported claims. These observations do not establish which architecture is best: there is only one run per condition, different agent-selected outcome definitions, unequal total resources and a failed baseline discovery step.

Separately implemented checks against original Olist data found a substantial descriptive association between late delivery and negative reviews. These researcher-side findings are distinguished from agent discoveries. The analysis is observational and does not establish causation. Verification was Codex-assisted and unblinded; neither the Auditor nor the checking code is treated as infallible.

## A guide for readers

| To understand… | Start with… |
|---|---|
| The business analysis and experiment outcomes | [Analysis](submission/course-submission/analysis.md), also available as [PDF](submission/course-submission/analysis.pdf) |
| How claims were checked and what the failures taught us | [Verification and reflection](submission/course-submission/verification-and-reflection.md), also available as [PDF](submission/course-submission/verification-and-reflection.pdf) |
| The research design and declared scope | [Research plan](plan.md) and [experiment method](docs/experiment-method.md) |
| The tables, relationships and restricted views | [Data guide](docs/data-guide.md) and [column allowlists](config/olist-views.json) |
| The evidence behind particular claims | [Reviewed claim register](submission/course-submission/claim-register.csv) and [mistake register](mistakes.md) |
| How to run the system | [Local setup and reproduction instructions](docs/run-locally.md) |
| Development choices, tests and unresolved problems | [Concise development record](docs/development-log.md) |

## Repository map

| Location | Purpose |
|---|---|
| config/ | Question, model settings, resource limits and data-access policy |
| prompts/ | Shared analyst instructions and separate Supervisor/Auditor instructions |
| src/ | Data preparation, autonomous execution, communication, reporting and packaging |
| worker/ | Docker environment for isolated Python execution |
| tests/ | Offline regression tests and separately invoked synthetic prompt trials |
| verification/ | Independent calculations and checks of analytical claims and archive integrity |
| results/ | Actual execution records, submitted findings and independent verification outputs |
| submission/course-submission/ | Final reports, reviewed claims, resource totals, test output and checksums |
| docs/ | Method, data guide, reproduction instructions and development history |
| data/raw/ | Untouched original Olist ZIP and nine CSVs, obtained separately |
| data/derived/restricted/ | Prepared per-role views generated from the originals |
| AGENTS.md | Standing development instructions; experimental agents receive prompts/ instead |

## Inspecting the evidence

The completed study is in [results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/](results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/).

Within that folder, A/ through D/ contain initial findings, subsequent phases and final reports. Phase folders preserve model requests and visible responses, generated Python, actual stdout/stderr, execution events and decision records. communications.jsonl records evidence exchange; C/pre-audit.md preserves the preliminary conclusion. The verification/ subfolder contains original-data reference calculations and claim reviews. Manifests, source snapshots and hash seals support checks that the original records remain unchanged.

To inspect a result, find its row in claim-register.csv, open the cited phase/script/output, then compare it with the independent reference and review explanation. The register includes successive versions and repeated assertions: its 51 rows are not 51 errors or independent observations.

## What Git includes

The frozen completed study, its preparation records and report calculation facts are eligible for version control. New run folders and most development runs are ignored by default to avoid mixing changing outputs with the fixed research record. Raw/derived datasets, model weights, credentials, the local environment and ZIP exports remain excluded.

The local **evidence-and-source.zip** in submission/course-submission/ includes current code, documentation, the completed study and retained development/failed attempts. It is an additional submission/backup artifact and is not stored in Git. Attach it if submitting the full development history. The primary study evidence is also directly browsable in the repository once these changes are committed. Unpacking the ZIP provides the additional development records referenced in the reflection.

## Running checks or a new investigation

The recorded controller environment is Python 3.14.6. Offline tests use the standard library and Git; they do not call a model. From an environment created as described in the local instructions:

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```

[Saved test output](submission/course-submission/test-results.txt) records 25 passing tests. [Cleanup integrity checks](submission/course-submission/cleanup-checks.json) confirm the data, frozen experiment and final reports were unchanged during repository cleanup. Software tests establish specific engineering properties, not the correctness of every analytical conclusion.

Running a new experiment additionally requires Docker, Ollama, the recorded model and the original Olist dataset. Follow [run-locally.md](docs/run-locally.md); each execution creates a fresh run and its new claims need independent verification. Repetitions and secondary Olist questions remain future work.

## Dataset

[Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), published under CC BY-NC-SA 4.0. Original files are not redistributed in Git or the evidence ZIP. Exact source fingerprints and preparation diagnostics are retained with the preparation records.
