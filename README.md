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

The outcome-blind **5% order sample and researcher-led benchmark are ready for review**. It contains **4,972 orders, 4,961 review records, 5,723 items and 5,162 payments**. Repeated records remain intact. The linked geolocation table retains 480,897 records: this is an order sample, not a separate 5% sample of every table.

Read [the benchmark guide](benchmark/README.md), [the executed human-benchmark notebook](benchmark/human_benchmark.ipynb), [the claim register](benchmark/results/reference-accc5624208f/claim-register.csv), and [verification results](benchmark/results/reference-accc5624208f/verification.json). All **892 numerical/sample-preservation checks** and **49 offline tests** passed. Four actual sample data mounts and synthetic coverage/loader/replay checks passed. **A deadline-limited paired A-D comparison has now finished. A and D submitted reports; B and C lack accepted final syntheses.** Read [the comparison](reports/sample-comparison.md), [original scenario outputs](reports/scenario-A.md), [resource totals](reports/sample-resources.csv) and [technical errors](mistakes.md). The common initial reports were reused across A/B/C and C audited B’s exact dossier. The reduced output budget caused report/audit failures, which are preserved in the evidence archive. The primary benchmark is now a 25-cell executed notebook with six figures and 410 successful cross-checks against that supporting reference. Researcher review remains pending; Codex assisted implementation, and this is not an independent human ground truth.

The shared agent interface now shows release coverage, low-cardinality group counts and losses on both sides of standard pandas merges. These are non-blocking diagnostics; they do not choose an analytical method or certify an association. Historical agent errors remain in [mistakes.md](mistakes.md); the benchmark does not establish agent reliability. The [method](docs/method.md), [research plan](plan.md), [development record](docs/development.md) and [validation summary](artifacts/validation-summary.json) describe scope and limitations.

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
| sample/ | Frozen order IDs, source fingerprints and exact extraction rules |
| benchmark/ | Executed human-readable notebook, its saved tables, and supporting original-data reference/checking code |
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

Obtain the nine CSVs and their matching original ZIP from the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), and place them in data/raw/ with the archive named olist.zip. Original files are never modified. The dataset is published under CC BY-NC-SA 4.0; original raw CSVs are excluded from Git. Derived outputs and the compressed benchmark feature trace contain selected Olist fields and retain dataset attribution/licence in the manifests.

```sh
.venv/bin/python -B src/sample_olist.py
.venv/bin/python -B src/experiment.py --preparation prep-59616ff6e2147d0b6b534e111d27ca4a --preflight
```

sample/manifest.json records the frozen preparation ID. The sampler regenerates missing local views from the original CSVs, or verifies an existing exact preparation; it never redraws the sample because outcomes look inconvenient. src/prepare_olist.py remains the full-data preparation utility. Preflight checks hashes and runtime metadata without inference. config/experiment.json deliberately has no default preparation: inputs must be selected explicitly. After the research block is approved, run all conditions or one separately:

```sh
.venv/bin/python -B src/experiment.py --preparation PREP-ID
.venv/bin/python -B src/experiment.py --preparation PREP-ID --condition C
```

Each execution gets a fresh directory, contexts, source snapshots, actual model/tool records and usage totals. New outputs require independent checking; the runner does not manufacture verified conclusions. The professor can use the same sample with a different method: sample/order_ids.csv and sample/manifest.json define its exact inputs. The benchmark code/results are separate and are never supplied to agents.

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
