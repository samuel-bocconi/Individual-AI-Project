"""Generate an evidence-based exploratory report and PDF from actual archived runs."""
import argparse
import csv
from datetime import datetime
import html
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from prepare_olist import digest


def read_json(path,default=None):
    return json.loads(path.read_text()) if path.exists() else default


def final_phases(study,condition):
    folder=study/condition
    if condition=="A":
        return [folder/("supervisor.final" if (folder/"supervisor.final").exists() else "supervisor.synthesis")]
    if condition=="D":
        return [folder/"full.independent"]
    label="position" if condition=="B" else "revision"
    return [folder/(role+"."+label) for role in ("customer","logistics","commercial")]


def inventory(study):
    result={}
    claims=[]
    for condition in "ABCD":
        phases=sorted((study/condition).glob("*.*"))
        phases=[p for p in phases if p.is_dir() and (p/"outcome.json").exists()]
        counts={"phases":len(phases),"model_calls":0,"input_tokens":0,"output_tokens":0,
                "python_calls":0,"python_failures":0,"model_seconds":0,"reports":0,"unresolved":0,"failures":0}
        for phase in phases:
            outcome=read_json(phase/"outcome.json",{})
            counts["reports"]+=outcome.get("status")=="report"
            counts["unresolved"]+=outcome.get("status")=="unresolved"
            counts["failures"]+=outcome.get("status") not in ("report","unresolved")
            if (phase/"events.jsonl").exists():
                for line in (phase/"events.jsonl").read_text().splitlines():
                    e=json.loads(line)
                    if e["kind"]=="model_returned":
                        counts["model_calls"]+=1
                        counts["input_tokens"]+=e.get("input_tokens") or 0
                        counts["output_tokens"]+=e.get("output_tokens") or 0
                        counts["model_seconds"]+=(e.get("duration_ns") or 0)/1e9
                    if e["kind"]=="python_returned":
                        counts["python_calls"]+=1
                        counts["python_failures"]+=bool(e["exit"] or e["stop"])
        result[condition]=counts
        final_set={p.resolve() for p in final_phases(study,condition)}
        for phase in phases:
            for i,c in enumerate(read_json(phase/"claims.json",[]),1):
                claims.append({"claim_id":f"{condition}-{phase.name}-{i}","condition":condition,
                    "phase":phase.name,"is_final":phase.resolve() in final_set,"statement":c["statement"],"script":c["script"],"output":c["output"],
                    "evidence_line":c.get("evidence_line",""),"verification":"pending independent review",
                    "independent_reference":"","reviewer_note":"","parent_claims":""})
    additional=read_json(study/"verification/additional-claims.json",[])
    added_ids={c["claim_id"] for c in additional}
    claims.extend(additional)
    for claim in claims:
        phase=study/claim["condition"]/claim["phase"]
        events=[json.loads(line) for line in (phase/"events.jsonl").read_text().splitlines()]
        claim["reported_utc"]=next((e["utc"] for e in events if e["kind"]=="report_saved"),"")
        claim["record_source"]="reviewer-added material assertion" if claim["claim_id"] in added_ids else "model claim register"
    return result,claims


def pdf_from_markdown(source,target):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Preformatted,KeepTogether,PageBreak
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BodyReport",fontName="Helvetica",fontSize=10,leading=14,spaceAfter=7))
    styles.add(ParagraphStyle(name="SmallReport",fontName="Helvetica",fontSize=8,leading=10))
    styles["Title"].fontSize=22;styles["Title"].leading=27
    styles["Heading1"].fontSize=15;styles["Heading1"].spaceBefore=15;styles["Heading1"].spaceAfter=8;styles["Heading1"].keepWithNext=True
    styles["Heading2"].fontSize=12;styles["Heading2"].spaceBefore=10;styles["Heading2"].spaceAfter=6;styles["Heading2"].keepWithNext=True
    def inline(text):
        text=text.replace("–","-").replace("—","-").replace("’","'").replace("“",'"').replace("”",'"')
        text=html.escape(text)
        text=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",text)
        text=re.sub(r"`([^`]+)`",r'<font name="Courier">\1</font>',text)
        text=re.sub(r"\[([^]]+)\]\(([^)]+)\)",r"\1",text)
        return text
    story=[]
    lines=source.read_text().splitlines()
    i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip():
            i+=1;continue
        if line.startswith("|"):
            rows=[]
            while i<len(lines) and lines[i].startswith("|"):
                row=[c.strip() for c in lines[i].strip("|").split("|")]
                if not all(re.fullmatch(r"[:\- ]+",c) for c in row):
                    rows.append([Paragraph(inline(c),styles["SmallReport"]) for c in row])
                i+=1
            if rows:
                width=174*mm/len(rows[0])
                t=Table(rows,colWidths=[width]*len(rows[0]),repeatRows=1,hAlign="LEFT")
                t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e9edf2")),
                       ("VALIGN",(0,0),(-1,-1),"TOP"),("LINEBELOW",(0,0),(-1,0),0.7,colors.HexColor("#7e8896")),
                       ("BOTTOMPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),7)]))
                if len(rows)<=6 and story and isinstance(story[-1],Paragraph) and story[-1].style.name in ("Heading1","Heading2"):
                    heading=story.pop()
                    story.extend([KeepTogether([heading,t]),Spacer(1,8)])
                else:
                    story.extend([KeepTogether([t]) if len(rows)<=6 else t,Spacer(1,8)])
            continue
        if line == "## Conditions and communication":
            story.append(PageBreak())
        if line.startswith("# "):style=styles["Title"];text=line[2:]
        elif line.startswith("## "):style=styles["Heading1"];text=line[3:]
        elif line.startswith("### "):style=styles["Heading2"];text=line[4:]
        else:
            style=styles["BodyReport"]
            text=line
            if line.startswith("- "):text="• "+line[2:]
            # Coalesce prose lines until the next structural element.
            while i+1<len(lines) and lines[i+1].strip() and not lines[i+1].startswith(("#","|","- ")):
                i+=1;text+=" "+lines[i]
        story.append(Paragraph(inline(text),style))
        i+=1
    def footer(canvas,doc):
        canvas.setFont("Helvetica",8);canvas.setFillColor(colors.HexColor("#5c6570"))
        canvas.drawString(18*mm,12*mm,"The Blind Men and the Elephant | Exploratory Olist study")
        canvas.drawRightString(192*mm,12*mm,str(doc.page))
    doc=SimpleDocTemplate(str(target),pagesize=(210*mm,297*mm),rightMargin=18*mm,leftMargin=18*mm,
                          topMargin=18*mm,bottomMargin=20*mm,title="The Blind Men and the Elephant")
    doc.build(story,onFirstPage=footer,onLaterPages=footer)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    parser.add_argument("--pdf",action="store_true")
    args=parser.parse_args()
    study=args.study.resolve()
    out=ROOT/"submission"/study.name
    out.mkdir(parents=True,exist_ok=True)
    protocol=read_json(study/"protocol.json")
    reference=read_json(study/"verification/reference.json")
    if reference is None:
        raise ValueError("Independent reference calculations missing")
    usage,claims=inventory(study)
    review=read_json(study/"verification/claim-review.json",{})
    for claim in claims:
        if claim["claim_id"] in review:
            claim.update(review[claim["claim_id"]])
    # This file is a generated index. Reviewed verdicts live separately and are never overwritten.
    with (out/"claim-register.csv").open("w",newline="") as file:
        fields=list(claims[0]) if claims else ["claim_id","condition","statement","verification"]
        writer=csv.DictWriter(file,fieldnames=fields);writer.writeheader();writer.writerows(claims)
    (out/"resource-usage.json").write_text(json.dumps(usage,indent=2)+"\n")
    verified_path=study/"verification/findings.md"
    findings=verified_path.read_text() if verified_path.exists() else (
        "Final-report claims remain pending independent semantic review. The register preserves "
        "each stated assertion and evidence reference. No condition is declared superior.")
    groups=list(csv.DictReader((study/"verification/groups.csv").open()))
    def group(d,g):
        return next(r for r in groups if r["dimension"]==d and r["group"]==g and r["negative_score_at_most"]=="2")
    late=group("late_calendar","late");on_time=group("late_calendar","on_time");unknown=group("late_calendar","unknown")
    timestamp=group("late_timestamp","late")
    rows="\n".join(f"| {c} | {u['model_calls']} | {u['python_calls']} | {u['python_failures']} | {u['failures']} |"
                   for c,u in usage.items())
    token_rows="\n".join(f"| {c} | {u['input_tokens']:,} | {u['output_tokens']:,} | {u['model_seconds']/60:.1f} |"
                         for c,u in usage.items())
    abstract_results=(study/"verification/abstract.md").read_text() if (study/"verification/abstract.md").exists() else ""
    totals={key:sum(u[key] for u in usage.values()) for key in usage["A"]}
    cfg=protocol["configuration"]
    manuscript=f"""# The Blind Men and the Elephant

## Can Multi-Agent AI Reconstruct Business Insights from Fragmented Data?

Individual Business Analytics Project  
Exploratory submission study | 4 December 2026  
Study identifier: {study.name}

## Abstract

This project implements a reusable local AI workflow for examining how fragmented information, communication and auditing affect business analysis. The Olist Brazilian e-commerce dataset is divided among three analysts with different data permissions. Four configurations compare centralised supervision, direct collaboration, collaboration followed by auditing, and one full-information analyst. Agents generate and execute their own Python, choose their analyses and state their decisions. Docker enforces data access, and the controller preserves messages, code, calculations and report versions. One exploratory run per condition supports a case-based assessment of the system, with separate independent verification. Repeated trials and causal estimates of architectural effects are outside this submission's scope. {abstract_results}

## Research question and motivation

The primary research question is how information fragmentation, communication structures and AI auditing affect the accuracy and reliability of autonomous business analytics. The business investigation asks what factors are associated with negative customer reviews and what Olist management should prioritise investigating or improving.

The parable motivates a testable problem. A locally accurate observation can be an incomplete account of a business process. An analyst who cannot see review scores cannot directly estimate dissatisfaction associations. Communication may supply missing evidence, spread an incorrect claim, or simply reveal that an answer remains unavailable. Auditing can detect an error or introduce an unjustified criticism. The design allows any condition to perform well or poorly.

## Related research

Du et al. (2023) proposed multiagent debate and reported improvements on selected reasoning and factuality tasks. Their result motivates testing communication, while the fragmented relational-data setting here adds a different information constraint. This study tests a business analytics workflow and makes no assumption that debate will improve it.

Huang et al. (2024) found that intrinsic self-correction can struggle without external feedback. Here, another AI supplies an audit, but an independent calculation remains necessary to adjudicate whether a criticism or correction is valid. These studies motivate the design; they do not establish this experiment's outcome.

## Data and units of analysis

Olist supplied the Brazilian E-Commerce Public Dataset through Kaggle under CC BY-NC-SA 4.0. The untouched download is retained with a SHA-256 manifest. It contains orders, customers, reviews, items, payments, products, sellers, category translations and geolocation.

There are {reference['orders']:,} orders and {reference['review_records']:,} review records. Reviews cover {reference['reviewed_order_ids']:,} distinct orders. There are {reference['orders_without_reviews']:,} orders without a review and {reference['orders_with_multiple_reviews']:,} orders with multiple reviews. The analysis must therefore distinguish a review-record rate from an order-level rate. Items and payments also have multiple rows per order; merging them without aggregation can multiply observations.

These counts come from verification/reference.json, calculated by verification/study_reference.py from the original CSVs. Blank fields, repeated records and original identifiers are preserved in the analyst views. Each consequential filter, merge or drop is required to state input/output counts and its reason. Compliance is reviewed from actual code and output.

| Analyst | Initial information |
|---|---|
| Customer | Customers, review scores and text, and the order/customer ID bridge |
| Logistics | Orders, status, delivery timestamps, geolocation and item shipping deadlines |
| Commercial | Products, sellers, items, prices, freight, payments and category translations |
| Full-information baseline | All nine tables |

Collectively, the fragments preserve all original columns and records. No fragmented analyst initially receives the whole dataset. Shared identifiers permit evidence to refer to the same observations. Review text may itself mention another business domain; that is information present in the customer source.

## Experimental apparatus

A Python controller calls local Ollama using {cfg['model']}, with the same model, core prompt, temperature {cfg['options']['temperature']}, seed {cfg['seed']} and initial limit of {cfg['initial_calls']} model calls for each analyst and the baseline. The context setting is {cfg['options']['num_ctx']:,} tokens and the output cap is {cfg['options']['num_predict']:,} tokens per call, including internally generated reasoning. Exact model and image digests are recorded in each phase manifest.

The fixed workflow covers exploration, cleaning decisions, feature engineering, analysis, synthesis, verification, revision and reporting. The methods and conclusions remain model-selected. Skipped or infeasible work should be explained. The shared prompt requires inspection of the schema, an explicit observation unit, evidence for claims, an error-sensitive check and uncertainty. It gives no Olist explanation to favour.

Each Python call runs in a fresh non-root container. Its own view and an authorised evidence directory are mounted read-only. Network access, host credentials and the Docker control socket are absent. Scratch storage is disposable; generated scripts and stdout/stderr are archived on the host. A process has a memory limit of 1 GB, one CPU, a process limit and a 60-second timeout. The exact launcher passed permitted-read, denied-path, read-only and network probes for all four data views.

## Conditions and communication

| Condition | Procedure |
|---|---|
| A | Three independent analysts freeze their submissions. A Supervisor synthesises them and can request one clarification from each analyst. Replies return through the Supervisor. |
| B | Three independent analysts freeze their submissions, receive one another's evidence, exchange challenges, then issue individual positions in a joint report. |
| C | The B procedure produces a frozen preliminary report. An Auditor can replay submitted code with its origin's permissions and issues criticisms. Analysts respond or revise, and a separate final report is saved. |
| D | One analyst independently investigates all tables with the same initial prompt, settings and call limit. |

The condition order is {', '.join(protocol['order'])}, selected using the fixed seed. Each phase starts a fresh model context with its authorised submitted evidence. It does not inherit another condition's history. This also means later phases use evidence packets rather than an uninterrupted original conversation. All outgoing challenges are frozen before replies are delivered. The joint report retains each analyst's signed position, allowing unresolved disagreements. The Auditor verifies evidence and does not choose the final management recommendation.

Communication is limited to submitted reports, code and printed outputs. Every delivered packet is recorded, with bounded text in the model context and the copied evidence available to Python. A general service for arbitrary cross-fragment joins was deferred. This constraint can prevent integration even when an analyst asks an appropriate question and is a substantive limitation of the apparatus.

## Reproducibility and observable decisions

The archive stores exact prompts, visible replies, model settings and usage, scripts, execution arguments, outputs, errors, messages, initial freezes, pre-audit conclusions and final versions. Agent-authored rationales and observations are timestamped separately from system events. They are stated justifications. They do not expose private model reasoning.

Errors and attempted corrections remain in history. New phase directories preserve earlier submissions. Hash manifests permit integrity checking and expose changes after a run is sealed. The host researcher controls the archive, so this is not independently administered write-once storage. A separate backup should accompany the submission.

A claim register links each registered assertion, flags final-report claims and preserves initial and intermediate claims. It links each assertion to its author, phase, script and output. A real filename proves that an artifact exists. It does not prove that the calculation or interpretation is correct.

## Evaluation approach

The unit of replication is one run. This submission contains one run per condition and provides descriptive evidence. It does not estimate an average condition effect or support significance tests across architectures.

Evaluation examines numerical support, population and denominator choice, joins and aggregation, recognition of missing information, adoption of peer evidence, error propagation, audit validity and actual corrections. Re-executing a script tests repeatability. Independent calculations from untouched originals test selected claims using a separate implementation.

The reference calculations use review records and define a negative score as 1 or 2. They also retain thresholds 1 and 3 to support checks of alternative agent definitions. Delivery lateness is calculated separately using exact timestamps and calendar dates. Missing delivery timestamps form an explicit unknown group. Category and seller outputs label item/review weighting explicitly. These verification choices are documented in the reference files and were unavailable to the experimental agents.

## Observed experiment results

{findings}

## Execution and resource use

Across the four configurations there were {totals['model_calls']} local model calls and {totals['python_calls']} Python executions, including {totals['python_failures']} nonzero or limited executions. Reported inference totalled {totals['model_seconds']/60:.1f} minutes.

| Condition | Model calls | Python calls | Nonzero/limited Python calls | Incomplete phases |
|---|---:|---:|---:|---:|
{rows}

| Condition | Local input tokens | Local output tokens | Reported inference minutes |
|---|---:|---:|---:|
{token_rows}

Python failure counts record nonzero exits or exceeded limits. Errors caught and printed by a script can still exit zero; those require semantic review. Counts are generated by src/write_submission.py from actual model_returned and python_returned events. Output tokens include usage reported by Ollama when reasoning mode is enabled. The model runs locally; hosted model API charges are zero. The machine is an Apple silicon Mac with 16 GB of memory. Wall-clock gaps between events can exceed reported inference time and are not interpreted as compute-only cost. Hardware, electricity and researcher time are excluded. The three-analyst conditions use more total resources than D. C includes auditing and additional revision opportunities, and A includes a synthesiser. These are configuration differences, not controlled resource-equivalent treatments.

## Independently verified business evidence

This section reports researcher-side verification results. It must not be interpreted as a list of discoveries made by every agent.

Using scores 1-2, {reference['negative_review_records']:,} of {reference['review_records']:,} review records are negative ({reference['negative_review_percent']:.2f}%). Among reviews linked to orders delivered after the estimated calendar date, {int(late['negative_n']):,} of {int(late['n']):,} are negative ({float(late['negative_percent']):.2f}%). For delivery on or before that date, the corresponding figure is {int(on_time['negative_n']):,} of {int(on_time['n']):,} ({float(on_time['negative_percent']):.2f}%).

The association is also present under a timestamp-based definition; the negative rate in its late group is {float(timestamp['negative_percent']):.2f}%. The distinction matters because an estimate stored at midnight can classify delivery later that same day as late. Among review records with unknown delivery timing, {int(unknown['negative_n']):,} of {int(unknown['n']):,} are negative ({float(unknown['negative_percent']):.2f}%). Missing timing is not evidence that an order was late.

These quantities come from verification/groups.csv and verification/reference.json, produced by verification/study_reference.py. They retain each review as an observation and join it to one unique order. Multiple reviews for one order remain multiple records.

Management has grounds to investigate delivery reliability, promise-date definitions and the operational cases behind missing delivery timestamps. A useful next investigation would compare status, product mix, season and seller characteristics before assigning responsibility. This observational comparison does not establish that lateness alone caused a negative review. Order-level reviews also cannot straightforwardly attribute dissatisfaction to one product or seller in a multi-item order.

## What the experiment can and cannot establish

The study demonstrates a working codification of an open-ended task, with genuine access boundaries and inspectable evidence. An analyst can form hypotheses and produce its own code, while the infrastructure records what actually happened. Correct output, complete logging and a plausible explanation are distinct evaluation questions.

The model is small and local. Its results reflect this model, prompt, context budget and interaction protocol. Development tests exposed invented field names, failure to print observations, misuse of a proxy and incorrect interpretations of table grain. Prompt and controller repairs address these examples without guaranteeing analytical reliability.

There is one run per condition, no blind human scoring panel and no complete catalogue of all possible business insights. The full-information analyst and Auditor are fallible. Verification covers the claims explicitly adjudicated in the reviewed register; other assertions and proposed actions have not been exhaustively verified. Selection of priorities still requires judgement. Model prior familiarity with this public dataset cannot be ruled out. The generic supplied-view instructions did not fully spell out each complementary role's allocation, and the initial task added a file-discovery burden. Confusion about global availability and the baseline discovery failure therefore cannot be attributed solely to information fragmentation.

Further communication, larger contexts, repeated trials, a different model or a shared calculation service could change the results. Those possibilities require new controlled runs. This submission supports a bounded exploratory case study and a reusable apparatus.

## Researcher and developer roles

The researcher owns the question, scope and interpretation. Codex assisted with implementation, verification code and preparation of this report. Experimental analyst, Supervisor and Auditor outputs came from the separate local model runtime. Researcher-side reference results and adjudications were unavailable to those model contexts. The execution archive permits inspection of that distinction.

## Reproduction and deliverables

The source repository contains the standing instructions, research plan, preparation policy, prompts, study configuration, implementation and engineering tests. The data source and original checksums are recorded separately. Raw data and run archives are excluded from normal Git staging.

From the project checkout, start Docker and Ollama with the recorded model and worker image. Run python src/study.py using the project environment to create a fresh study directory. Run verification/study_reference.py with that directory, then src/write_submission.py with the same directory. PDF export uses ReportLab via the --pdf flag. Compare model and image digests before treating a new run as a repetition.

Submission files include this report, the generated claim index, actual resource totals and the reviewed claim decisions when available. The evidence bundle includes the study archive and source, without the original raw CSVs. The original dataset can be obtained from the publisher.

## References

Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., and Mordatch, I. (2023). Improving Factuality and Reasoning in Language Models through Multiagent Debate. https://arxiv.org/abs/2305.14325

Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., and Zhou, D. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. ICLR 2024. https://arxiv.org/abs/2310.01798

Olist. Brazilian E-Commerce Public Dataset. Kaggle. Dataset source and licence: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Project evidence. Study {study.name}. See protocol.json; each condition's final.md; C/pre-audit.md; phase manifests, messages and code; communications.jsonl; verification/reference.json and groups.csv; and the submission claim register.

Project implementation. src/study.py; src/run_analyst.py; src/check_isolation.py; verification/study_reference.py; prompts/analyst.md, supervisor.md and auditor.md; config/study.json.
"""
    report=out/"report.md"
    if report.exists() and report.read_text()!=manuscript:
        history=out/"draft-history"
        history.mkdir(exist_ok=True)
        archived=history/("report-"+digest(report)[:16]+".md")
        if not archived.exists():
            archived.write_bytes(report.read_bytes())
    report.write_text(manuscript)
    if args.pdf:
        pdf_from_markdown(report,out/"report.pdf")
    print(out)


if __name__=="__main__":
    main()
