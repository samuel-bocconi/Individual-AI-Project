"""Integrity, initial-context equality and observed-routing checks for a completed study."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from prepare_olist import digest

study=Path(sys.argv[1]).resolve()
checks=[]
seal=json.loads((study/"seal.json").read_text())
for name,value in seal.items():
    assert digest(study/name)==value,name
checks.append("Study artifacts match the original closing seal")
systems=set();models=set();images=set();initial=0
for condition in "ABCD":
    assert (study/condition/"final.md").exists(),condition
    for phase in (study/condition).iterdir():
        if not phase.is_dir() or not (phase/"manifest.json").exists():
            continue
        manifest=json.loads((phase/"manifest.json").read_text())
        models.add(manifest["model"]["digest"]);images.add(manifest["image"])
        for name,value in json.loads((phase/"seal.json").read_text()).items():
            assert digest(phase/name)==value,(phase.name,name)
        for response in phase.glob("*.response.json"):
            assert "thinking" not in json.loads(response.read_text())["message"]
        if phase.name.endswith(".independent"):
            body=json.loads((phase/"step-01.request.json").read_text())
            systems.add(body["messages"][0]["content"])
            assert len(body["messages"])==3
            assert "DELIVERED EVIDENCE" not in body["messages"][1]["content"]
            initial+=1
    if condition in "ABC":
        freeze=json.loads((study/condition/"initial-freeze.json").read_text())
        for name,value in freeze.items():
            assert digest(study/name/"seal.json")==value,name
assert initial==10 and len(systems)==1 and len(models)==1 and len(images)==1
checks.append("Ten fresh independent contexts share one exact core prompt, model digest and worker image")
for line in (study/"communications.jsonl").read_text().splitlines():
    e=json.loads(line)
    for source in e.get("senders",e.get("sources",[])):
        assert source.startswith(e["condition"]+"/")
    if e["condition"]=="A" and e["kind"]=="delivery":
        assert e["recipients"]==["supervisor"] or e["label"]=="supervisor clarification"
checks.append("Observed messages stay within their condition; A has no direct analyst route")
assert (study/"C/pre-audit.md").exists() and (study/"C/final.md").exists()
events=[json.loads(line) for line in (study/"C/auditor.audit/events.jsonl").read_text().splitlines()]
replays=[e for e in events if e["kind"]=="python_requested" and e.get("replay_origin")]
checks.append(f"Auditor requested {len(replays)} actual origin-scoped script replay(s)")
assert replays
profile=json.loads((ROOT/"results/development"/json.loads((study/"protocol.json").read_text())["configuration"]["preparation"]/"profile.json").read_text())
for name,value in profile["source_sha256"].items():
    assert digest(ROOT/"data/raw"/name)==value
checks.append("Raw CSV fingerprints still match the preparation originals")
result={"checks":checks,"initial_contexts":initial,"original_seal_files":len(seal)}
with (study/"verification/integrity-review.json").open("x") as f:json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
