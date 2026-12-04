# Running without another development chat

The finished experiment uses local Ollama and Docker. It requires no model API key or provider inference credits. Start both apps. Keep the recorded Qwen3 8B model available and the olist-analyst:stage3 image built from worker/Dockerfile. Original CSVs and the verified restricted preparation must exist.

From the checkout run:

    .venv/bin/python -B src/finish_project.py

This creates a fresh study, independently computes reference values and generates a Markdown report plus a claim register. Each run has a unique directory. It does not invent verification verdicts for new agent claims. New claims require independent review before making a comparative claim about accuracy. The reference data stay outside agent permissions.

For the report PDF, use a Python environment containing ReportLab:

    python src/write_submission.py results/exploratory-submission/STUDY-ID --pdf

The Codex bundled Python on the researcher's Mac already contains ReportLab. The submission review records the actual command used. Agent replies, scripts and actual outputs are in each condition's phase folder. Read communications.jsonl and the freeze manifests to inspect delivery timing and data separation. Scripts may be rerun through the same Docker launcher. A successful replay confirms repeatability; verify analytical meaning independently.

The study configuration supplies the question, model settings and limits. It uses Olist only. The report template and reference calculations target the primary dissatisfaction investigation. Additional questions are future work and may require revised reporting and verification.

## Starting from the evidence bundle on another computer

The bundle includes code, the measured study, the original preparation profile and expected source fingerprints. Raw CSVs, model weights and historical development-run directories are excluded. Obtain the publisher's matching ZIP and nine CSVs, put them in data/raw/, and compare their hashes with the included profile. Install a local Python 3.14.6 environment, Docker and Ollama. Build worker/Dockerfile and obtain the recorded model weights.

Run src/prepare_olist.py. It prints a new preparation ID while preserving all source bytes. Set preparation in config/study.json to that printed ID. This binds the configuration to the regenerated views. Then run src/finish_project.py. Model, image and source hashes must match the measured study before interpreting a new run as a repetition. A regenerated report keeps unreviewed claims pending. Historical development links in docs refer to the original project checkout.

If running repository-specific Git safeguard tests from an unpacked bundle, initialise a Git repository first or use the project checkout. The experimental runner itself uses source fingerprints and can operate without Git history.
