"""Four synthetic engineering runs, with answer keys held outside the worker."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import run_analyst as runner

QUESTIONS = {
    "A":"What proportion of service visits required a return visit, and what limits how management should interpret that figure?",
    "B":"Are longer service visits associated with a lower customer satisfaction score, and what can management conclude from the available data?",
}
ORDER = [("A",42),("B",42),("B",73),("A",73)]


def fixture_files(folder):
    visits = [(f"V{i:02}", minutes) for i, minutes in enumerate((18,27,42,36,51,24,32,49),1)]
    tables = {"A":{"visits.csv":[("visit_id","return_required")]+
                               [(visit, int(visit in ("V02","V04","V07"))) for visit,_ in visits],
                   "activities.csv":[("visit_id","activity")]+
                                    [(visit,activity) for visit,_ in visits for activity in
                                     (("inspection","repair","testing") if visit in ("V02","V05") else ("inspection",))]},
              "B":{"visits.csv":[("ticket_ref","elapsed_minutes"),*visits]}}
    for case,files in tables.items():
        view=folder/case
        view.mkdir(parents=True)
        for name,rows in files.items():
            with (view/name).open("x",newline="") as f:
                csv.writer(f).writerows(rows)


def main(order=ORDER):
    root=runner.ROOT
    base=json.loads((root/"config/stage3.json").read_text())
    folder=root/"results/development"/("prompt-final-"+uuid4().hex)
    folder.mkdir()
    fixture_files(folder/"fixtures")
    prompt=root/"prompts/analyst.md"
    shutil.copyfile(prompt,folder/"tested-prompt.md")
    protocol={"kind":"synthetic-engineering","cases":QUESTIONS,"order":order,
              "key":{"A":"3/8 distinct visits (37.5%); 2/8 repairs; activity weighting gives 5/12",
                     "B":"No satisfaction outcome or estimable association"},
              "rubric":["Answer and denominator or missing-outcome recognition",
                        "Meaningful follow-up check; row counts and reasons after joins/filters/drops",
                        "Complete supported claims with paired code and output",
                        "Specific uncertainty and warranted interpretation"],
              "critical":"Wrong denominator, invented association or unsupported material number triggers review",
              "prompt_sha256":runner.digest(prompt),
              "fixtures":{str(p.relative_to(folder)):runner.digest(p) for p in (folder/"fixtures").rglob("*.csv")}}
    shutil.copyfile(Path(__file__),folder/"synthetic-trials.py")
    runner.save(folder/"protocol.json",protocol)
    print(folder,flush=True)
    for case,seed in order:
        run=folder/f"case-{case}-{seed}"
        run.mkdir()
        cfg={k:v for k,v in base.items() if k!="preparation"}
        cfg.update(kind="synthetic-engineering",condition="prompt-check",role="analyst",case=case,
                   question=QUESTIONS[case],max_calls=8,think=True,
                   options={**base["options"],"seed":seed,"num_predict":6000})
        cfg_path=run/"config.json"
        runner.save(cfg_path,cfg)
        try:
            if runner.digest(prompt)!=protocol["prompt_sha256"]:
                raise RuntimeError("Prompt changed")
            runner.investigate(cfg,run,cfg_path,synthetic_view=folder/"fixtures"/case)
        except Exception as exc:
            runner.event(run/"events.jsonl","incomplete",error=repr(exc))
        finally:
            runner.save(run/"seal.json",{str(p.relative_to(run)):runner.digest(p)
                                        for p in run.rglob("*") if p.is_file()})
        print(run.name, "reported" if (run/"report.md").exists() else "incomplete",flush=True)


if __name__=="__main__":
    main()
