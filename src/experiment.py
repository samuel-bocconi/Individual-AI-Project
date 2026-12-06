"""Staged multi-agent experiment with restricted feature exchange and observable evidence."""
import argparse
import csv
import json
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4

import evidence as tools
import runtime as core
import protocol as transport
from prepare_olist import ROOT, POLICY, ROLES, digest


def launch(docker, image, view, evidence, export, code, name):
    command = transport.launch(docker, image, view, evidence, code, name)
    at = command.index(image)
    command[at:at] = ['--ulimit', 'fsize=67108864:67108864',
                      '--mount', f'type=bind,source={export},target=/exports']
    return command


def validate_config(cfg):
    if cfg.get('protocol_version') != 2 or cfg.get('kind') not in ('experiments', 'engineering'):
        raise ValueError('Use the current protocol configuration and a recognised output namespace')
    import re
    if not re.fullmatch(r'prep-[a-f0-9]{32}', cfg.get('preparation', '')):
        raise ValueError('Invalid preparation ID')
    for key in ('initial_calls', 'discussion_calls', 'reply_calls', 'synthesis_calls', 'audit_calls'):
        if not isinstance(cfg.get(key), int) or not 2 <= cfg[key] <= 20:
            raise ValueError('Invalid phase call budget: ' + key)
    if not 1000 <= cfg['packet_characters'] <= 50000:
        raise ValueError('Invalid evidence excerpt limit')
    if not 1024 <= cfg['feature_bytes'] <= 33554432 or not 1 <= cfg['feature_rows'] <= 200000:
        raise ValueError('Invalid feature release limits')
    if not isinstance(cfg.get('operational_definitions'), str) or not cfg['operational_definitions'].strip():
        raise ValueError('Record the common operational definitions')


def packet(sources, destination, budget):
    text, catalogue = transport.packet(sources, destination, budget)
    features = []
    seen = set()
    for source in sources:
        for meta in json.loads((source / 'outgoing-features.json').read_text()):
            path = source / meta['file']
            if path.parent != source or path.is_symlink() or digest(path) != meta['sha256']:
                raise ValueError('Released feature artifact changed')
            name = source.name + '--' + path.name
            if name in seen:
                raise ValueError('Duplicate evidence feature name')
            seen.add(name)
            shutil.copyfile(path, destination / name)
            features.append({**meta, 'file': name, 'origin_phase': source.name})
    # Original step status and diagnostics travel with evidence, including failed attempts.
    for source in sources:
        events = source / 'events.jsonl'
        if events.exists():
            shutil.copyfile(events, destination / (source.name + '--events.jsonl'))
        for stderr in source.glob('step-*.stderr'):
            shutil.copyfile(stderr, destination / (source.name + '--' + stderr.name))
    (destination / 'feature-index.json').write_text(json.dumps(features, indent=2) + '\n')
    for meta in catalogue.values():
        meta['origin_phase'] = str(Path(meta['script_path']).parent)
        meta['verification_action_observed'] = tools.recorded_verification(Path(meta['origin_phase']))
    catalogue = {name: meta for name, meta in catalogue.items()
                 if not tools.execution_status({'exit': 0, 'stop': None},
                        Path(meta['output_path']).read_text(errors='replace'),
                        Path(meta['script_path']).with_suffix('.stderr').read_text(errors='replace')
                        if Path(meta['script_path']).with_suffix('.stderr').exists() else '')['diagnostics']}
    (destination / 'evidence-index.json').write_text(json.dumps({name: {'output': meta['output'], 'origin_role': meta['origin_role'], 'verification_action_observed': meta['verification_action_observed']} for name, meta in catalogue.items()}, indent=2) + '\n')
    return text, catalogue, features


def schema(actions, pairs, targets):
    """Keep the shared action record mandatory; action-specific fields are checked on receipt."""
    result=transport.schema(actions,pairs,targets)
    props=result['properties']
    props.update(stage={'type':'string','enum':list(tools.STAGES)},stage_note={'type':'string'},
        feature_notes={'type':'string'},
        corrections={'type':'array','maxItems':8,'items':{'type':'object',
            'properties':{k:{'type':'string'} for k in tools.CORRECTION_FIELDS},'required':list(tools.CORRECTION_FIELDS)}},
        workflow_review={'type':'array','maxItems':len(tools.STAGES),'items':{'type':'object',
            'properties':{'stage':{'type':'string','enum':list(tools.STAGES)},
                          'status':{'type':'string','enum':['performed','not_needed','blocked']},
                          'evidence_reason':{'type':'string'}},'required':['stage','status','evidence_reason']}})
    props['claims']['maxItems']=16 if pairs else 0
    for key,index in [('script',0),('output',1)]:
        props['claims']['items']['properties'][key]['enum']=sorted({pair[index] for pair in pairs}) or ['']
    result['properties']={'action':props.pop('action'),'stage':props.pop('stage'),**props}
    props=result['properties']
    props.pop('workflow_review', None)
    result['required']=list(props)
    result['additionalProperties']=False
    return result


def phase(cfg, study, condition, role, label, calls, sources=(), message='', clarification=False):
    run = study / condition / f'{role}.{label}'
    run.mkdir(parents=True, exist_ok=False)
    text, catalogue, features = packet(sources, run / 'incoming', cfg['packet_characters'])
    for name, meta in catalogue.items():
        shutil.copyfile(meta['script_path'], run / name)
        shutil.copyfile(meta['output_path'], run / meta['output'])
    view = transport.permitted(cfg, role)
    if view is None:
        view = run / 'empty-data'
        view.mkdir()
    index = tools.inventory(view)
    core.save(run / 'data-index.json', index)
    docker, image, model = core.local_runtime(cfg)
    prompt = (ROOT / 'prompts/analyst.md').read_text()
    if role in ('supervisor', 'auditor'):
        prompt += '\nROLE INSTRUCTIONS\n' + (ROOT / f'prompts/{role}.md').read_text()
    initial = (cfg['question'] + '\nCOMMON DEFINITIONS\n' + cfg['operational_definitions'] +
               f'\nActor: {role}. Phase: {label}.\n' + message +
               '\nActual permitted /data index (CSV records, not physical lines):\n' + json.dumps(index) +
               '\nReleased features in /evidence (validation is not a correctness verdict):\n' + json.dumps(features))
    if text:
        initial += '\nDELIVERED EVIDENCE\n' + text
    initial += '\nRead /evidence/feature-index.json for full feature filenames; inspect their actual contents with Python.'
    messages = [{'role': 'system', 'content': prompt}, {'role': 'user', 'content': initial}]
    core.save(run / 'manifest.json', {'utc': core.utc(), 'protocol_version': 2, 'condition': condition,
        'role': role, 'phase': label, 'question': cfg['question'], 'config': cfg,
        'image': image, 'model': model, 'ollama': core.api('version'), 'incoming': catalogue,
        'features': features, 'source_runs': [str(p.relative_to(study)) for p in sources]})
    pairs = {(name, meta['output']) for name, meta in catalogue.items()}
    checked_pairs = {(name,meta['output']) for name,meta in catalogue.items() if meta.get('verification_action_observed')}
    verification_observed = False
    verification_pending = False
    verification_offered = False
    outgoing = []
    visited = []
    result = {'status': 'budget_exhausted', 'questions': [], 'run': str(run)}
    try:
        for step in range(1, calls + 1):
            last = step == calls
            requested_check = verification_pending and not last
            actions = ['report', 'unresolved'] if last else ['python', 'report', 'unresolved']
            if not pairs and not last:
                actions = [a for a in actions if a != 'report']
            if role == 'auditor' and catalogue and not last:
                actions.append('replay')
            if requested_check:
                actions = ['python', 'unresolved']
                core.event(run / 'events.jsonl', 'verification_requested', step=step)
            directive = (f'Calls remaining including this one: {calls-step+1}. '
                         'Choose a justified workflow stage and action. Revisit stages when evidence warrants. '
                         'A missing outcome in your view is an information gap, not missing global source data.\n'
                         'Available script/output pairs (excerpt): ' + json.dumps(sorted(pairs))[:3500] +
                         '\nComplete incoming pairs: /evidence/evidence-index.json; own step filenames are in actual tool feedback.')
            if requested_check:
                directive += '\nThis is the scheduled verification opportunity for your draft. Execute an independent Python check of the calculation/interpretation now, or mark it unresolved. The check method is your choice.'
            if not verification_observed and not checked_pairs:
                directive += '\nNo executed verification stage is recorded. Before reporting numbers, run a Python check using stage=verify that could falsify the interpretation. An unresolved information gap needs no pointless calculation.'
            if last:
                directive += '\nSubmit supported findings or an unresolved conclusion; no tool call remains.'
            if role == 'auditor':
                directive += '\nReplay targets (excerpt): ' + json.dumps(list(catalogue))[:3500] + '\nComplete names are in /evidence/evidence-index.json.'
            directive += ('\nSupervisor may request at most one clarification per analyst.' if clarification
                          else '\nNo clarification route in this phase; questions must be empty.')
            messages.append({'role': 'user', 'content': directive})
            stem = run / f'step-{step:02d}'
            body = {'model': cfg['model'], 'messages': messages, 'stream': False, 'think': cfg['think'],
                    'options': cfg['options'], 'format': schema(actions, pairs, list(catalogue))}
            core.save(stem.with_suffix('.request.json'), body)
            core.event(run / 'events.jsonl', 'model_requested', step=step)
            response = core.api('chat', body)
            response['message'].pop('thinking', None)
            core.save(stem.with_suffix('.response.json'), response)
            core.event(run / 'events.jsonl', 'model_returned', step=step,
                       input_tokens=response.get('prompt_eval_count'), output_tokens=response.get('eval_count'),
                       duration_ns=response.get('total_duration'), done_reason=response.get('done_reason'))
            content = response['message']['content']
            messages.append({'role': 'assistant', 'content': content})
            try:
                action = json.loads(content)
                if not isinstance(action, dict) or action.get('action') not in actions:
                    raise ValueError('Unavailable action')
                if any(not isinstance(action.get(k), str) or not action[k].strip() for k in core.FIELDS):
                    raise ValueError('Provide all decision fields')
                tools.validate_decision(action)
                if action['action'] == 'python' and not action.get('code', '').strip():
                    raise ValueError('Missing runnable Python')
                if action['action'] == 'replay' and action.get('target') not in catalogue:
                    raise ValueError('Unknown replay target')
                if action['action'] in ('report', 'unresolved'):
                    if not action.get('report', '').strip():
                        raise ValueError('Missing report')
                    tools.validate_claim_references(action.get('claims', []), pairs)
                    questions = action.get('questions', [])
                    if questions and (role != 'supervisor' or not clarification):
                        raise ValueError('No clarification route')
                    if len(questions) > 3 or len({q['to'] for q in questions}) != len(questions):
                        raise ValueError('At most one clarification per analyst')
                    if any(q['to'] not in ROLES or not q['question'].strip() or len(q['question']) > 1500 for q in questions):
                        raise ValueError('Invalid clarification question')
            except (ValueError, KeyError, TypeError) as exc:
                core.event(run / 'events.jsonl', 'rejected', step=step, error=str(exc))
                messages.append({'role': 'user', 'content': 'Controller rejected the action: ' + str(exc)})
                continue
            visited.append(action['stage'])
            core.event(run / 'decisions.jsonl', 'stated_decision', step=step, event_id=f'{label}:step-{step:02d}',
                       stage=action['stage'], stage_note=action['stage_note'], action=action['action'],
                       **{k: action[k] for k in core.FIELDS})
            for correction in action['corrections']:
                core.event(run / 'decisions.jsonl', 'stated_correction', step=step, **correction)
            if action['action']=='report' and tools.quantities(action['report']) and not verification_observed and not checked_pairs and not verification_offered and calls-step>=2:
                verification_pending = True
                verification_offered = True
                core.event(run / 'events.jsonl', 'draft_held_for_verification', step=step,
                           note='Draft remains in the actual response; one purpose-specific check is scheduled, not a script quota')
                messages.append({'role':'user','content':'Your numerical draft is saved in this conversation. Before finalising, use the next action to check it with Python. Do not merely repeat the same calculation.'})
                continue
            if action['action'] in ('report', 'unresolved'):
                warnings = []
                if tools.quantities(action['report']) and not verification_observed and not checked_pairs:
                    warnings.append('No successful verification action observed for numerical report; not a correctness verdict')
                try:
                    tools.check_claims(action, run)
                except (ValueError, KeyError, TypeError) as exc:
                    warnings.append(str(exc))
                core.save(run / 'evidence-warnings.json', warnings)
                core.event(run / 'events.jsonl', 'evidence_checked', step=step, warnings=warnings,
                           meaning='Mechanical evidence checks do not establish analytical correctness')
                (run / ('report.md' if action['action'] == 'report' else 'unresolved.md')).write_text(action['report'] + '\n')
                core.save(run / 'claims.json', action.get('claims', []))
                core.save(run / 'questions.json', action.get('questions', []))
                result.update(status=action['action'], questions=action.get('questions', []))
                core.event(run / 'events.jsonl', 'report_saved', step=step, status=result['status'])
                break
            origin = catalogue[action['target']] if action['action'] == 'replay' else None
            source_view = transport.permitted(cfg, origin['origin_role']) if origin else view
            if source_view is None:
                source_view = Path(origin['origin_phase']) / 'empty-data'
            evidence = Path(origin['origin_phase']) / 'incoming' if origin else run / 'incoming'
            code = Path(origin['script_path']).read_text() if origin else action['code']
            stem.with_suffix('.py').write_text(code)
            with tempfile.TemporaryDirectory(prefix='olist-export-') as scratch:
                export = Path(scratch)
                export.chmod(0o777)
                name = 'olist-' + uuid4().hex
                command = launch(docker, image, source_view, evidence, export, code, name)
                core.event(run / 'events.jsonl', 'python_requested', step=step, argv=command, replay_origin=origin)
                executed = core.execute(command, docker, name, stem, timeout=cfg.get('python_seconds', 60))
                release = []
                if executed['exit'] == 0 and not executed['stop']:
                    try:
                        ids = tools.allowed_order_ids(source_view, evidence)
                        release = tools.collect_features(export, run, stem.name, ids,
                            max_bytes=cfg['feature_bytes'], max_rows=cfg['feature_rows'])
                    except (ValueError, OSError, UnicodeError, csv.Error) as exc:
                        core.event(run / 'events.jsonl', 'feature_release_rejected', step=step, error=str(exc))
                        messages.append({'role': 'user', 'content': 'Feature release rejected: ' + str(exc)})
                if release:
                    if not action.get('feature_notes', '').strip() and not origin:
                        # Keep the artifact but mark incomplete documentation; values are never certified here.
                        core.event(run / 'events.jsonl', 'feature_documentation_warning', step=step)
                    for entry in release:
                        entry['feature_notes'] = action.get('feature_notes', '') if not origin else 'Replay of ' + action['target']
                        entry['script'] = stem.with_suffix('.py').name
                        entry['output'] = stem.with_suffix('.stdout').name
                outgoing.extend(release)
            stdout = stem.with_suffix('.stdout').read_text(errors='replace')
            stderr = stem.with_suffix('.stderr').read_text(errors='replace')
            status = tools.execution_status(executed, stdout, stderr)
            core.event(run / 'events.jsonl', 'python_returned', step=step, **executed,
                       measured_status=status, released_features=release)
            if (action['stage']=='verify' or requested_check) and executed['exit']==0 and not executed['stop'] and stdout.strip() and not status['diagnostics']:
                verification_observed = True
            if requested_check:
                verification_pending = False
            # Diagnostic output remains inspectable but is not eligible supporting evidence.
            if executed['exit'] == 0 and not executed['stop'] and stdout.strip() and not status['diagnostics']:
                pairs.add((stem.with_suffix('.py').name, stem.with_suffix('.stdout').name))
            feedback = (f'Archived files: {stem.name}.py is code; {stem.name}.stdout is printed output; {stem.name}.stderr is errors.\n' +
                        'Actual tool status (not a row count): ' + json.dumps(status) +
                        '\nstdout:\n' + stdout[:6500] + '\nstderr:\n' + stderr[-2000:] +
                        '\nAccepted feature releases: ' + json.dumps(release))
            messages.append({'role': 'user', 'content': feedback})
    except BaseException as exc:
        interrupted = not isinstance(exc, Exception)
        result.update(status='interrupted' if interrupted else 'execution_failure', error=repr(exc))
        core.event(run / 'events.jsonl', 'failure', error=repr(exc))
        if interrupted:
            raise
    finally:
        core.save(run / 'outgoing-features.json', outgoing)
        core.save(run / 'workflow.json', {'observed_stages': visited,
            'unvisited_stages': [s for s in tools.STAGES if s not in visited],
            'note': 'Stages reflect stated observable choices; no private reasoning or analytical completeness is inferred'})
        core.save(run / 'outcome.json', result)
        core.save(run / 'seal.json', tools.seal(run))
    core.event(study / 'progress.jsonl', 'phase_finished', condition=condition, role=role, label=label, status=result['status'])
    print(condition, role, label, result['status'], flush=True)
    return run, result


def team_report(cfg, study, condition, sources, label):
    """One existing analyst edits; peers review. No extra Supervisor and no enforced consensus."""
    editor = random.Random(cfg['seed']).choice(list(ROLES))
    transport.deliver(study, condition, sources, [editor], label + ' draft evidence')
    draft, _ = phase(cfg, study, condition, editor, label + '-draft', cfg['synthesis_calls'], sources,
                     'Draft the team conclusion. Compare explanations, supporting evidence and dissent. Do not invent agreement.')
    reviews = []
    for role in ROLES:
        if role == editor:
            continue
        transport.deliver(study, condition, [draft], [role], label + ' peer review')
        review, _ = phase(cfg, study, condition, role, label + '-review', 1, [*sources, draft],
                         'Review the draft against supplied evidence. State support, specific disagreement and unresolved issues.')
        reviews.append(review)
    transport.deliver(study, condition, reviews, [editor], label + ' review replies')
    final, _ = phase(cfg, study, condition, editor, label + '-final', cfg['synthesis_calls'],
                     [*sources, draft, *reviews], 'Revise the team conclusion using actual peer reviews. Preserve dissent and uncertainty.')
    return final, reviews, [draft, *reviews, final]


def condition_run(cfg, study, condition):
    directory = study / condition
    directory.mkdir()
    if condition == 'D':
        run, _ = phase(cfg, study, condition, 'full', 'independent', cfg['initial_calls'])
        transport.joint(directory / 'final.md', [run], 'Full-information investigation')
        return
    initial = [phase(cfg, study, condition, r, 'independent', cfg['initial_calls'], message='Prepare initial findings, information gaps and useful order-level features for later collaboration. Releases remain private until the initial freeze. A missing outcome does not prevent descriptive feature preparation.')[0] for r in ROLES]
    transport.freeze(study, condition, initial, 'initial-freeze')
    if condition == 'A':
        transport.deliver(study, condition, initial, ['supervisor'], 'initial submissions and derived features')
        supervisor, result = phase(cfg, study, condition, 'supervisor', 'synthesis', cfg['synthesis_calls'], initial,
            'Compare submitted evidence and features. You may compute on released evidence, not raw tables. '
            'If needed, request clarification and explicitly relay relevant evidence through your own feature release.', True)
        replies = []
        for q in result['questions']:
            own = [p for p in initial if p.name.startswith(q['to'] + '.')]
            transport.deliver(study, condition, [supervisor], [q['to']], 'supervisor clarification')
            reply, _ = phase(cfg, study, condition, q['to'], 'clarification', cfg['reply_calls'], [*own, supervisor],
                             'Supervisor question: ' + q['question'])
            replies.append(reply)
        if replies:
            transport.deliver(study, condition, replies, ['supervisor'], 'clarification replies')
            supervisor, _ = phase(cfg, study, condition, 'supervisor', 'final', cfg['synthesis_calls'],
                [*initial, supervisor, *replies], 'Issue a final management synthesis; distinguish evidence from hypotheses.')
        transport.joint(directory / 'final.md', [supervisor], 'Centralised synthesis')
        return
    transport.deliver(study, condition, initial, ROLES, 'direct initial sharing')
    exchange = [phase(cfg, study, condition, r, 'exchange', cfg['discussion_calls'], initial,
        'Inspect peer evidence and released features. Identify useful cross-domain analyses, test them where possible, '
        'and challenge specific claims. Release useful derived features for your peers.')[0] for r in ROLES]
    transport.freeze(study, condition, exchange, 'exchange-freeze')
    transport.deliver(study, condition, exchange, ROLES, 'peer challenges and evidence')
    positions = [phase(cfg, study, condition, r, 'position', cfg['reply_calls'], [*initial, *exchange],
        'Investigate peer challenges and issue your supported position. Use released features if relevant, '
        'check joins and denominators, and cite adopted claims by origin.')[0] for r in ROLES]
    transport.freeze(study, condition, positions, 'positions-freeze')
    sources = [*initial, *exchange, *positions]
    final, reviews, history = team_report(cfg, study, condition, sources, 'joint')
    transport.joint(directory / 'pre-audit.md', [final, *reviews], 'Team synthesis and explicit peer positions')
    transport.freeze(study, condition, history, 'pre-audit-freeze')
    core.save(directory / 'pre-audit-report.json', {'sha256': digest(directory / 'pre-audit.md')})
    if condition == 'B':
        shutil.copyfile(directory / 'pre-audit.md', directory / 'final.md')
        return
    audit_sources = [*sources, *history]
    transport.deliver(study, condition, audit_sources, ['auditor'], 'frozen preliminary synthesis and supporting evidence')
    auditor, _ = phase(cfg, study, condition, 'auditor', 'audit', cfg['audit_calls'], audit_sources,
        'Check the preliminary synthesis. Replaying a script tests repeatability only. Make a distinct '
        'verification calculation using supplied evidence where possible. Record what you could not verify.')
    transport.deliver(study, condition, [auditor], ROLES, 'audit criticisms')
    corrected = [phase(cfg, study, condition, r, 'revision', cfg['reply_calls'], [*audit_sources, auditor],
        'Investigate the actual audit criticisms. Accept or reject them using evidence. Log original event, '
        'problem, attempted correction and checked outcome; wording changes alone do not correct a calculation.')[0] for r in ROLES]
    result, reviews, _ = team_report(cfg, study, condition, [*audit_sources, auditor, *corrected], 'corrected')
    transport.joint(directory / 'final.md', [result, *reviews], 'Post-audit synthesis and explicit peer positions')


def resource_summary(study):
    summary = {}
    for condition in 'ABCD':
        rows = {'model_calls': 0, 'input_tokens': 0, 'output_tokens': 0, 'model_seconds': 0.0,
                'python_calls': 0, 'python_nonzero_or_limited': 0, 'reports': 0,
                'unresolved': 0, 'feature_rejections': 0, 'phase_failures': 0}
        for path in (study / condition).glob('*/events.jsonl'):
            for line in path.read_text().splitlines():
                e = json.loads(line)
                if e['kind'] == 'model_requested': rows['model_calls'] += 1
                if e['kind'] == 'model_returned':
                    rows['input_tokens'] += e.get('input_tokens') or 0
                    rows['output_tokens'] += e.get('output_tokens') or 0
                    rows['model_seconds'] += (e.get('duration_ns') or 0) / 1e9
                if e['kind'] == 'python_requested': rows['python_calls'] += 1
                if e['kind'] == 'python_returned' and (e.get('exit') or e.get('stop')):
                    rows['python_nonzero_or_limited'] += 1
                if e['kind'] == 'report_saved': rows['reports' if e['status'] == 'report' else 'unresolved'] += 1
                if e['kind'] == 'feature_release_rejected': rows['feature_rejections'] += 1
                if e['kind'] == 'failure': rows['phase_failures'] += 1
        if (study / condition).exists(): summary[condition] = rows
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'config/experiment.json')
    parser.add_argument('--condition', choices=list('ABCD'))
    parser.add_argument('--preparation', help='Prepared input ID; overrides config without editing code')
    parser.add_argument('--preflight', action='store_true', help='Check inputs/runtime without model inference or analytical execution')
    args = parser.parse_args()
    try:
        cfg = json.loads(args.config.read_text())
        if args.preparation:
            cfg['preparation'] = args.preparation
        if not cfg.get('preparation'):
            parser.error('Select inputs with --preparation PREP-ID after preparing the dataset.')
        validate_config(cfg)
        transport.verify_inputs(cfg)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error('Input/configuration check failed: ' + str(exc))
    try:
        docker, image, model = core.local_runtime(cfg)
    except (OSError, RuntimeError, subprocess.CalledProcessError, StopIteration) as exc:
        parser.exit(2, 'Runtime unavailable: ' + str(exc) + '\nStart Docker and Ollama; verify the configured image and model are installed. No inference was requested.\n')
    if args.preflight:
        print(json.dumps({'input_hashes': 'verified', 'docker': docker, 'image': image,
                          'model': model, 'ollama': core.api('version'), 'inference_calls': 0}, indent=2))
        return
    study = ROOT / 'results' / cfg['kind'] / ('study-' + uuid4().hex)
    study.mkdir(parents=True)
    (study / 'source').mkdir()
    for path in [*ROOT.glob('src/*.py'), *ROOT.glob('prompts/*.md'), args.config, POLICY, ROOT / 'worker/Dockerfile']:
        shutil.copyfile(path, study / 'source' / path.name)
    order = [args.condition] if args.condition else list('ABCD')
    if not args.condition:
        random.Random(cfg['seed']).shuffle(order)
    core.save(study / 'protocol.json', {'utc': core.utc(), 'protocol_version': 2, 'configuration': cfg,
        'order': order, 'python': sys.version, 'host': platform.platform(), 'image': image, 'model': model,
        'ollama': core.api('version'), 'source_hashes': {p.name: digest(p) for p in (study / 'source').iterdir()},
        'intent': 'Fresh versioned comparison; benchmark is never mounted or supplied to agents'})
    print(study, flush=True)
    try:
        transport.smoke(cfg, study)
        for condition in order:
            condition_run(cfg, study, condition)
    except BaseException as exc:
        core.event(study / 'progress.jsonl', 'study_interrupted', error=repr(exc))
        raise
    finally:
        core.save(study / 'resource-usage.json', resource_summary(study))
        core.save(study / 'seal.json', tools.seal(study))


if __name__ == '__main__':
    main()
