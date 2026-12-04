"""Create a self-contained source/evidence bundle, excluding raw data, credentials and models."""
import argparse
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",type=Path)
    args=parser.parse_args()
    study=args.study.resolve()
    if study.parent!=ROOT/"results/exploratory-submission":
        raise ValueError("Select an actual exploratory study directory")
    out=ROOT/"submission"/study.name
    target=out/"evidence-and-source.zip"
    if target.exists():
        raise FileExistsError("Preserve earlier bundles; choose a fresh export path")
    files=[]
    for name in ("src","verification","prompts","config","tests","docs"):
        files.extend(p for p in (ROOT/name).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    files.extend(ROOT/name for name in ("README.md","AGENTS.md","plan.md","mistakes.md",
                                       "pyproject.toml",".python-version",".gitignore","worker/Dockerfile"))
    config=json.loads((study/"protocol.json").read_text())["configuration"]
    files.append(ROOT/"results/development"/config["preparation"]/"profile.json")
    for marker in (ROOT/"data/raw/.gitkeep",ROOT/"data/derived/restricted/.gitkeep",ROOT/"results/.gitkeep"):
        files.append(marker)
    files.extend(p for p in study.rglob("*") if p.is_file())
    files.extend(p for p in out.iterdir() if p.is_file() and p!=target)
    with zipfile.ZipFile(target,"x",compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(set(files)):
            archive.write(path,path.relative_to(ROOT))
    print(target)


if __name__=="__main__":
    main()
