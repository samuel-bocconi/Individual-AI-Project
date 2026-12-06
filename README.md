# The Blind Men and the Elephant

Can AI analysts reconstruct a reliable business picture when each sees only part of the data? This project investigates how fragmented information, communication and AI auditing affect autonomous business analytics using Olist Brazilian e-commerce data.

The business question is: **what factors are associated with negative customer reviews, and what should Olist management prioritise investigating or improving?** The researcher originated the question and oversees design and verification. Codex is an implementation/checking tool; experimental agents run separately on local Qwen3 8B through Ollama.

## Experiment

| Condition | Information and communication |
|---|---|
| A | Three restricted analysts submit findings to a Supervisor; clarification is routed through it. |
| B | Three restricted analysts exchange evidence, challenge findings and draft/review a shared conclusion. |
| C | B's process plus an Auditor, correction opportunity and separate final synthesis. |
| D | One analyst receives all relevant tables, without collaboration or audit. |

Analysts share a core prompt, model and tools. They choose their features, hypotheses, cleaning and methods within an explicit Explore → Clean → Engineer → Analyse → Communicate/Synthesise → Verify → Revise → Report workflow. Docker enforces initial data boundaries. Later information exchange uses controlled, order-linked feature releases. Conclusions are observational; agreement or successful code execution is not proof of correctness.

## Status and reading order

The current evidence interface supports bounded requests, Python-generated table publication and loading by delivered table ID. Forty-four offline tests pass. Actual Docker checks cover four data boundaries, released-table integration, unknown-ID rejection and fixed-snapshot replay. Guided local-model tests demonstrate peer requesting/publication and a correct tiny descriptive comparison, Supervisor loading of two requested tables with an incomplete comparison, and correct handling of absent satisfaction. These are engineering checks, not Olist scenario results.

Analytical reliability remains unconfirmed: an earlier known-answer numerical test failed, and actual trials retain false absence claims, incomplete releases and weak checking. Read [the validation summary](artifacts/validation-summary.json), [the method](docs/method.md), [the research plan](plan.md), and [technical mistakes](mistakes.md). The [development record](docs/development.md) explains earlier work and corrections. No Olist subsample, researcher benchmark or new main A-D block has started. The retired implementation/reports are backed up outside this checkout.

## Repository map

| Location | Responsibility |
|---|---|
| src/experiment.py | Main execution entry point and condition orchestration |
| src/runtime.py, protocol.py, evidence.py | Local model/Python execution, authorised communication and evidence validation |
| src/prepare_olist.py, isolation.py | Verified data preparation and worker boundaries |
| src/archive.py | Compressed evidence export and hash/seal verification |
| config/ and prompts/ | Research inputs, limits, table permissions and role instructions |
| tests/ | Offline regressions and explicitly invoked synthetic/live-model checks, including guided sharing usability |
| artifacts/ | Readable validation summary, tests and one compressed audit bundle |
| benchmark/ | Reserved for the approved researcher/Codex analysis and its outputs |
| reports/ | Reserved for analysis, technical verification and personal reflection |
| data/raw/ and data/derived/ | Untouched originals and generated views; local, excluded from Git |
| results/ | Expanded run records; local, excluded from Git |

Detailed logs are **preserved in the evidence ZIP**, not spread across thousands of Git files. Final benchmark and research outputs will be directly readable in their folders. A compressed bundle is a packaging choice, not a substitute for verification.

## Setup and execution

Use Python 3.14.6 (the recorded controller environment), Git, Docker and Ollama. On a POSIX host:

```sh
python3.14 -m venv --without-pip .venv
docker build -t olist-analyst:current -f worker/Dockerfile .
ollama pull qwen3:8b
.venv/bin/python -B -m unittest discover -s tests -v
```

Start Docker and Ollama before live checks. The model tag can change; compare recorded model/image digests when repeating a run. Native macOS/Linux are the tested/intended controller interfaces; Windows requires an appropriate POSIX environment. The local model and worker depend on available memory. Model inference needs no provider API key, but consumes local compute.

Obtain the nine CSVs and their matching original ZIP from the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), and place them in data/raw/ with the archive named olist.zip. Original files are never modified. The dataset is published under CC BY-NC-SA 4.0; it is not redistributed here.

```sh
.venv/bin/python -B src/prepare_olist.py
.venv/bin/python -B src/experiment.py --preparation PREP-ID --preflight
```

Preparation prints its verified PREP-ID. Use that actual value. Preflight checks hashes and runtime metadata without inference. config/experiment.json deliberately has no default preparation: inputs must be selected explicitly. After the research block is approved, run all conditions or one separately:

```sh
.venv/bin/python -B src/experiment.py --preparation PREP-ID
.venv/bin/python -B src/experiment.py --preparation PREP-ID --condition C
```

Each execution gets a fresh directory, contexts, source snapshots, actual model/tool records and usage totals. New outputs require independent checking; the runner does not manufacture verified conclusions. The professor can use the same eventual sample with a different method: its exact IDs, extraction rules and definitions will accompany it.

## Engineering and audit checks

Offline tests do not invoke a model. The commands below explicitly exercise the local services:

```sh
# Actual Docker boundaries and feature integration; synthetic data, zero model calls.
.venv/bin/python -B tests/check_isolation.py
# Actual local-model synthetic numerical and missing-outcome trials.
.venv/bin/python -B tests/validate.py
# Guided local-model evidence request/publication/loading trials.
.venv/bin/python -B tests/validate_sharing.py
# Actual local-model synthetic communication/audit trial.
.venv/bin/python -B tests/validate.py --flow
```

All synthetic outputs are excluded from Olist findings. See artifacts/validation-summary.json and artifacts/tests.txt for the completed checkpoint. Verify the bundled record with:

```sh
.venv/bin/python -B src/archive.py verify artifacts/validation-evidence.zip
```

An AI Auditor is fallible. Verification compares claims with original data, executed outputs and separately checked calculations. The final submission will separate scenario analysis, technical errors/corrections and personal reflection. One run per condition cannot establish a general architecture ranking.
