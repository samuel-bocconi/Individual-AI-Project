# Stage 3 review • one local analyst

**3 December 2026. Development run only.** A fresh Customer Analyst investigated review completeness using its restricted Olist files. Qwen3 8B ran through the installed Ollama app. The controller sent the question, role-visible filenames, instructions and actual tool feedback. The model chose and wrote the Python. The raw originals, verification results and earlier runs remained outside its context.

## Inspect the evidence

1. Read the [agent’s original report](../results/development/analyst-6b30d24c85834024b19c68cc8910ed80/report.md).
2. In [the decision log](../results/development/analyst-6b30d24c85834024b19c68cc8910ed80/decisions.jsonl), trace how the first counts led to a second calculation of percentages and then an order-level check. The [system events](../results/development/analyst-6b30d24c85834024b19c68cc8910ed80/events.jsonl) distinguish requests, actual executions, errors and model-stated reasons. Each model call retains the exact request, visible reply and token usage.
3. Compare [the agent’s second script](../results/development/analyst-6b30d24c85834024b19c68cc8910ed80/step-02.py) and [its output](../results/development/analyst-6b30d24c85834024b19c68cc8910ed80/step-02.stdout) with the [independent counts](../results/development/stage3-check-kjJVvd/verification.json). The researcher-side [verification script](../verification/review_completeness.py) used the original ZIP and a standard-library CSV reader.
4. Read the [reviewed claim register](../results/development/stage3-check-kjJVvd/reviewed-claims.csv) for the status of the report’s numbers and interpretations. It supplements the analyst’s original claim list; it leaves the report intact.

## Results and limitations

Of 99,224 review records, 58,247 have an empty message and 87,656 have an empty title. The analyst reported 58.70% and 88.34%, respectively. The independently calculated percentages match at two decimal places. Counting whitespace-only text as missing raises the message figure to 58.73%. All 98,673 distinct reviewed order IDs also match. These denominators apply to recorded reviews or reviewed orders as indicated. The analyst did not measure coverage against all orders, although its view contained the order IDs. The independent calculation found 768 orders with no review.

The order-level analysis printed a small sample. It supports the existence of orders with both fields empty; that sample cannot establish their prevalence or explain why customers left fields empty. The report's suggestion about imputation would require justification before use. The original claim register omitted the distinct-order number, which the researcher-side register explicitly checks. See [mistakes.md](../mistakes.md).

The final run completed four local model calls and three short-lived Docker Python processes in about 80 seconds. Ollama recorded 4,843 cumulative input tokens, 1,510 output tokens and approximately 6.19 GB loaded model size. Individual model requests took about 14–30 seconds. macOS reported 18–71% system-wide memory free at call starts. These are point samples. They do not measure peak memory. Local inference incurred zero provider fees. See the run manifest and events for exact settings and times.

Two prior development attempts exhausted their call budgets. In the first the model repeatedly omitted runnable code. In the second it recovered from a guessed input filename, then repeatedly submitted invalid evidence references. Both incomplete archives remain under results/development. The final protocol separates execution and reporting forms, provides the authorised filenames, and restricts citation fields to actual successful steps. It requests a report after three successful Python steps. Those limits suit this small engineering test; later experiments need a separately reviewed budget. One completed run establishes feasibility. It does not estimate reliability across new questions or seeds.

## What was implemented and tested

- [Configuration](../config/stage3.json) supplies the question, role, model, preparation ID, seed and limits. [Archived instructions used in this run](../results/development/analyst-6b30d24c85834024b19c68cc8910ed80/source/analyst.md) set evidence requirements. The [controller](../src/run_analyst.py) archives a unique run, validates its inputs and preserves generated scripts and execution output. On incomplete runs it records the failure. A hash manifest allows local integrity checking; the host researcher controls the archive. Keep a separate backup for retention.
- [Worker image](../worker/Dockerfile) pins the Stage 2 Python image and analytics packages. The controller reuses the Stage 2 Docker command with one verified read-only role mount, private temporary space, no network and limited resources. The new image passed the [four-role isolation test](../results/development/prep-54f2314fb29c4b91876c7a193bbeffe7/isolation-4fc3a56b7daf4430b594be089bf66cb4.jsonl). Files in scratch are disposable. The supported research-output interface in this stage is stdout and stderr.
- Fourteen automated tests passed, including five new tests for missing decision details, invalid citations, real Python errors, limits and incomplete-run sealing. [Test evidence](../results/development/stage3-check-kjJVvd/tests.txt). The separate [replay check](../verification/replay_stage3.py) verified the sealed run and reproduced stdout and stderr byte for byte for all three scripts. [Replay results](../results/development/replay-64f36fd4c1f3440fa1e1c11b824dcc66/replay.json).
- Important model limitations remain visible. Successful execution cannot validate an interpretation. A filename check cannot catch a claim omitted from the register. A seed cannot guarantee identical model output on another machine. The system retains observable messages and explanations only.

## Repeat the engineering run

From the checkout, start Ollama and Docker Desktop. Ensure the local qwen3:8b model is available. The final development run used Ollama 0.40.19. Compare model and image digests with the original manifest before comparing results.

```sh
docker build -t olist-analyst:stage3 worker
.venv/bin/python -B -m unittest discover -s tests -v
.venv/bin/python -B src/run_analyst.py
```

Each invocation creates a new run under results/development. To check a run, pass its directory to verification/replay_stage3.py. To recalculate original-data counts, pass the preparation's profile.json to verification/review_completeness.py.

Next proposed milestone is Stage 4, three independent analysts and a tested freeze of their initial findings. Present a Stage 4 plan for researcher review before starting.
