# Research plan

**Research question.** How do information fragmentation, communication structures and AI auditing affect the accuracy and reliability of autonomous business analytics?

Every condition investigates “What factors are associated with negative customer reviews, and what should Olist management prioritise investigating or improving?” Olist is observational. Distinguish an association, a proposed management investigation and a causal claim.

| Condition | Information and communication |
|---|---|
| A | Three restricted analysts work independently. Freeze their findings, then route evidence and clarification through a Supervisor who synthesises the report. |
| B | Same independent phase. Analysts then exchange evidence directly and preserve agreement and dissent in a joint report. |
| C | Follow B through the preliminary report. Freeze it, let an independent Auditor challenge claims, and record responses and the final report. |
| D | One analyst with full information completes the same investigation independently. |

Use the same model, core instructions, tool capabilities and per-analyst ceiling. Document total usage, time and information released for each condition. Keep the question and condition configurable. The fixed stages are Explore → Clean → Engineer features → Analyse → Communicate/Synthesise → Verify → Revise → Report. Agents choose features, methods and hypotheses.

## Comparisons and falsification criteria

The primary outcome proposed for each completed report is the fraction of distinct material claims independently supported. Count unverifiable claims in the denominator. Report empty reports as unscorable and show coverage, completion, effect sizes and resource usage alongside accuracy.

- Fragmentation could lower accuracy. Compare A, B and C individually with D within balanced repetition blocks. A tie or advantage for a fragmented configuration counts against a penalty for that configuration.
- Coordination could affect integration. Compare A with B on supported cross-domain claims and accuracy, retaining both directions and ties. No observed difference provides no evidence of an advantage on that measure.
- Auditing could improve correction. Compare C before and after audit and compare final C with B. Record verified errors fixed, missed and introduced, and valid and invalid criticisms. Unchanged or worse accuracy counts against an accuracy benefit.

The unit of replication is one fresh run. Randomise the condition order within balanced blocks. Set replication count, thresholds, operational definitions, tolerances and evaluation rubric before final execution. Use independent calculations on the originals, and blind qualitative review where practical. Differences in team size, total resources and revision opportunities limit causal attribution. The implemented data allocation, communication limits, evidence records and verification methods are documented in the [experiment method](docs/experiment-method.md).

After the primary investigation and its verification, test reuse with an approved second Olist question. No secondary investigation is part of the current stage.

## Deadline submission scope • 3 December 2026

The researcher requested completion before Sunday 6 December within the remaining development allowance. The implemented scope is documented in docs/experiment-method.md: one exploratory run of each condition, bounded communications and one audit/correction pass. Preserve the full evidence and verify final management priorities. Defer repetitions and secondary questions. Conclusions about condition differences are descriptive. This supersedes the earlier replication target for this submission.
