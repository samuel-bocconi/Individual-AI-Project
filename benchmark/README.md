# Human-readable Olist benchmark

**Start with [human_benchmark.ipynb](human_benchmark.ipynb).** This is the primary researcher-led benchmark: a self-contained, executed notebook that calculates the analysis directly from the frozen sample. It has 25 cells and six figures, with short explanations around the code. It is not a wrapper around the earlier analysis script.

The notebook follows a natural analytical sequence:

1. Load libraries/tables and inspect their sizes, grain, missingness and repeated reviews.
2. Explore review scores, then aggregate items/payments and engineer interpretable order features.
3. Examine delivery, review timing, order status, complexity, price/freight and common categories through tables and charts.
4. Check uncertainty/denominators, answer the business question and state investigation priorities and limitations.
5. Cross-check calculations and save a reproducible output record.

The reader-facing interpretation uses first-person methodological language, but it does not claim that Samuel has already manually verified the results. Codex assisted implementation; researcher review is pending. No A-D scenarios or model calls run from this notebook. It is a fallible reference, not an independent human ground truth.

## Open and run

The saved notebook already includes its charts, tables and actual execution outputs. Open it in Jupyter or a notebook-capable editor. For a fresh run, put the original Olist ZIP/nine CSVs in data/raw/ and run src/sample_olist.py from the repository root to regenerate/verify the committed sample. Open the notebook from this repository or its benchmark folder, select the appropriate Python kernel, then restart and run all cells.

This machine's existing Anaconda environment was used; no installation or change to the agents' environment was needed. Tested versions are in requirements-notebook.txt. On another machine, an optional separate environment can be prepared from the repository root:

```sh
python3.14 -m venv .venv-notebook
.venv-notebook/bin/python -m pip install -r benchmark/requirements-notebook.txt
.venv-notebook/bin/python -m ipykernel install --prefix .venv-notebook --name olist-benchmark --display-name "Olist benchmark"
```

Select that environment/kernel in your notebook editor. These installation commands are a reproduction option; this checkpoint tested execution in the existing Anaconda environment rather than a fresh installation. The controller's .venv and Docker worker libraries remain unchanged. Notebook pandas/NumPy versions differ from the experimental worker, and are explicitly recorded.

The notebook calls [notebook_record.py](notebook_record.py) to save the join audit, tables and verification results. Each full execution creates a new benchmark/notebook-results/notebook-* directory; earlier outputs are not overwritten. The current [tables and provenance](notebook-results/notebook-20261206T142256Z-ecc711/manifest.json) include 410 successful numerical comparisons. [Associations](notebook-results/notebook-20261206T142256Z-ecc711/associations.csv), [timing contrasts](notebook-results/notebook-20261206T142256Z-ecc711/contrasts.csv), [complexity/delivery table](notebook-results/notebook-20261206T142256Z-ecc711/complexity-delivery.csv), and [verification](notebook-results/notebook-20261206T142256Z-ecc711/verification.csv) support the displayed figures and conclusions. Figures are embedded in the notebook rather than duplicated throughout the repository.

## Supporting original-data checks

The earlier [SQL/standard-library reference](results/reference-accc5624208f/report.md), [claim register](results/reference-accc5624208f/claim-register.csv), analyse.py and verify.py remain as supporting numerical checks, not the primary human-readable benchmark. Their [892 original-data/sample checks](results/reference-accc5624208f/verification.json) use separate CSV/dictionary/Decimal calculations. The notebook only reads those result tables at its final verification stage, after completing its own pandas analysis. The notebook's complexity-by-delivery chart is an additional exploratory view; neither implementation establishes causality.

To regenerate that supporting reference, run benchmark/analyse.py and then benchmark/verify.py with the new result directory it prints. Verification is write-once. For the professor's own-method analysis, use sample/order_ids.csv, sample/manifest.json and the unchanged original CSVs; no benchmark conclusions are included in the prepared sample data.

## Comparing scenarios with the benchmark

Compare definitions/populations before comparing numbers. Check a scenario's raw-data claim through its code/output, not simply whether it matches this report. Record correct findings, unsupported claims, omissions, unresolved gaps and valid alternatives separately. Verify novel agent insights absent from this benchmark. Assess whether integrations truly require multiple views, whether errors spread, and whether C's criticisms/revisions are correct. A changed cohort or defensible alternative method is not automatically an error. This benchmark does not exhaust review text, distance, seller effects or every multivariate explanation.

The reference is retrospective and exploratory. Secondary tables are descriptive without multiple-testing adjustment; coarse year/region standardisation is not causal control. Order-cluster bootstrap uncertainty concerns the observed data, not variation across AI runs. The same Codex assistant authored both calculation implementations, so independently written code does not imply independent judgement. Researcher review and the professor's own method remain valuable.

Data attribution: Olist Brazilian E-Commerce Public Dataset, CC BY-NC-SA 4.0, linked from the main README. Source/selection hashes and code versions are in the manifests. Superseded benchmark drafts are preserved in audit evidence and external backup, rather than maintained as competing references in this folder.
