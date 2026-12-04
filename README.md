# The Blind Men and the Elephant

A university research project investigating how fragmented information, communication and auditing affect AI business analysis. The original Olist data and restricted views are prepared. See the [Stage 2 review](docs/stage-2.md) for the dataset inventory, data-quality findings and verified worker isolation.

Start with [the research plan](plan.md), [the development log](docs/development-log.md) and [the approved architecture](docs/stage-0.md). Standing instructions for developers are in [AGENTS.md](AGENTS.md).

The [Stage 3 review](docs/stage-3.md) documents the first local autonomous analyst, its verified results, failed attempts, and instructions to repeat the run.

## Repeat the foundation check

From the repository folder on the researcher's Mac:

```sh
/opt/anaconda3/bin/python3.14 -m venv --without-pip .venv
.venv/bin/python -m unittest discover -s tests -v
git status --short --branch
```

On another computer, use Python 3.14.6 to create the environment. The foundation uses the Python standard library and Git. No packages, credentials, data downloads or model calls are needed for these checks.

## Where work belongs

| Location | Purpose |
|---|---|
| config/ and prompts/ | Future experiment settings and shared agent instructions |
| data/raw/ | Untouched original download contents |
| data/derived/restricted/ | Future per-role data extracts |
| src/ and tests/ | Implementation and engineering checks |
| results/ | Local run archives including logs, transcripts and claim registers |
| verification/ | Independent verification methods |
| docs/ and mistakes.md | Stage handoffs, decisions and confirmed mistakes |

Git ignores research data, run outputs and common credential files. This protects ordinary Git staging. Access controls for experimental workers and backups for the research archive belong to later stages.

Review the [analyst repairs and fresh synthetic checks](docs/analyst-repair-review.md) before approving Stage 4. The current controller preserves evidence warnings for independent review.

## Completed submission package

See [the completion review](docs/completion-review.md) and [the final report](submission/study-ce437b3a344140d4b98cd46589d38702/report.md). The same folder contains report.pdf, claim-register.csv, resource-usage.json and the evidence/source ZIP. Read [local reproduction instructions](docs/run-locally.md) to create another run without a development chat. The measured study is exploratory with one run per condition; it includes real analytical failures and independent verification.

## Course-facing first-person reports

The latest course format is [the analysis](submission/course-submission/analysis.md) and [the verification/reflection record](submission/course-submission/verification-and-reflection.md). PDF versions are in the same folder. Original experimental outputs and the technical report are preserved.
