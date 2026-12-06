"""Evidence boundary: observable file index and validated feature releases."""
import csv
import io
from pathlib import Path
import re
from decimal import Decimal, InvalidOperation, localcontext
TOKEN = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?"
NUMBER = re.compile(rf"(?<![\w.])({TOKEN})\s*(%?)(?!\w)")
METRIC = re.compile(rf"^([^=:\n]+?)\s*[=:]\s*({TOKEN})\s*(%?)\s*$")
REFERENCE = re.compile(r"step-\d+\.(?:py|stdout|stderr)")

from prepare_olist import digest

STAGES = ('explore', 'clean', 'engineer', 'analyse', 'communicate', 'synthesise', 'verify', 'revise', 'report')
CORRECTION_FIELDS = ('original_event', 'problem', 'revealing_evidence', 'attempted_correction',
                     'reason', 'claimed_outcome', 'uncertainty')


def inventory(view):
    """Only metadata from this actor's actual permitted files, not a global schema."""
    result = []
    for path in sorted(view.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix != '.csv':
            raise ValueError('Unexpected entry in permitted data view')
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream)
            columns = next(reader)
            rows = sum(1 for _ in reader)
        result.append({'file': path.name, 'columns': columns, 'csv_records': rows,
                       'sha256': digest(path)})
    return result


def allowed_order_ids(view, incoming):
    """Constrain exported keys to orders actually available as data or released evidence."""
    ids = set()
    for path in [*view.glob('*.csv'), *incoming.glob('*.csv')]:
        if path.is_symlink():
            raise ValueError('Symlink in inputs')
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            if 'order_id' in (reader.fieldnames or []):
                ids.update(row['order_id'] for row in reader if row['order_id'])
    return ids


def collect_features(directory, run, stem, allowed_ids, *, max_bytes=33554432, max_rows=200000):
    """Release only a bounded, unique-order CSV. Reject links and arbitrary files.

    This checks transport and keys, not whether feature values or analytical choices are correct.
    Raw worker exports never become eligible evidence without this validation.
    """
    entries = list(directory.iterdir())
    if not entries:
        return []
    if len(entries) != 1 or entries[0].name != 'features.csv':
        raise ValueError('Export only /exports/features.csv; no other output files are accepted')
    path = entries[0]
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError('Feature export must be a regular file, without links')
    if path.stat().st_size > max_bytes:
        raise ValueError('Feature file exceeds the configured byte limit')
    data = path.read_bytes()
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline=''))
    columns = reader.fieldnames or []
    if not 2 <= len(columns) <= 13 or columns[0] != 'order_id' or len(set(columns)) != len(columns):
        raise ValueError('Use order_id first and 1-12 uniquely named derived features')
    if any(not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}', c) for c in columns):
        raise ValueError('Use short alphanumeric feature names')
    seen = set()
    profiles={c:{'blank_rows':0,'value_counts':{}} for c in columns[1:]}
    for row in reader:
        if None in row or any(v is None or len(v) > 256 or '\x00' in v for v in row.values()):
            raise ValueError('Malformed row or oversized/text-heavy feature value')
        key = row['order_id']
        if not key or key in seen or key not in allowed_ids:
            raise ValueError('Feature order_id must be unique and available to this actor')
        seen.add(key)
        for col,profile in profiles.items():
            value=row[col]
            if not value.strip():profile['blank_rows']+=1
            elif profile['value_counts'] is not None:
                counts=profile['value_counts'];counts[value]=counts.get(value,0)+1
                if len(counts)>10:profile['value_counts']=None
        if len(seen) > max_rows:
            raise ValueError('Feature row limit exceeded')
    if not seen:
        raise ValueError('Feature release has no records')
    target = run / (stem + '--features.csv')
    with target.open('xb') as stream:
        stream.write(data)
    warnings=[]
    if len(seen)<len(allowed_ids):warnings.append('Release omits available order identifiers; do not infer missing outcomes are zero.')
    for col,profile in profiles.items():
        if profile['value_counts'] is not None and len(profile['value_counts'])<=1:
            warnings.append('Only one or no nonblank value in '+col+'; a comparison group may be absent.')
    return [{'available_order_ids':len(allowed_ids),'omitted_available_order_ids':len(allowed_ids)-len(seen),
             'coverage_definition':'Distinct order IDs in permitted raw/evidence files, not an analytical denominator.',
             'column_profiles':profiles,'coverage_warnings':warnings,
             'file': target.name, 'rows': len(seen), 'columns': columns, 'sha256': digest(target),
             'validation': 'transport, shape and allowed keys only; analytical validity unverified'}]


def execution_status(executed, stdout, stderr):
    diagnostics = []
    if re.search(r'(?im)^(?:traceback|error\b|\w*error:|unhashable type:)', stdout + '\n' + stderr):
        diagnostics.append('Printed error diagnostic; inspect before citing')
    return {'process_exit': executed['exit'], 'stop_reason': executed['stop'],
            'stdout_observed': bool(stdout.strip()), 'stderr_observed': bool(stderr.strip()),
            'diagnostics': diagnostics, 'analytical_validity': 'not established by execution status'}


def validate_decision(action):
    if action.get('stage') not in STAGES:
        raise ValueError('Select a named workflow stage')
    if not isinstance(action.get('stage_note'), str) or not action['stage_note'].strip():
        raise ValueError('Explain the current stage and any justified omission or return to an earlier stage')
    if action.get('action') in ('report', 'unresolved'):
        review = action.get('workflow_review', [])
        if not isinstance(review, list) or any(not isinstance(e, dict) for e in review):
            raise ValueError('Stage review must be a list of stage/status/evidence entries')
        for entry in review:
            if entry.get('stage') not in STAGES or entry.get('status') not in ('performed','not_needed','blocked') or not entry.get('evidence_reason','').strip():
                raise ValueError('Stage review needs a known stage, status and evidence/reason')
    corrections = action.get('corrections')
    if not isinstance(corrections, list) or len(corrections) > 8:
        raise ValueError('Supply a bounded corrections list, empty if none')
    for entry in corrections:
        if not isinstance(entry, dict) or any(not isinstance(entry.get(k), str) or not entry[k].strip()
                                               for k in CORRECTION_FIELDS):
            raise ValueError('Correction entries must identify original evidence, action, rationale and claimed outcome')


def seal(directory):
    # Exclude the seal itself; hashing an open seal file creates an invalid self-reference.
    return {str(p.relative_to(directory)): digest(p) for p in sorted(directory.rglob('*'))
            if p.is_file() and p != directory / 'seal.json'}


def quantities(text):
    text = re.sub(r"(?m)^(\s*)\d+[.)]\s+", r"\1", text)
    return [(v.replace(",", ""), u) for v, u in NUMBER.findall(REFERENCE.sub("", text))]


def supported(claimed, printed):
    value, unit = claimed
    actual, actual_unit = printed
    if unit != actual_unit:
        return False
    try:
        expected = Decimal(value)
        with localcontext() as ctx:
            ctx.prec = max(50, len(actual) + len(value))
            return Decimal(actual.replace(",", "")).quantize(expected) == expected
    except InvalidOperation:
        return False


def check_claims(action, run):
    registered = set()
    for claim in action["claims"]:
        values = quantities(claim["statement"])
        lines = (run / claim["output"]).read_text(errors="replace").splitlines()
        quote = claim.get("evidence_line", "").strip()
        printed_text = "\n".join(lines)
        if not values and not quote:
            continue
        if not quote or quote not in printed_text:
            raise ValueError("evidence_line must quote an exact excerpt from the cited stdout.")
        printed = quantities(quote)
        if not values:
            registered.update((Decimal(v), u) for v,u in printed)
            continue
        if not all(any(supported(value, actual) for actual in printed) for value in values):
            raise ValueError("Claim value or percent unit differs from its referenced evidence excerpt.")
        registered.update((Decimal(v), u) for v,u in values)
    for value, unit in quantities(action["report"]):
        if (Decimal(value), unit) not in registered:
            raise ValueError(f"Report quantity {value}{unit} needs a supported claim at the same precision.")


def validate_claim_references(claims, available):
    if not isinstance(claims, list):
        raise ValueError('Claims must be a list')
    for claim in claims:
        if not isinstance(claim, dict) or not claim.get('statement', '').strip():
            raise ValueError('A claim needs a statement')
        if (claim.get('script'), claim.get('output')) not in available:
            raise ValueError('Claim must cite an exact available script/output pair')


def recorded_verification(phase):
    """Evidence of an executed check, not a verdict that its method was correct."""
    import json
    decisions=phase/'decisions.jsonl';events=phase/'events.jsonl'
    if not decisions.exists() or not events.exists(): return False
    steps={e['step'] for e in map(json.loads,decisions.read_text().splitlines())
           if e['kind']=='stated_decision' and e.get('stage')=='verify' and e.get('action') in ('python','replay')}
    rows=list(map(json.loads,events.read_text().splitlines()))
    steps.update(e['step'] for e in rows if e['kind']=='verification_requested')
    for event in rows:
        if event['kind']=='python_returned' and event['step'] in steps and event.get('exit')==0 and not event.get('stop'):
            out=phase/f"step-{event['step']:02d}.stdout"
            if out.exists() and out.read_bytes().strip() and not event.get('measured_status',{}).get('diagnostics'):
                return True
    return False


def worker_program(code, tables, publish=False):
    """Add transport helpers only; no feature definitions or statistical algorithm."""
    paths={item['table_id']:'/evidence/'+item['file'] for item in tables}
    prefix="import pandas as _tool_pd\n_tool_paths="+repr(paths)+"\n"
    prefix+=MERGE_DIAGNOSTICS
    prefix+='def load_table(table_id):\n'
    prefix+='    if table_id not in _tool_paths: raise ValueError("Unknown delivered table ID")\n'
    prefix+='    table = _tool_pd.read_csv(_tool_paths[table_id], dtype={"order_id": str})\n'
    prefix+='    print("TOOL_TABLE_LOADED:", table_id, "rows:", len(table))\n'
    prefix+='    return table\n'
    prefix+='_tool_scope={"__name__":"__main__", "load_table":load_table}\n'
    prefix+='exec(compile('+repr(code)+', "<analyst-code>", "exec"), _tool_scope)\n'
    if publish:
        prefix+='if "result" not in _tool_scope or not isinstance(_tool_scope["result"], _tool_pd.DataFrame): raise ValueError("publish_table requires a pandas DataFrame named result")\n'
        prefix+='_tool_scope["result"].to_csv("/exports/features.csv", index=False)\n'
        prefix+='print("TOOL_PUBLICATION_ROWS:", len(_tool_scope["result"]))\n'
        prefix+='print("TOOL_PUBLICATION_COLUMNS:", list(_tool_scope["result"].columns))\n'
    return prefix


def snapshot_evidence(incoming, received, tables, destination):
    """Freeze this tool call's files; later replies cannot change replay inputs."""
    import json,shutil
    destination.mkdir(parents=True,exist_ok=False)
    for folder in (incoming,received):
        if not folder.exists():continue
        for path in folder.iterdir():
            if path.name=='feature-index.json':continue
            if path.is_symlink() or not path.is_file():
                raise ValueError('Unexpected evidence entry')
            target=destination/path.name
            if target.exists():raise ValueError('Evidence name collision')
            shutil.copyfile(path,target)
    (destination/'feature-index.json').write_text(json.dumps(tables,indent=2)+'\n')
    return {p.name:digest(p) for p in sorted(destination.iterdir())}


def replay_evidence(origin):
    """Return the exact original evidence snapshot and reject altered files."""
    import json
    phase=Path(origin['origin_phase'])
    script=Path(origin['script_path'])
    record=phase/(script.stem+'.evidence.json')
    if not record.exists():return phase/'incoming'
    item=json.loads(record.read_text())
    folder=phase/item['directory']
    if not folder.resolve().is_relative_to(phase.resolve()) or folder.is_symlink():
        raise ValueError('Replay snapshot escapes originating phase')
    for name,value in item['sha256'].items():
        path=folder/name
        if path.parent!=folder or path.is_symlink() or digest(path)!=value:
            raise ValueError('Replay evidence changed')
    return folder


MERGE_DIAGNOSTICS = r"""
import json as _tool_json
import inspect as _tool_inspect
_tool_original_merge = _tool_pd.merge
_tool_merge_signature = _tool_inspect.signature(_tool_original_merge)
def _tool_frame_profile(frame):
    info={"rows":len(frame)}
    if isinstance(frame,_tool_pd.DataFrame):
        if "order_id" in frame.columns:
            info["unique_nonblank_order_ids"]=int(frame["order_id"].dropna().nunique())
        groups={}
        for col in frame.columns:
            series=frame[col]
            if not isinstance(series,_tool_pd.Series):continue
            values=series.dropna().astype(str)
            if values.nunique()<=10:
                groups[str(col)]={"nonmissing_value_counts":{str(k):int(v) for k,v in values.value_counts().items()},
                                  "missing_rows":int(series.isna().sum())}
        info["low_cardinality_columns"]=groups
    return info
def _tool_merge(left,right,*args,**kwargs):
    bound=_tool_merge_signature.bind_partial(left,right,*args,**kwargs)
    print("COVERAGE_JOIN_INPUT:",_tool_json.dumps({"left":_tool_frame_profile(left),"right":_tool_frame_profile(right),
          "how":bound.arguments.get("how","inner"),"on":bound.arguments.get("on"),
          "validate":bound.arguments.get("validate")},default=str))
    result=_tool_original_merge(left,right,*args,**kwargs)
    info=_tool_frame_profile(result)
    for side,frame in (("left",left),("right",right)):
        if isinstance(frame,_tool_pd.DataFrame) and "order_id" in frame.columns and "order_id" in result.columns:
            info[side+"_order_ids_absent_after_join"]=len(set(frame.order_id.dropna())-set(result.order_id.dropna()))
    info["meaning"]="Observed join coverage only. Check the intended grain, group sizes and exclusions before making a comparison."
    print("COVERAGE_JOIN_RESULT:",_tool_json.dumps(info,default=str))
    return result
_tool_pd.merge=_tool_merge
_tool_pd.DataFrame.merge=lambda self,right,*args,**kwargs:_tool_merge(self,right,*args,**kwargs)
"""
