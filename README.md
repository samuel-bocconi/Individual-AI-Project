# The Blind Men and the Elephant

Can AI analysts reconstruct a reliable business explanation when each sees only part of the evidence?

This project investigates factors associated with negative reviews in the Olist Brazilian e-commerce dataset. It compares restricted analysts working through a Supervisor, peer collaboration, collaboration with auditing, and one full-information analyst. Codex was used for implementation and documentation. Experimental agents ran separately through local Ollama using Qwen3 8B.

## Start here

| Submission | Contents |
|---|---|
| [Analysis — PDF](reports/analysis.pdf) | Question, design, benchmark findings, scenario results and experimental conclusions |
| [Verification — PDF](reports/verification.pdf) | Analytical and engineering errors, detection methods, correction ownership and unresolved outcomes |
| [Reflection — PDF](reports/reflection.pdf) | Lessons about research design, engineering, oversight, feasibility and future practice |
| [Executed benchmark notebook](benchmark/human_benchmark.ipynb) | Readable Python analysis with six figures and saved outputs |

Editable report sources are available as [Analysis](reports/analysis.md), [Verification](reports/verification.md) and [Reflection](reports/reflection.md). PDF hyperlinks have been removed. Supporting links are collected below.

## What was achieved

The benchmark and the submitted comparison use the **same frozen 5% sample of the original dataset's orders**. We selected 4,972 of 99,441 orders without looking at outcomes and retained their linked records, including 4,961 reviews, 5,723 items and 5,162 payments. All relevant geolocation records were retained by postal prefix, so each table was not independently sampled at 5%.

The benchmark found 740/4,961 negative reviews (14.92%). Among delivered orders with usable dates, negative-review rates were 64.67% for late deliveries and 9.06% for on-time deliveries. Restricting responses to those submitted on or after delivery reduced the rates to 22.99% and 9.05%. On-time deliveries accounted for 54.9% of all negative reviews. These patterns support investigating missed delivery promises and dissatisfaction with on-time multi-item orders.

| Scenario | Design | Observed sample outcome |
|---|---|---|
| 'A' | Three restricted analysts and a Supervisor | Report submitted, but available review evidence was not integrated |
| 'B' | Direct collaboration | Evidence transfer succeeded, but the final editor failed |
| 'C' | Collaboration, auditing and revision | Auditor and final editor failed, and revisions introduced a denominator error |
| 'D' | One full-information analyst | Report submitted, but its principal delivery percentage used duplicated item rows |

The submitted block was shortened under deadline pressure. Scenarios 'A'–'C' reused identical saved initial investigations, and 'C' audited the exact dossier from 'B'. Later output budgets were reduced and contributed to truncated responses. The comparison is one exploratory paired case with unequal resources and incomplete outputs. It cannot establish a general ranking or the effect of a functioning audit. Earlier full-dataset runs used a different procedure and are development history.

## Evidence and supporting links

| Material | Purpose |
|---|---|
| [Benchmark guide](benchmark/README.md) | Definitions, methods, notebook environment and output tables |
| [Current notebook tables and provenance](benchmark/notebook-results/notebook-20261206T142256Z-ecc711/manifest.json) | Saved inputs, versions, seed and output fingerprints |
| [Scenario comparison](reports/sample-comparison.md) | Detailed interpretation and limitations |
| [Original 'A'](reports/scenario-A.md), [Original 'B'](reports/scenario-B.md), [Original 'C'](reports/scenario-C.md), [Original 'D'](reports/scenario-D.md) | Unedited agent outputs, including missing-report notices |
| [Pre-audit dossier for 'C'](reports/scenario-C-pre-audit.md) | Exact preliminary material inherited from 'B' |
| [Earlier full-dataset reports and metadata](reports/historical-full-data.json) | Selected historical evidence cited in Analysis |
| [Technical mistake register](mistakes.md) | Errors and fixes across development and research runs |
| [Original-data recount code](reports/check_sample.py) and [results](reports/sample-checks.json) | Independently recalculate specified counts from original sampled records |
| [Submitted claim and citation register](reports/scenario-claims.csv) | Claims and literal checks against cited stdout |
| [Resource totals](reports/sample-resources.csv) | Shared initial work and incremental scenario calls, tokens and tool usage |
| [Benchmark claim register](benchmark/results/reference-accc5624208f/claim-register.csv) and [verification](benchmark/results/reference-accc5624208f/verification.json) | Supporting original-data calculations |
| [Frozen order IDs](sample/order_ids.csv) and [sample manifest](sample/manifest.json) | Exact input selection for reproduction or an alternative analysis |
| [Scenario execution archive](artifacts/scenario-evidence.zip) | Actual prompts, model responses, code, tool outputs, communications and seals |
| [Engineering evidence archive](artifacts/validation-evidence.zip) | Historical development and synthetic tests, excluded from business findings |
| [Historical validation summary](artifacts/validation-summary.json) and [test record](artifacts/tests.txt) | Scope and outcomes of prior checks |

Forty-nine offline tests passed. The supporting benchmark passed 892 numerical/sample checks and the notebook passed 410 comparisons. Actual sample access probes passed for all four views. These results validate specified mechanisms and calculations. They do not certify every agent conclusion. The notebook and supporting reference were prepared with the same development assistant, limiting independence.

## Roles and controls

| Label | Access or responsibility |
|---|---|
| Customer | Customer data analyst with customers, reviews and an order/customer bridge |
| Logistics | Logistics data analyst with orders, delivery dates and fulfilment information |
| Commercial | Commercial data analyst with items, products, sellers, prices, freight and payments |
| Supervisor | Requests clarification and synthesises submitted evidence |
| Auditor | Checks released evidence and calculations and requests corrections |
| Full | Analyst with all relevant tables in the selected preparation |

Analysts share a core prompt, model and tool capabilities. They choose their methods within the exploration, cleaning, feature engineering, analysis, communication, verification, revision and reporting workflow. Docker restricts raw-data access, disables worker networking and exposes authorised evidence read-only. Requests and published tables follow controller-enforced routes.

System logs record observable actions separately from agent-authored decisions. Initial submissions and pre-audit conclusions are frozen, corrections are appended, and new runs receive new directories. Numerical claims require checking against code and actual outputs.

## Setup

The tested controller uses Python 3.14.6 with no third-party packages. Experimental execution also requires Docker and Ollama. From the repository root on a POSIX host:

```sh
python3.14 -m venv --without-pip .venv
docker build -t olist-analyst:current -f worker/Dockerfile .
ollama pull qwen3:8b
.venv/bin/python -B -m unittest discover -s tests -v
```

Obtain the nine CSVs and matching original ZIP from the [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Place them in data/raw/ and name the archive olist.zip. The dataset is licensed CC BY-NC-SA 4.0. Original files are excluded from Git and remain untouched. Selected Olist fields occur in derived evidence and retain dataset attribution.

Start Docker and Ollama, then prepare and verify the frozen sample:

```sh
.venv/bin/python -B src/sample_olist.py
.venv/bin/python -B src/experiment.py --preparation prep-59616ff6e2147d0b6b534e111d27ca4a --preflight
```

To inspect the benchmark, open the saved notebook. To execute it, follow [its environment instructions](benchmark/README.md). To inspect or repeat the submitted shortened case, follow [reproduction instructions](docs/reproduce.md). That case uses src/paired_sample.py and requires its archived parent investigations.

The standard workflow can start a new four-condition study:

```sh
.venv/bin/python -B src/experiment.py --preparation prep-59616ff6e2147d0b6b534e111d27ca4a
```

It creates new results under the fuller schedule and differs from the submitted shortened case. Local inference may take hours. Runtime/model digests are recorded because tags and outputs can change. Fresh-machine end-to-end reproduction remains untested.

Both evidence bundles can be verified without model inference:

```sh
.venv/bin/python -B src/archive.py verify artifacts/scenario-evidence.zip
.venv/bin/python -B src/archive.py verify artifacts/validation-evidence.zip
```

## Repository guide

| Location | Contents |
|---|---|
| reports/ | Submission PDFs, editable sources, original outputs and comparison checks |
| benchmark/ | Executed notebook, current tables and supporting calculation/verification code |
| src/ | Data preparation, restricted execution, evidence routing, runners and archive verification |
| config/ and prompts/ | Question, budgets, data permissions and shared/role instructions |
| sample/ | Frozen selection and source fingerprints |
| tests/ | Offline regressions and explicitly invoked live engineering checks |
| worker/ | Pinned Docker worker environment |
| artifacts/ | Compressed execution evidence and historical validation records |
| docs/ | Method, reproduction instructions and concise development history |
| data/ and results/ | Local original data, prepared views and expanded runs, excluded from Git |

[Research design](plan.md) · [Method](docs/method.md) · [Development history](docs/development.md) · [Development instructions](AGENTS.md)
