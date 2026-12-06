"""Time-bounded paired comparison from sealed, pre-communication analyst work."""
import argparse
import json
import shutil
import signal
from uuid import uuid4

import experiment as ex
from prepare_olist import ROOT, ROLES, digest

core, transport = ex.core, ex.transport


class Deadline(BaseException):
    pass


def deadline(signum, frame):
    raise Deadline("Comparison inference time limit reached")


def copy_phase(source, target):
    if ex.tools.seal(source) != json.loads((source / 'seal.json').read_text()):
        raise ValueError(f'Phase seal mismatch: {source}')
    return shutil.copytree(source, target / source.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent_study')
    args = parser.parse_args()
    parent = ROOT / 'results/experiments' / args.parent_study
    original = json.loads((parent / 'protocol.json').read_text())
    cfg = original['configuration'].copy()
    cfg.update(options={**cfg['options'], 'num_predict': 1050}, packet_characters=10000,
               requests_per_condition=2, evidence_reply_calls=1)
    ex.validate_config(cfg)
    transport.verify_inputs(cfg)
    _, image, model = core.local_runtime(cfg)
    if image != original['image'] or model['digest'] != original['model']['digest']:
        raise ValueError('Runtime differs from common initial phase')
    study = parent.parent / ('paired-' + uuid4().hex)
    study.mkdir()
    shutil.copytree(parent / 'source', study / 'source')
    for file in (study / 'source').iterdir():
        candidates = [ROOT / d / file.name for d in ('src','prompts','config','worker')]
        current = next(p for p in candidates if p.exists())
        if digest(file) != digest(current):
            raise ValueError(f'Changed source: {file.name}')
    shutil.copyfile(__file__, study / 'source/paired_sample.py')
    inherited = json.loads((parent / 'C/initial-freeze.json').read_text())
    core.save(study / 'protocol.json', dict(kind='deadline-limited paired exploratory block',
        utc=core.utc(), parent=parent.name, shared_initial=inherited, configuration=cfg,
        design='D fresh; A/B/C reuse identical independent submissions; C inherits B joint report and supporting evidence.',
        inference_limit_minutes=39, image=image, model=model, order=list('DABC'),
        calls={'D':6,'A_supervisor':5,'B_exchange_each':3,'B_editor':3,'C_audit':3,'C_revision_each':2,'C_editor':2},
        note='Different phase and output budgets from the common initial work. One paired case, no independent replications.'))
    print(study, flush=True)
    imported = {}
    def phase(condition, role, label, calls, sources=(), message=''):
        message += ' Be concise. Use short scripts. Prioritise a direct answer, citing actual results and reporting gaps.'
        return ex.phase(cfg, study, condition, role, label, calls, sources, message)[0]

    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(39*60)
    try:
        transport.smoke(cfg, study)
        for condition in 'DABC':
            (study / condition).mkdir()
            imported[condition] = []
            if condition != 'D':
                for role in ROLES:
                    source = parent / 'C' / (role+'.independent')
                    if digest(source/'seal.json') != inherited['C/'+source.name]:
                        raise ValueError('Initial freeze mismatch')
                    imported[condition].append(copy_phase(source, study / condition))
                transport.freeze(study, condition, imported[condition], 'initial-freeze')
        run = phase('D','full','independent',6)
        transport.joint(study/'D/final.md',[run],'Full-information investigation')
        initial = imported['A']
        transport.deliver(study,'A',initial,['supervisor'],'common initial reports')
        run = phase('A','supervisor','synthesis',5,initial,'Synthesise findings. Request specific analyst evidence if needed; evaluate competing explanations.')
        transport.joint(study/'A/final.md',[run],'Centralised synthesis')
        initial = imported['B']
        transport.deliver(study,'B',initial,ROLES,'direct initial sharing')
        peers = [phase('B',r,'exchange',3,initial,'Read peer submissions. Test or challenge their evidence and state your position.') for r in ROLES]
        transport.freeze(study,'B',peers,'exchange-freeze')
        editor = 'commercial'
        sources = [*peers,*transport.evidence_replies(study,'B'),*initial]
        transport.deliver(study,'B',sources,[editor],'prepare joint conclusion with dissent')
        joint = phase('B',editor,'joint-final',3,sources,'Write the joint management conclusion, identifying disagreements and evidence gaps.')
        transport.joint(study/'B/final.md',[joint,*peers],'Joint conclusion and peer positions')
        # The exact B dossier is inherited under C. Preserve each original manifest and lineage.
        c_initial = imported['C']
        c_shared = [copy_phase(p,study/'C') for p in [joint,*peers,*transport.evidence_replies(study,'B')]]
        transport.freeze(study,'C',c_shared,'pre-audit-freeze')
        shutil.copyfile(study/'B/final.md', study/'C/pre-audit.md')
        core.save(study/'C/inheritance.json',{'source':'B/final.md','sha256':digest(study/'C/pre-audit.md'),
            'phases':[p.name for p in c_shared]})
        # Reserve inherited reply numbers so new publications cannot collide with copied paths.
        if (study/'evidence-requests.jsonl').exists():
            for line in (study/'evidence-requests.jsonl').read_text().splitlines():
                e=json.loads(line)
                if e['condition']=='B' and e['kind']=='evidence_requested':
                    core.event(study/'evidence-requests.jsonl','evidence_requested',condition='C',inherited=True,origin=e['request_id'])
        dossier = [*c_shared,*c_initial]
        transport.deliver(study,'C',dossier,['auditor'],'frozen pre-audit dossier')
        auditor = phase('C','auditor','audit',3,dossier,'Audit the joint conclusion against the supplied scripts and outputs. Identify verified errors and unresolved claims.')
        transport.deliver(study,'C',[auditor],ROLES,'criticisms for investigation')
        corrected = [phase('C',r,'revision',2,[auditor,*dossier],'Investigate the audit. State what was corrected, supported or remains unresolved.') for r in ROLES]
        sources = [*corrected,auditor,*dossier,*[p for p in transport.evidence_replies(study,'C') if p not in dossier]]
        transport.deliver(study,'C',sources,[editor],'post-audit revision')
        final = phase('C',editor,'corrected-final',2,sources,'Write the post-audit conclusion. Cite actual corrections and distinguish remaining uncertainties.')
        transport.joint(study/'C/final.md',[final,*corrected],'Post-audit conclusion and analyst revisions')
    except Deadline:
        core.event(study/'progress.jsonl','deadline_reached')
    finally:
        signal.alarm(0)
        core.save(study/'shared-phases.json',{c:[p.name for p in ps] for c,ps in imported.items()})
        core.save(study/'seal.json',ex.tools.seal(study))


if __name__ == '__main__':
    main()
