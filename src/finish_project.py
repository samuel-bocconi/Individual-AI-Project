"""One local command to run a fresh exploratory study and generate its evidence/report."""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/"results/exploratory-submission"
before=set(folder.glob("study-*")) if folder.exists() else set()
subprocess.run([sys.executable,str(ROOT/"src/study.py")],cwd=ROOT,check=True)
created=set(folder.glob("study-*"))-before
if len(created)!=1:
    raise RuntimeError("Cannot identify one new study; inspect the run folders.")
study=created.pop()
subprocess.run([sys.executable,str(ROOT/"verification/study_reference.py"),str(study)],cwd=ROOT,check=True)
subprocess.run([sys.executable,str(ROOT/"src/write_submission.py"),str(study)],cwd=ROOT,check=True)
print("Local report generated. Review claims before interpreting comparisons:",study)
