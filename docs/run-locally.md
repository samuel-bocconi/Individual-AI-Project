# Running without another development chat

The finished experiment uses local Ollama and Docker. It requires no model API key or provider inference credits. Start both apps. Keep the recorded Qwen3 8B model available and the olist-analyst:stage3 image built from worker/Dockerfile. Original CSVs and the verified restricted preparation must exist.

From the checkout run:

    .venv/bin/python -B src/finish_project.py

This creates a fresh study, independently computes reference values and generates a Markdown report plus a claim register. Each run has a unique directory. It does not invent verification verdicts for new agent claims. New claims require independent review before making a comparative claim about accuracy. The reference data stay outside agent permissions.

For the report PDF, use a Python environment containing ReportLab:

    python src/write_submission.py results/exploratory-submission/STUDY-ID --pdf

The Codex bundled Python on the researcher's Mac already contains ReportLab. Agent replies, scripts and actual outputs are in each condition's phase folder. Read communications.jsonl and the freeze manifests to inspect delivery timing and data separation. Scripts may be rerun through the same Docker launcher. A successful replay confirms repeatability; verify analytical meaning independently.

The study configuration supplies the question, model settings and limits. It uses Olist only. The report template and reference calculations target the primary dissatisfaction investigation. Additional questions are future work and may require revised reporting and verification.

## Starting from the evidence bundle on another computer

The bundle includes code, the measured study, the original preparation profile and expected source fingerprints. Raw CSVs, derived data copies and model weights are excluded; historical development-run records are included. Obtain the publisher's matching ZIP and nine CSVs, put them in data/raw/, and compare their hashes with the included profile. Install Python 3.14.6, Docker and Ollama. Create the controller environment, build the worker and obtain the model (downloads require network access):

    python3.14 -m venv --without-pip .venv
    docker build -t olist-analyst:stage3 -f worker/Dockerfile .
    ollama pull qwen3:8b

The tag alone does not guarantee the historical weights; compare the downloaded digest with the measured manifest. Worker dependencies are pinned in worker/Dockerfile. ReportLab is optional for PDF generation and is not required for analytical execution.

Run src/prepare_olist.py. It prints a new preparation ID while preserving all source bytes. Set preparation in config/study.json to that printed ID. This binds the configuration to the regenerated views. Then run src/finish_project.py. Model, image and source hashes must match the measured study before interpreting a new run as a repetition. A regenerated report keeps unreviewed claims pending. Historical source snapshots may reference removed stage-approval documents; use the current method/data guides for navigation. Development-run artifacts are retained in the evidence bundle.

If running repository-specific Git safeguard tests from an unpacked bundle, initialise a Git repository first or use the project checkout. The experimental runner itself uses source fingerprints and can operate without Git history.

## Rebuilding the submission evidence package

With the existing local results available, first move the current ZIP to a backup outside the submission folder if you want to preserve that export. The packager refuses to overwrite an existing ZIP. It does not call a model.

    .venv/bin/python -B src/package_submission.py results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702 --course

This packages current source, concise documentation, final course reports, the measured study, retained development/failed runs and verification outputs. It excludes data copies, model weights, credentials, caches, Git history and previous exports. The course checksums are refreshed. To regenerate the current course PDFs from the preserved results, run src/format_course_reports.py with a Python environment containing ReportLab. That report generator is specific to the recorded study and is not a general report for new experiments.
