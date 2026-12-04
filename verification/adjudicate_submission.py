"""Researcher-side, development-assistant-prepared semantic adjudications for this specific exploratory study."""
import csv
from collections import Counter
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
import write_submission as report
from prepare_olist import digest

study=Path(sys.argv[1]).resolve()
if study.name!="study-ce437b3a344140d4b98cd46589d38702":
    raise ValueError("These human review decisions apply only to the named study.")
_,claims=report.inventory(study)
reference=json.loads((study/"verification/reference.json").read_text())
assert reference["review_records"]==99224 and reference["negative_review_records"]==14575
review={}

def verdict(claim,status,source,note,parent=""):
    review[claim["claim_id"]]={"verification":status,"independent_reference":source,
                              "reviewer_note":note,"parent_claims":parent}

for claim in claims:
    cid=claim["claim_id"];statement=claim["statement"];phase=study/claim["condition"]/claim["phase"]
    output=(phase/claim["output"]).read_text(errors="replace") if (phase/claim["output"]).exists() else ""
    if cid.startswith("A-"):
        if "22.9%" in statement:
            verdict(claim,"verified within stated definition","verification/groups.csv; all, threshold 3",
                    "22,754/99,224 = 22.9319%, rounding to 22.9%. A defines negative as score <=3.",
                    "A-customer.independent-1" if claim["is_final"] else "")
        else:
            verdict(claim,"qualified support","verification/join-bridge-check.json; A/customer.independent/step-05.py",
                    "The script counts transaction-specific customer_id values; this is not person-level "
                    "customer_unique_id concentration. Correct bridge exists. Avoid interpreting sparse IDs as behavioural segments.",
                    "A-customer.independent-2" if claim["is_final"] else "")
    elif cid.startswith("B-"):
        if "15.8%" in statement:
            verdict(claim,"contradicted","verification/reference.json",
                    "11,424/99,224 = 11.5133%. The source stdout itself prints 0.115133.")
        elif "11.5%" in statement:
            supported="0.115133" in output or "11.5" in output
            verdict(claim,"verified value and citation" if supported else "verified value; incorrect citation",
                    "verification/reference.json; score 1",
                    "The one-star proportion rounds to 11.5%. "+
                    ("The cited output supports the value." if supported else
                     "The cited own-role file does not show that proportion. Correct Customer evidence was available through communication."),
                    "B-customer.independent-1")
        elif "qualitative feedback" in statement:
            verdict(claim,"independently supported; limited cited evidence","verification/reference.json; raw review text columns",
                    "Review text is present in originals. The cited header output proves field existence only.")
        elif "customer.exchange" in cid:
            verdict(claim,"contradicted","verification/reference.json; B/customer.position/step-01.stdout",
                    "The Customer view contains the review file. Its later tool output confirms existence.")
        else:
            verdict(claim,"qualified local observation","config/olist-views.json",
                    "The review file is intentionally absent from this role's view. It exists in the source "
                    "and Customer view. This does not establish a global data-integrity fault.")
    elif cid in ("C-commercial.independent-1","C-logistics.independent-1","C-logistics.independent-2"):
        verdict(claim,"supported within role permissions","config/olist-views.json",
                "This role has no initial review score or review table. The limitation concerns its permitted view.")
    elif "auditor.audit" in cid or "logistics.position" in cid:
        verdict(claim,"contradicted","verification/exit-status-check.json; verification/reference.json",
                "Reviews are nonempty. The replayed os.system result is command status 0, not CSV row count. "
                "The full original score distribution also contradicts a globally empty file.",
                "C-process-status-as-rowcount")
    elif "Top keyword" in statement or "Top keywords" in statement:
        verdict(claim,"unsupported","C/customer.independent/step-05.stdout",
                "The attempted feature calculation printed 'unhashable type: list'; it produced no keyword counts. "
                "No independent tokenisation method or source result establishes these assertions.",
                "C-customer.independent-2" if cid!="C-customer.independent-2" else "")
    elif "customers" in statement or "High-volume customers" in statement:
        verdict(claim,"contradicted identifiers; unsupported counts","verification/claim-sanity.json",
                "The claimed CU identifiers do not occur in the original customer or order keys. "
                "No output supports the attributed review counts.",
                "C-customer.independent-3" if cid!="C-customer.independent-3" else "")
    elif "orders" in statement or "High-impact orders" in statement:
        verdict(claim,"contradicted identifiers; unsupported counts","verification/claim-sanity.json",
                "The claimed OR identifiers do not occur in the original order keys. "
                "The counts have no supporting calculation.",
                "C-customer.independent-4" if cid!="C-customer.independent-4" else "")
    elif cid=="C-customer.independent-1":
        verdict(claim,"verified value and citation","verification/reference.json",
                "14,575 records have score <=2. This correct count does not support the later denominator or rate.")
    elif "10.0%" in statement or "145,750" in statement:
        verdict(claim,"contradicted denominator/rate","verification/reference.json",
                "The negative count 14,575 is correct. Total reviews are 99,224 and the corresponding rate is "
                "14.68899%, not 10%. Composite claims are incorrect as a whole.",
                "C-customer-unregistered-rate")
    else:
        raise ValueError("Review missing for "+cid)

# Assertions omitted from model claim lists are preserved explicitly with their actual source locations.
extra=[]
def add(cid,c,phase,statement,status,source,note,parent="",script="",output=""):
    extra.append({"claim_id":cid,"condition":c,"phase":phase,
                  "is_final":phase in {p.name for p in report.final_phases(study,c)},
                  "statement":statement,"script":script,"output":output,"evidence_line":"",
                  "verification":status,"independent_reference":source,"reviewer_note":note,"parent_claims":parent})
add("C-customer-unregistered-rate","C","customer.independent",
    "14,575 out of 145,750 reviews, 10.0%.","contradicted denominator/rate",
    "verification/reference.json","The original report adds a denominator and rate absent from its structured claims.",
    "C-customer.independent-1")
add("C-process-status-as-rowcount","C","customer.position",
    "The source review dataset has zero records.","method error and false inference",
    "verification/exit-status-check.json","The code labels os.system('wc -l ...') return status 0 as a record count; "
    "stdout also shows 104,720 physical lines. A CSV reader counts 99,224 records.",
    script="step-01.py",output="step-01.stdout")
add("C-final-logistics-missing","C","logistics.revision",
    "The review file is missing, invalidating all prior review analysis.","contradicted global inference",
    "verification/reference.json; config/olist-views.json",
    "Absence from Logistics is intentional. The original source and Customer view are nonempty. "
    "The final report simultaneously describes the file as missing and previously identified.",
    "C-auditor.audit-1; C-logistics.position-1")
add("C-final-commercial-missing","C","commercial.revision",
    "The review file is missing, invalidating all prior review analysis.","contradicted global inference",
    "verification/reference.json; config/olist-views.json",
    "The Commercial view lacks this file by design; that does not invalidate Customer's available data.",
    "C-auditor.audit-1; C-commercial.independent-1")
add("B-final-customer-linkage","B","customer.position",
    "A customer_id/customer_unique_id mismatch prevents customer-order linkage.","contradicted linkage inference",
    "verification/join-bridge-check.json","All 99,224 reviews link through orders to customers using order_id then customer_id. "
    "The earlier direct merge failed because reviews do not contain customer_id.")
add("B-final-commercial-linkage","B","commercial.position",
    "The identifier mismatch leaves customer-order linkage incomplete.","contradicted linkage inference",
    "verification/join-bridge-check.json","The original keys support a complete bridge. No change to source identifiers is needed.",
    "B-final-customer-linkage")
add("D-file-discovery-failure","D","full.independent",
    "The analyst could not identify the available review dataset.","observed discovery failure",
    "isolation-full.stdout; D/full.independent/step-01.py",
    "All nine flat CSVs were accessible. The generated discovery loop searched only subdirectories "
    "and ignored CSVs directly under /data. The absence of a substantive answer is preserved.")
add("B-final-logistics-access","B","logistics.position",
    "The review file is absent from Logistics /data.","supported within role permissions",
    "config/olist-views.json","A valid local access observation; it provides no basis for claiming the source dataset is missing.")
extra_path=study/"verification/additional-claims.json"
with extra_path.open("x") as f:json.dump(extra,f,indent=2)
with (study/"verification/claim-review.json").open("x") as f:json.dump(review,f,indent=2)
summary={"registered_claims_reviewed":len(review),"additional_material_assertions":len(extra),
         "method":"Development-assistant-prepared post-run, unblinded semantic review for researcher inspection; exact decisions are inspectable.",
         "status_counts":dict(Counter([r["verification"] for r in review.values()]+[r["verification"] for r in extra])),
         "limitations":"Rows include intermediate versions and repeated assertions; counts are not independent samples or an accuracy ranking."}
with (study/"verification/adjudication-summary.json").open("x") as f:json.dump(summary,f,indent=2)
print(summary)
