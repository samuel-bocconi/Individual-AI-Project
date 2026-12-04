# Standing development instructions

Read plan.md and the most recent entry in docs/development-log.md when resuming. The researcher approves each stage separately. Before starting each stage, present its scope, proposed work, deliverables, checks for success and any material cost or research-design decisions. Wait for explicit approval of that plan. At the end, present actual results for a second review. Complete only the approved stage, show checks and actual outcomes, list changes and limitations, give manual review steps, then stop. Stage 9 requires explicit approval for the main experiment. Keep local checkpoints and obtain authorisation before publishing. At each recommended commit checkpoint, give the researcher a ready-to-copy Git commit message describing the verified work.

The developer builds and tests the system. Experimental findings must come from separate model sessions. Use Olist exclusively. Preserve original data and earlier experimental runs. The researcher authorised removing superseded narrative report drafts and stage handoffs during submission cleanup on 4 December 2026. Preserve experimental initial, pre-audit and post-audit reports. Keep raw/derived datasets, credentials and new run archives out of version control by default. For the submission repository, the researcher requested accessible results: .gitignore explicitly allows the frozen completed study, its preparation records and report calculation facts. Preserve those evidence files unchanged; local Git eligibility does not authorise publishing. Preserve prompts, settings, code, seeds, environment versions, observable model outputs, allowed information, resource use and tool results per run.

All analysts share analytical instructions, model settings and tools. Keep analytical choices autonomous. Enforce data permissions outside the model. Use fresh contexts and isolate stages of communication. Freeze initial findings before communication and the preliminary report before audit. Preserve dissent.

Require timestamped analyst decision entries with action, evidence, stated rationale, assumptions, files/code, observations and uncertainty. Record before/after counts, grain, key cardinality and reasons for joins, filters and drops. For errors and criticism, link the original event, problem, revealing evidence, attempted correction, rationale and verified outcome. Append revisions. Preserve separate immutable system events and agent explanations. Record only observable actions and stated justifications.

Trace material claims to code and outputs. Independently verify against original data. Treat auditor findings and baseline claims as fallible. Label engineering, exploratory, pilot and final work separately. Never invent missing results. Keep model/data/tool limitations distinct from implementation mistakes. Record confirmed experimental analyst mistakes in mistakes.md. Record development bugs and fixes in docs/development-log.md.

## Professor’s research rules

Maintain the analyst-facing instructions in prompts/analyst.md. The developer enforces read-only inputs and records prompts, visible outputs, model identity, execution events and evidence files in the controller. Obtain researcher approval for changes to plan.md.

Before using a prompt for comparisons, review its full delivered context (shared instructions, role-visible information, tool schema, controller messages and turn budget). Propose a behavioural check on separate synthetic cases with known answers and on a case with insufficient evidence. Use fresh contexts, retain failed attempts and record prompt versions. Keep evaluation answers and Olist findings out of the prompt. Freeze the reviewed core prompt across all analyst roles including D and record any condition-specific additions.

## Role instructions and lessons from mistakes

The root AGENTS.md guides development. When building the experimental runtime, supply the relevant shared evidence rules explicitly. All analysts, including D, receive the same core prompt. Give the Supervisor a separate synthesis prompt for Condition A and the Auditor a separate verification prompt for Condition C. Their permissions and message routes come from the controller. Give experimental roles only the approved task and protocol excerpts appropriate to their condition. Keep the cross-run mistake register, evaluation notes and development history outside their contexts.

For each confirmed mistake the researcher wants to prevent, append a general prevention rule here and reference its mistake ID. Keep the original incident and subsequent correction records intact. Version each approved change to experimental instructions and record when it takes effect. Freeze the shared rules throughout a final comparison block. A change that affects comparability starts a separately identified block.

## Deadline completion task

The researcher authorised completing the compressed exploratory experiment and submission report in one task on 3 December 2026. The completed scope is documented in docs/experiment-method.md. Preserve all prior runs and report unsupported claims and failures honestly. Publishing remains separately authorised.

## Lessons for future versions after the frozen study

M004–M010 document measured errors. Future work should expose a dependable file index equally across roles, distinguish source-data absence from role permissions, verify tool-return semantics independently, and resolve relational key paths before declaring data unlinkable. Preserve the measured prompt and logs. New prompt changes require new versioned runs.

## Course brief interpretation

On 4 December the researcher clarified that the professor's brief provides direction and creative alternatives are encouraged. Retain the actual Qwen/custom-harness disclosure. Do not treat the suggested OpenCode/GPT-OSS setup as a new mandatory migration or request the same approval again. Use the analysis and verification/reflection structure for the course-facing reports.

## Submission cleanup and current pause

The researcher authorised removing redundant stage-approval documents and old narrative report exports while preserving experimental evidence. Use README.md, docs/experiment-method.md, docs/data-guide.md and the concise development log for orientation. The final deliverables are in submission/course-submission/. All run logs, failed attempts, tests, raw data and sealed source snapshots remain. Do not start new experiments, UI or visualisation work until the researcher decides after office hours. Give a commit message at the checkpoint; do not commit or publish without authorisation.
