# The Blind Men and the Elephant

An exploratory Business Analytics project asking how fragmented information, communication and AI auditing affect autonomous analysis of Olist customer reviews. The researcher originated and oversaw the investigation; Codex supported engineering, verification and report preparation. Experimental agents ran separately using local Qwen3 8B through Ollama.

## Start here

1. Read the [analysis](submission/course-submission/analysis.pdf) and [verification/reflection](submission/course-submission/verification-and-reflection.pdf). Editable Markdown versions are alongside them.
2. Inspect the [reviewed claim register](submission/course-submission/claim-register.csv) and [resource usage](submission/course-submission/resource-usage.json).
3. Follow the [method and evidence guide](docs/experiment-method.md) to inspect actual code, model calls, messages and checks.

One exploratory run of each condition was completed. The results include real analyst and Auditor mistakes, a failed full-information discovery step, and separate original-data business calculations. They do not establish that one communication architecture is best.

## What to submit

The single final folder is **submission/course-submission/**. It contains two four-page reports, editable sources, the reviewed claims, resource totals, actual offline test output, checksums and **evidence-and-source.zip**. The ZIP contains current project code/documentation, measured and development-run evidence, verification outputs and the final reports. Raw CSVs, derived data copies, model weights, credentials, the virtual environment and Git history are excluded.

**Git alone does not include the experiment records:** results/ and ZIPs are deliberately ignored. Attach evidence-and-source.zip alongside the reports/repository when submitting. A complete copy of the local project additionally retains the original download and prepared restricted data. Obtain the publisher's dataset to reproduce on another computer; see the instructions below.

## Repository map

| Location | Contents |
|---|---|
| plan.md | Research question, original design and declared exploratory scope |
| config/ and prompts/ | Data allowlists, model/budget configuration and role instructions |
| src/ and worker/ | Preparation, isolated execution, orchestration, reports and packaging |
| tests/ | Offline regression tests and separately invoked synthetic prompt trials |
| verification/ | Independent source-data calculations and archive/claim checks |
| data/raw/ | Untouched original Olist ZIP and nine CSVs; excluded from Git/bundle |
| data/derived/restricted/ | Verified role views; excluded from Git/bundle |
| results/ | Actual measured, development and failed runs; included in evidence ZIP |
| submission/course-submission/ | Final reports and reviewer evidence |
| docs/ | Method, data guide, local instructions and concise development history |
| mistakes.md | Confirmed agent mistakes, detection methods and correction outcomes |
| AGENTS.md | Standing instructions for development; experimental prompts are in prompts/ |

## Checks and reproduction

Use the recorded Python 3.14.6 environment. The controller and offline tests use the standard library and Git; pandas/numpy are in the Docker worker. ReportLab is needed only for PDF export. No model is called by this offline test command:

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```

The latest result is [test-results.txt](submission/course-submission/test-results.txt). There are 25 tests. Actual isolation and frozen-study checks are recorded in the evidence archive; passing software tests does not establish analytical correctness.

Read [run-locally.md](docs/run-locally.md) for installing prerequisites, preparing the dataset and running a **new** study. New runs must be independently reviewed. The measured archive is results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/; it remains unchanged.

Stage-approval handoffs, superseded narrative drafts and duplicate technical exports were removed for submission. Original experimental reports, failures, prompt trials and source snapshots are retained. The [development record](docs/development-log.md) summarises the history without the approval correspondence. Further work awaits the researcher's office-hours review.
