"""One local research analyst, with observable model calls and isolated Python actions."""
import argparse
import csv
import hashlib
import json
import os
import platform
import selectors
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from check_isolation import worker_command
from prepare_olist import POLICY, ROOT, digest

FIELDS = ("decision", "rationale", "evidence", "assumptions", "uncertainty", "observation")
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def utc():
    return datetime.now(timezone.utc).isoformat()


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def event(path, kind, **details):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"utc":utc(), "kind":kind, **details}, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def api(endpoint, body=None):
    req = urllib.request.Request("http://127.0.0.1:11434/api/" + endpoint,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type":"application/json"})
    with LOCAL.open(req, timeout=360) as response:
        return json.load(response)


def environment(cfg):
    if (cfg["kind"], cfg["role"], cfg["condition"]) != ("development", "customer", "single-restricted"):
        raise ValueError("This runner supports only the approved Stage 3 development condition")
    import re
    if not re.fullmatch("prep-[a-f0-9]{32}", cfg["preparation"]):
        raise ValueError("Invalid preparation ID")
    prep = cfg["preparation"]
    view = ROOT / "data/derived/restricted" / prep / cfg["role"]
    profile = json.loads((ROOT / "results/development" / prep / "profile.json").read_text())
    policy = json.loads(POLICY.read_text())
    names = {s["file"] for s in policy.values() if cfg["role"] in s["roles"]}
    if (view.resolve() != view or digest(POLICY) != profile["policy_sha256"]
            or {p.name for p in view.iterdir()} != names):
        raise ValueError("View policy or inventory changed")
    for p in view.iterdir():
        if p.is_symlink() or not p.is_file() or digest(p) != profile["view_sha256"][f"{cfg['role']}/{p.name}"]:
            raise ValueError(f"Unverified view file {p.name}")
    docker = shutil.which("docker") or "/Applications/Docker.app/Contents/Resources/bin/docker"
    if sys.platform == "darwin" and "DOCKER_HOST" not in os.environ:
        os.environ["DOCKER_HOST"] = "unix://" + str(Path.home() / ".docker/run/docker.sock")
    image = subprocess.check_output([docker,"image","inspect","-f","{{.Id}}",cfg["image"]],text=True).strip()
    model = next(m for m in api("tags")["models"] if m["name"] == cfg["model"])
    return view, docker, image, model


def execute(command, docker, name, stem, timeout=45, limit=65536):
    """Bound each stream on the host. Destroy only this run's container on cancellation."""
    start = time.monotonic()
    stop = None
    with stem.with_suffix(".stdout").open("xb") as out, stem.with_suffix(".stderr").open("xb") as err:
        with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as proc, selectors.DefaultSelector() as streams:
            streams.register(proc.stdout, selectors.EVENT_READ, out)
            streams.register(proc.stderr, selectors.EVENT_READ, err)
            try:
                while streams.get_map() and not stop:
                    if time.monotonic()-start >= timeout:
                        stop = "timeout"
                        break
                    for key, _ in streams.select(0.25):
                        data = os.read(key.fd, 8192)
                        if not data:
                            streams.unregister(key.fileobj)
                            continue
                        remaining = limit - key.data.tell()
                        key.data.write(data[:remaining])
                        if len(data) > remaining:
                            stop = "output_limit"
                            break
            finally:
                if stop or sys.exc_info()[0]:
                    proc.kill()
                    proc.wait()
                    subprocess.run([docker,"rm","-f",name],capture_output=True,timeout=30)
            status = proc.wait(timeout=10)
    return {"exit":status,"stop":stop,"seconds":round(time.monotonic()-start,3)}


def validate(action, successful):
    if not isinstance(action,dict) or any(not isinstance(action.get(f),str) or
                                          not action[f].strip() for f in FIELDS):
        raise ValueError("Supply all six nonempty decision fields as strings")
    if action.get("action") == "python" and isinstance(action.get("code"),str) and action["code"].strip():
        return
    if action.get("action") != "report" or not isinstance(action.get("report"),str) or not action["report"].strip():
        raise ValueError("For python, include a nonempty code string with your runnable Python. For report, include report text.")
    if len(successful) < 2:
        raise ValueError("Investigate and check the evidence in at least two successful Python steps")
    claims = action.get("claims")
    if not isinstance(claims,list) or not claims:
        raise ValueError("Provide citations in claims")
    for claim in claims:
        if not isinstance(claim,dict) or not isinstance(claim.get("statement"),str) or not claim["statement"].strip():
            raise ValueError("Each claim needs a statement")
        if (claim.get("script"),claim.get("output")) not in successful:
            raise ValueError("Cite an existing successful script and matching stdout filename")


def response_schema(reporting, successful):
    fields = {key:{"type":"string"} for key in FIELDS}
    if reporting:
        fields.update(action={"type":"string","enum":["report"]},report={"type":"string"})
        claim = {"statement":{"type":"string"},
                 "script":{"type":"string","enum":sorted(pair[0] for pair in successful)},
                 "output":{"type":"string","enum":sorted(pair[1] for pair in successful)}}
        fields["claims"] = {"type":"array","items":{"type":"object","properties":claim,
                                                   "required":list(claim)}}
    else:
        fields.update(action={"type":"string","enum":["python"]},code={"type":"string"})
    return {"type":"object","properties":fields,"required":list(fields)}


def investigate(cfg, run, cfg_path):
    system = run / "events.jsonl"
    decisions = run / "decisions.jsonl"
    view,docker,image,model = environment(cfg)
    prompt_path = ROOT / "prompts/analyst.md"
    prompt = prompt_path.read_text()
    sources = run / "source"
    sources.mkdir()
    for path in (Path(__file__), ROOT/"src/check_isolation.py", ROOT/"src/prepare_olist.py",
                 cfg_path, prompt_path, ROOT/"worker/Dockerfile", POLICY):
        shutil.copyfile(path,sources/path.name)
    save(run / "manifest.json", {"config":cfg, "started":utc(), "run":run.name,
         "ollama":api("version"),"model":model,"image_id":image,"python":sys.version,
         "host":platform.platform(),"git":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
         "hashes":{str(p.relative_to(ROOT)):digest(p) for p in
                    (prompt_path,Path(__file__),ROOT/"src/check_isolation.py",POLICY,cfg_path,
                     ROOT/"results/development"/cfg["preparation"]/"profile.json")}})
    messages = [{"role":"system","content":prompt},{"role":"user","content":cfg["question"]}]
    successful = set()
    pending_problem = None
    for step in range(1,cfg["max_calls"]+1):
        reporting = len(successful) >= cfg["successful_steps"]
        if reporting:
            directive = "Report now. Use these exact script/output filename pairs: " + str(sorted(successful))
        else:
            directive = ("Run one concise Python investigation. Choose your method based on evidence. "
                         "You have these files under /data: " + ", ".join(sorted(p.name for p in view.iterdir())))
        messages.append({"role":"user","content":directive})
        stem = run / f"step-{step:02d}"
        body = {"model":cfg["model"],"messages":messages,"stream":False,"think":False,
                "format":response_schema(reporting,successful),"options":cfg["options"]}
        save(stem.with_suffix(".request.json"),body)
        pressure = None
        if sys.platform == "darwin":
            pressure = subprocess.run(["/usr/bin/memory_pressure","-Q"],text=True,
                                      capture_output=True,timeout=10).stdout.strip()
        event(system,"model_requested",step=step,request=stem.with_suffix(".request.json").name,
              host_memory_pressure_sample=pressure)
        response = api("chat",body)
        # Preserve observable answer and usage; never retain hidden reasoning fields.
        response["message"].pop("thinking",None)
        save(stem.with_suffix(".response.json"),response)
        event(system,"model_returned",step=step,response=stem.with_suffix(".response.json").name,
              input_tokens=response.get("prompt_eval_count"),output_tokens=response.get("eval_count"),
              duration_ns=response.get("total_duration"),loaded_models=api("ps")["models"])
        message = response["message"]["content"]
        messages.append({"role":"assistant","content":message})
        try:
            action=json.loads(message)
            validate(action,successful)
        except (ValueError,TypeError) as exc:
            pending_problem = {"step":step,"problem":str(exc),"evidence":stem.with_suffix(".response.json").name}
            feedback=f"Step {step} rejected: {exc}. Correct the structure or evidence reference."
            event(system,"action_rejected",step=step,problem=str(exc))
            messages.append({"role":"user","content":feedback})
            continue
        event(decisions,"stated_decision",step=step,prior_step=step-1 or None,
              action=action["action"],**{k:action[k] for k in FIELDS})
        correction = pending_problem
        pending_problem = None
        if correction:
            event(decisions,"response_to_problem",step=step,original=correction,
                  attempted_action=action["decision"],reason=action["rationale"],
                  observation=action["observation"])
        if action["action"] == "report":
            (run/"report.md").write_text(action["report"]+"\n")
            with (run/"claims.csv").open("x",newline="") as f:
                w=csv.writer(f); w.writerow(["claim_id","statement","script","output","status"])
                for i,c in enumerate(action["claims"],1):
                    w.writerow([f"C{i}",c["statement"],c["script"],c["output"],"pending verification"])
            event(system,"report_saved",step=step)
            return
        script=stem.with_suffix(".py")
        script.write_text(action["code"])
        name=f"{run.name}-{step}"
        command=worker_command(docker,image,view,action["code"],name)
        event(system,"python_requested",step=step,script=script.name,argv=command)
        result=execute(command,docker,name,stem)
        out=stem.with_suffix(".stdout")
        err=stem.with_suffix(".stderr")
        event(system,"python_returned",step=step,stdout=out.name,stderr=err.name,**result)
        if result["exit"]==0 and not result["stop"]:
            successful.add((script.name,out.name))
        else:
            pending_problem = {"step":step,"problem":result,"evidence":err.name,"script":script.name}
        if correction:
            event(system,"correction_execution",step=step,original=correction,execution=result,
                  stdout=out.name,stderr=err.name,analytical_verification="pending")
        feedback=(f"Actual step {step}, script {script.name}, output {out.name}. Status {result}. "
                  f"stdout:\n{out.read_bytes()[:3500].decode(errors='replace')}\n"
                  f"stderr:\n{err.read_bytes()[-2000:].decode(errors='replace')}\n"
                  "Record observations, then choose your next action. "
                  f"Remaining model calls: {cfg['max_calls']-step}.")
        messages.append({"role":"user","content":feedback})
    raise RuntimeError("Model-call budget exhausted before a valid report")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,default=ROOT/"config/stage3.json")
    args=parser.parse_args()
    cfg=json.loads(args.config.read_text())
    run=ROOT/"results/development"/("analyst-"+uuid4().hex)
    run.mkdir(exist_ok=False)
    print(run,flush=True)
    try:
        investigate(cfg,run,args.config.resolve())
    except BaseException as exc:
        event(run/"events.jsonl","incomplete",error=repr(exc))
        raise
    finally:
        save(run/"seal.json",{str(p.relative_to(run)):digest(p) for p in run.rglob("*") if p.is_file()})


if __name__=="__main__":
    main()
