"""Permission profiles, evidence transport and condition-record helpers."""
import json
import shutil
from pathlib import Path
from uuid import uuid4
import runtime as core
from prepare_olist import POLICY, ROLES, ROOT, digest
from isolation import PROBE, worker_command
ACTORS = (*ROLES, 'full', 'supervisor', 'auditor')
def launch(docker, image, view, evidence, code, name):
    args = worker_command(docker, image, view, code, name)
    args[args.index("--memory=512m")] = "--memory=1g"
    at = args.index(image)
    args[at:at] = ["--mount", f"type=bind,source={evidence},target=/evidence,readonly"]
    return args


def permitted(cfg, role):
    if role not in ACTORS:
        raise ValueError("Unknown role")
    base = ROOT/"data/derived/restricted"/cfg["preparation"]
    return base/role if role in (*ROLES,"full") else None


def verify_inputs(cfg):
    policy = json.loads(POLICY.read_text())
    profile = json.loads((ROOT/"data/derived/restricted"/cfg["preparation"]/"profile.json").read_text())
    if digest(POLICY) != profile["policy_sha256"]:
        raise ValueError("Preparation policy changed")
    for relative, expected in profile["view_sha256"].items():
        file = ROOT/"data/derived/restricted"/cfg["preparation"]/relative
        if file.is_symlink() or digest(file) != expected:
            raise ValueError(f"View changed: {relative}")
    for name, expected in profile["source_sha256"].items():
        if digest(ROOT/"data/raw"/name) != expected:
            raise ValueError(f"Raw changed: {name}")
    return profile


def packet(sources, destination, budget):
    """Only controller-authorised observable artifacts; no raw data or verifier outputs."""
    destination.mkdir()
    catalogue = {}
    chunks = []
    remaining = budget
    for source in sources:
        name = source.name
        for report in ("report.md", "unresolved.md"):
            if (source/report).exists():
                text = (source/report).read_text()
                chunks.append(f"SUBMISSION {name}:\n{text[:2400]}")
                shutil.copyfile(source/report, destination/(name+"--"+report))
        for script in sorted(source.glob("step-*.py")):
            output = script.with_suffix(".stdout")
            if not output.exists():
                continue
            pyname, outname = name+"--"+script.name, name+"--"+output.name
            shutil.copyfile(script, destination/pyname)
            shutil.copyfile(output, destination/outname)
            events=[json.loads(line) for line in (source/"events.jsonl").read_text().splitlines()]
            step=int(script.stem.split("-")[1])
            eligible=any(e["kind"]=="python_returned" and e.get("step")==step and
                         e.get("exit")==0 and not e.get("stop") for e in events)
            if not eligible or not output.read_bytes().strip():
                continue
            catalogue[pyname] = {"output":outname,"script_path":str(script),
                                "output_path":str(output),"origin_role":source.name.split(".")[0]}
            if remaining > 0:
                excerpt = output.read_text(errors="replace")[:min(1200,remaining)]
                chunks.append(f"EVIDENCE {pyname} / {outname}:\n{excerpt}")
                remaining -= len(excerpt)
    text = "\n\n".join(chunks)
    # The complete bounded stdout and scripts stay available through the read-only evidence tool.
    return text[:budget], catalogue


def schema(actions, pairs, targets):
    fields = {k:{"type":"string"} for k in core.FIELDS}
    fields.update(action={"type":"string","enum":actions},code={"type":"string"},
                  report={"type":"string"},target={"type":"string"})
    claim = {k:{"type":"string"} for k in ("statement","script","output","evidence_line")}
    if pairs:
        claim["script"]["enum"]=sorted({p[0] for p in pairs})
        claim["output"]["enum"]=sorted({p[1] for p in pairs})
    if targets:
        fields["target"]["enum"]=targets
    fields["claims"]={"type":"array","maxItems":8,"items":{
        "type":"object","properties":claim,"required":list(claim)}}
    fields["questions"]={"type":"array","maxItems":3,"items":{"type":"object",
        "properties":{"to":{"type":"string","enum":list(ROLES)},"question":{"type":"string"}},
        "required":["to","question"]}}
    return {"type":"object","properties":fields,"required":list(fields)}


def freeze(study,condition,runs,label):
    core.save(study/condition/(label+".json"),
              {str(r.relative_to(study)):digest(r/"seal.json") for r in runs})
    core.event(study/"communications.jsonl","freeze",condition=condition,label=label,
               sources=[str(r.relative_to(study)) for r in runs])


def deliver(study,condition,sources,recipients,label):
    core.event(study/"communications.jsonl","delivery",condition=condition,label=label,
               senders=[str(r.relative_to(study)) for r in sources],recipients=list(recipients))


def joint(path,runs,title):
    text="# "+title+"\n\nEach section is its analyst's position. Disagreement remains visible.\n"
    for r in runs:
        file=r/"report.md"
        if not file.exists():
            file=r/"unresolved.md"
        text+="\n## "+r.name+"\n\n"
        text+=file.read_text() if file.exists() else "No report was produced; see the actual execution log.\n"
    with path.open("x") as f:f.write(text)


def smoke(cfg,study):
    """Probe the exact study launcher including its additional evidence mount."""
    docker,image,_=core.local_runtime(cfg)
    evidence=study/"isolation-evidence"
    evidence.mkdir()
    (evidence/"allowed.txt").write_text("engineering marker")
    policy=json.loads(POLICY.read_text())
    rows=[]
    for role in (*ROLES,"full"):
        view=permitted(cfg,role)
        headers={s["file"]:s["columns"] if role=="full" else s["roles"][role]
                 for s in policy.values() if role=="full" or role in s["roles"]}
        spec={"headers":headers,"forbidden":[str(ROOT/"data/raw"),str(ROOT/".git"),
                "/var/run/docker.sock",*[str(permitted(cfg,r)) for r in (*ROLES,"full") if r!=role]]}
        code=PROBE.replace("spec = json.load(sys.stdin)","spec = "+repr(spec))
        code+="\nassert Path('/evidence/allowed.txt').read_text() == 'engineering marker'\n"
        code+="try:\n Path('/evidence/blocked.txt').write_text('x')\nexcept OSError:\n pass\nelse:\n raise AssertionError('evidence writable')\n"
        stem=study/("isolation-"+role)
        name="probe-"+uuid4().hex
        result=core.execute(launch(docker,image,view,evidence,code,name),docker,name,stem)
        rows.append({"role":role,**result})
        if result["exit"] or result["stop"]:
            raise RuntimeError(f"Isolation probe failed: {role}")
    core.save(study/"isolation.json",rows)
