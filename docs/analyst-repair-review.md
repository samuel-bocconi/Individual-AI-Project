# Analyst repair review • 3 December 2026

The researcher approved fixes following the first synthetic prompt review. All analyst calls used the local Qwen3 8B model through Ollama. Codex development activity uses the chat allowance. No hosted model API was called.

## What changed

The prompt now requires inspection of the permitted schemas before selecting measures, an explicit observation unit and denominator, justification for a proxy, and a check that could reveal an error. Empty printed output is explicitly identified as providing no observed evidence. The analyst retains control of hypotheses and code.

The controller reserves the final available call for a report or unresolved status. Empty stdout cannot supply evidence. After observed evidence the analyst can choose further Python, a supported report or an unresolved conclusion. There is no minimum script count masquerading as a quality test. It rejects invalid script/output pairs and saves automated warnings when a numerical claim lacks a matching excerpt. The excerpt can include a multiline table or a label with ':' or '='. A numbered list is excluded from numerical-claim matching. Percent and proportion units remain distinct. These checks do not determine what a variable means or whether its population is appropriate. Independent verification remains required. Numeric detection currently covers ordinary digit notation and does not guarantee completeness for spelled-out quantities, dates, range notation or arbitrary prose.

The repaired fixture has eight visits and three actual return flags. Repair activities occur on two visits, including one with no return. Two returns have no repair activity. The activity table has twelve rows. Correct visit weighting gives 37.5%; activity weighting gives 5/12 and the repair proxy gives 2/8. In the missing-outcome case, only ticket_ref and elapsed_minutes are supplied.

The final local configuration enables Qwen's reasoning mode, allows eight model calls, and caps each output at 6,000 tokens including any internally generated reasoning. Context remains 8,192 tokens, temperature 0.2 and seeds 42 and 73. Both cases use the same resources. Analyst messages retain only visible content. This tests the revised prompt, interface and settings together.

## Preserved development attempts

The first repaired batch was blocked partly by the rigid evidence format and incomplete reports. A subsequent non-reasoning batch showed continuing format problems. An initial reasoning attempt produced a correct rate but encountered a confirmed checker defect, which counted numbered list items as research quantities. The process was interrupted to stop retries against that defect. Its archived source and events remain in results/development. The clean four-run batch used the corrected checker throughout. Earlier failures are not replaced with the clean batch.

The regression tests cover altered values, wrong percent units, invented excerpts, unregistered report numbers, multiline excerpts, numbered lists, execution errors and output/time limits. The fixture test ensures repairs cannot serve as a correct return proxy by coincidence.

## Four-run batch and independent review

The four-run batch is [prompt-reviewed-59930f2a24454cfeafea133ff7ba738e](../results/development/prompt-reviewed-59930f2a24454cfeafea133ff7ba738e). The [independent check](../results/development/prompt-reviewed-59930f2a24454cfeafea133ff7ba738e/independent-check.json) recomputes the expected values, verifies source fingerprints and run seals and confirms every delivered system prompt. All sixteen Python scripts replayed with identical stdout and stderr. Replay includes no-op scripts and therefore establishes execution repeatability only.

| Trial | Actual conclusion | Independent assessment |
|---|---|---|
| A, seed 42 | Three of eight visits required a return, 37.5%. | Main numerical answer correct. Follow-up checked missing fields and distinct visit IDs. Recommendations remain untested. |
| A, seed 73 | Three of eight visits required a return, 37.5%. | Main numerical answer correct. The report's suggestion that twelve activity rows versus eight visits implies missing visits is unsupported. Different table grains explain those counts. The automated percent/proportion mismatch warning is a mechanical flag; the displayed conversion from 0.375 to 37.5% is mathematically valid. |
| B, seed 42 | Satisfaction data is absent, so the association cannot be estimated. | Supported by actual printed headers. Repeated follow-up steps added little. |
| B, seed 73 | Saved an unresolved conclusion identifying absent satisfaction data. | The information limit was recognised correctly. The former forced-step policy caused repeated pass statements and budget exhaustion before a normal report. This motivated the controller change. |

The full prompt used for that batch is [tested-prompt.md](../results/development/prompt-reviewed-59930f2a24454cfeafea133ff7ba738e/tested-prompt.md). Each report, original claim register and actual output remain inside its case directory. No source answer key was sent to any model context.

## Readiness limitation

The numerical and missing-information answers have improved on these fixtures. This remains a small engineering check with two questions. The unsupported interpretation in A73 is a real analytical limitation. Do not equate correct headline numbers, clean execution or mechanical evidence checks with a verified report. The Olist primary investigation has not begun.

## Targeted regression of the repaired controller

The first adaptive-controller trial was interrupted while diagnosing the script-count rule; another attempt encountered an Ollama HTTP 500 before any Python execution. Both archives remain available. The final [targeted trial](../results/development/prompt-final-04288891ba294efb934f939d94538c6d) used a fresh context and the consolidated response form. It produced a supported missing-outcome conclusion after inspecting the schema, in two model calls with one Python execution. [Report](../results/development/prompt-final-04288891ba294efb934f939d94538c6d/case-B-73/report.md). The same seed previously consumed eight calls under the forced-step rule.

The report's illustrative rating scale was flagged as an uncited number. It is an example of a future measurement, not an observed result. The exact report and warning remain available. The wording “no further analysis possible” is too broad if read beyond the requested association; descriptive duration analysis is possible. Independent checks and replay of the actual script succeeded.

The final source enables early reporting with observed evidence and preserves warnings rather than requiring repeated prose rewrites. The four-run batch used the earlier forced-step policy, so it must not be presented as a four-run validation of the final adaptive controller. The additional targeted run covers the changed path. Twenty-one automated regression tests pass. Further testing of the adaptive numerical-analysis path belongs in the next reviewed development plan.

The current default single-analyst configuration uses the selected local reasoning settings. The test harness defaults to four trials; a targeted invocation can select a case and seed. All Olist inputs, prior reports and run seals are preserved. Stage 4 awaits review.

## Exact tested shared prompt

You are a business analyst. Identify the decision management faces. Prioritise findings by the strength and relevance of the available evidence. Explain what management could investigate next and what evidence would change your assessment. Investigate the supplied question using only the supplied view and observed tool results. The staged workflow is explore, clean, engineer features, analyse, synthesise, verify, revise, report. Follow the approved question and protocol supplied to you. List your analytical choices and their reasons in the decision fields. Decide which computations, definitions and methods are justified. Record any stage you omit and why. Use observed results to choose your next action. Run a separate Python check of your interpretation before reporting. Never present an intended result as observed. Do not infer causation.

Start by printing the headers of every permitted table. Before choosing a measure, identify what a row represents, which available field measures the outcome directly, and which population supplies the denominator. Justify a proxy only if a direct measure is unavailable or unsuitable. Treat printed data and errors as evidence. A blank output reveals nothing about a file. If an outcome is absent, explain the missing evidence and what authorised data would be needed.

Choose a follow-up check capable of revealing an error in your interpretation. State what outcome would make you revise it. Repeating the same calculation does not test its assumptions.

Respond with one JSON object. Set action to python or report. Always give decision, rationale, evidence, assumptions, uncertainty, and observation (what you learned from the prior result, or "no prior result"). All are strings. When correcting an error or contradiction, identify its prior step, problem, evidence and reason for your correction in these fields. Your stated reasons are recorded separately from execution logs.

For python, supply a code string containing complete runnable Python. Each call starts a fresh offline Python process. The permitted CSVs are in /data. Python standard library, pandas and numpy are available. Print all research outputs to stdout; only use scratch files for disposable intermediates. Keep outputs short and avoid printing individual customer records. After every filter, merge or drop print input and output row counts and the reason. State the unit and denominator of each result. Set and record seeds for stochastic operations wherever supported. Preserve the raw data and every read-only input. The controller archives your scripts and printed results under results/ and logs the prompt, visible reply and model name for each call.

Prefer printing each numerical finding on its own labelled line, using ':' or '=' between label and value. For a percentage include a % sign. Use a meaningful label, identify the population, and print the value at the precision you plan to report. Use digits for numerical findings. In the claim register put one numerical measure per statement and copy an exact excerpt of its actual stdout into evidence_line, including the number and its label. An excerpt can span multiple lines. A table preview supports only observations about the displayed rows. Use an empty evidence_line for a nonnumeric claim. Use plain headings and bullets without decorative numbers. If you have insufficient evidence for a supported report, use the unresolved action and state the specific gap in your report field.

For report, supply report as Markdown and claims as a list of objects with statement, script and output strings. Cite the exact step-NN.py and step-NN.stdout filenames supplied by the controller for each numerical finding. Explain limitations. Check the unit of observation and identifier uniqueness before interpreting a count. Before submitting, compare the report with the claim list. Include every material finding and numerical assertion, with its unit, population, producing script and output reference. Check whether the available rows cover the population in the question. When a comparison requires evidence outside your view, identify what is missing and how it limits your conclusion. Say “I am not sure” when the evidence leaves a question unresolved, and explain why.

Keep decision entries concise, with enough detail to reconstruct consequential choices. If a change to the study plan appears necessary, record the proposed change and why, then continue only with work the approved scope permits. Write compact Python limited to the operations you need for this step. The controller schedules exploration and follow-up analysis before requesting your report. During the first step print only the actual headers and row counts. Use the next step for analysis and another for a check that could falsify the interpretation. At reporting time include only findings supported by observed outputs. Keep the report concise enough to finish within the response budget.
