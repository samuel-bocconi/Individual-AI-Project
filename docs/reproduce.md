# Inspecting and reproducing the submitted case

## Read the evidence without model inference

From the repository root, using the controller environment described in README.md:

```sh
.venv/bin/python -B src/archive.py verify artifacts/scenario-evidence.zip
.venv/bin/python -B src/archive.py verify artifacts/validation-evidence.zip
```

The first archive contains both the interrupted original sample study and the shorter paired continuation. The second contains historical engineering/reference checkpoints. Verification checks archive manifests and nested execution seals.

To extract the submitted scenario evidence into the ignored results directory:

```sh
unzip -n artifacts/scenario-evidence.zip 'results/*' -d .
```

The command extracts only the run records and skips existing files. Use a fresh checkout for a clean evidence inspection. Study IDs are study-94c2e764b9194829bdc2c65219e783b6 and paired-31bfd26774994dd4811bcc681fadb9da.

Each phase includes the actual prompt requests, model responses, generated scripts, stdout/stderr, outcome and seal. Missing accepted reports are intentional records of failure. Source snapshots and runtime digests are recorded. Original absolute paths identify the producing machine; use archive-relative paths when inspecting elsewhere.

## Recreate the sample and benchmark

Obtain the original dataset and prepare the environment as described in README.md. Run src/sample_olist.py. It verifies source fingerprints and reconstructs the frozen selection. sample/order_ids.csv supplies the exact orders for an alternative analysis.

Open benchmark/human_benchmark.ipynb with the dependencies in benchmark/requirements-notebook.txt. Run all cells. Each execution saves a new output directory. The notebook and all submitted scenarios use preparation prep-59616ff6e2147d0b6b534e111d27ca4a. Run reports/check_sample.py for the original-CSV spot checks. That script also reads the extracted original Customer script to recover its exact keyword list.

## Run new experiments

src/experiment.py is the standard full workflow. Running it with the frozen preparation creates new contexts and a new study. It does not reproduce the shorter treatment schedule used for the submission.

The submitted adaptation can be repeated after extracting the parent study:

```sh
.venv/bin/python -B src/paired_sample.py study-94c2e764b9194829bdc2c65219e783b6
```

This reuses the saved initial investigations, runs D fresh, branches A/B and audits B's dossier as C. It creates a new directory. Its 39-minute alarm limits the controller inference section; setup and later verification add time. Local inference varies and new model outputs need checking.

No fresh-machine end-to-end reproduction has been performed. Matching a model tag alone does not ensure the recorded model digest. Hardware, runtime and generation variability can change results even with a fixed seed. The professor can instead analyse the exact sample using his own methods and compare definitions and claims directly.
