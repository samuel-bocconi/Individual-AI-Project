"""Researcher-only engineering check of the return-status interpretation observed in C."""
import csv
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
study=Path(sys.argv[1]).resolve()
path=ROOT/"data/raw/olist_order_reviews_dataset.csv"
with path.open(encoding="utf-8-sig",newline="") as file:
    rows=sum(1 for _ in csv.DictReader(file))
with path.open("rb") as file:
    physical_lines=sum(1 for _ in file)
# Deliberately use a successful command independent of the dataset to expose return semantics.
status=os.system("true")
result={"purpose":"Independent adjudication of the naturally generated C row-count error",
        "csv_records_excluding_header":rows,"physical_lines_in_raw_csv":physical_lines,
        "successful_command_os_system_return":status,
        "interpretation":"os.system returns process status, not stdout or a record count.",
        "original_script":"C/customer.position/step-01.py",
        "auditor_replay":"C/auditor.audit/step-01.py",
        "note":"Physical lines also differ from CSV records because comments can contain quoted newlines."}
with (study/"verification/exit-status-check.json").open("x") as file:
    json.dump(result,file,indent=2)
print(json.dumps(result,indent=2))
