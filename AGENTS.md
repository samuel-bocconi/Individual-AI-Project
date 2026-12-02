# Standing development instructions

Read plan.md and the most recent entry in docs/development-log.md when resuming. The researcher approves each stage separately. Before starting each stage, present its scope, proposed work, deliverables, checks for success and any material cost or research-design decisions. Wait for explicit approval of that plan. At the end, present actual results for a second review. Complete only the approved stage, show checks and actual outcomes, list changes and limitations, give manual review steps, then stop. Stage 9 requires explicit approval for the main experiment. Keep local checkpoints and obtain authorisation before publishing. At each recommended commit checkpoint, give the researcher a ready-to-copy Git commit message describing the verified work.

The developer builds and tests the system. Experimental findings must come from separate model sessions. Use Olist exclusively. Preserve original data, earlier runs and report versions. Keep data, credentials and run archives out of version control. Preserve prompts, settings, code, seeds, environment versions, observable model outputs, allowed information, resource use and tool results per run.

All analysts share analytical instructions, model settings and tools. Keep analytical choices autonomous. Enforce data permissions outside the model. Use fresh contexts and isolate stages of communication. Freeze initial findings before communication and the preliminary report before audit. Preserve dissent.

Require timestamped analyst decision entries with action, evidence, stated rationale, assumptions, files/code, observations and uncertainty. Record before/after counts, grain, key cardinality and reasons for joins, filters and drops. For errors and criticism, link the original event, problem, revealing evidence, attempted correction, rationale and verified outcome. Append revisions. Preserve separate immutable system events and agent explanations. Record only observable actions and stated justifications.

Trace material claims to code and outputs. Independently verify against original data. Treat auditor findings and baseline claims as fallible. Label engineering, exploratory, pilot and final work separately. Never invent missing results. Keep model/data/tool limitations distinct from implementation mistakes. Record confirmed experimental analyst mistakes in mistakes.md. Record development bugs and fixes in docs/development-log.md.

## Professor’s starter rules

- Never modify anything in data/raw/ .
- After every filter, merge or drop, print the number of rows and the reason.
- Every number in a write-up comes from a file in results/ ; name the script that made it.
- Follow plan.md . Ask before changing anything in it, and list every analysis choice you make.
- Fix random seeds, and log the prompt, output and model name of every model call.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.

For analysis, print both the input and output row counts, including when they are equal. Record analytical choices in the timestamped decision log. Cite the run-relative results file and producing script for each numerical finding. The controller archives these files and supplies role-permitted references. If a method or model offers no seed control, record that limitation. Experimental agents can propose a plan change for researcher review; only the researcher can approve it.

## Role instructions and lessons from mistakes

The root AGENTS.md guides development. When building the experimental runtime, supply the relevant shared evidence rules explicitly. All analysts, including D, receive the same core prompt. Give the Supervisor a separate synthesis prompt for Condition A and the Auditor a separate verification prompt for Condition C. Their permissions and message routes come from the controller. Give experimental roles only the approved task and protocol excerpts appropriate to their condition. Keep the cross-run mistake register, evaluation notes and development history outside their contexts.

For each confirmed mistake the researcher wants to prevent, append a general prevention rule here and reference its mistake ID. Keep the original incident and subsequent correction records intact. Version each approved change to experimental instructions and record when it takes effect. Freeze the shared rules throughout a final comparison block. A change that affects comparability starts a separately identified block.
