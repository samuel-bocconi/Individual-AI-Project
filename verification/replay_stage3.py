"""Researcher replay of successful analyst scripts under their original isolation policy."""
import argparse
import json
from pathlib import Path
import sys
from uuid import uuid4

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from run_analyst import ROOT, digest, environment, execute, save, worker_command


def replay(run):
    manifest=json.loads((run/"manifest.json").read_text())
    for name,value in json.loads((run/"seal.json").read_text()).items():
        if digest(run/name)!=value:
            raise ValueError(f"Sealed artifact changed: {name}")
    view,docker,image,model=environment(manifest["config"])
    if image!=manifest["image_id"]:
        raise ValueError("Worker image changed")
    target=ROOT/"results/development"/("replay-"+uuid4().hex)
    target.mkdir()
    observations=[]
    for line in (run/"events.jsonl").read_text().splitlines():
        e=json.loads(line)
        if e["kind"]!="python_returned" or e["exit"]!=0 or e["stop"]:
            continue
        stem=f"step-{e['step']:02d}"
        code=(run/(stem+".py")).read_text()
        name=target.name+"-"+stem
        outcome=execute(worker_command(docker,image,view,code,name),docker,name,target/stem)
        observations.append({"script":stem+".py","result":outcome,"stdout_match":
                             digest(target/(stem+".stdout"))==digest(run/e["stdout"]),
                             "stderr_match":digest(target/(stem+".stderr"))==digest(run/e["stderr"])})
    save(target/"replay.json",{"run":run.name,"image":image,"scripts":observations})
    print(target)
    return observations


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    observations=replay(parser.parse_args().run)
    if not observations or any(not r["stdout_match"] or not r["stderr_match"] or r["result"]["exit"]
                               or r["result"]["stop"] for r in observations):
        raise SystemExit("Replay differed from the original execution")
