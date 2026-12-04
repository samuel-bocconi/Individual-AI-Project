"""Package current source and preserved evidence; exclude raw data, credentials and models."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study', type=Path)
    parser.add_argument('--course', action='store_true',
                        help='Include the final course reports and retained development evidence')
    args = parser.parse_args()
    study = args.study.resolve()
    if study.parent != ROOT / 'results/exploratory-submission' or not (study / 'seal.json').is_file():
        raise ValueError('Select an existing completed exploratory study')
    out = ROOT / 'submission' / ('course-submission' if args.course else study.name)
    out.mkdir(parents=True, exist_ok=True)
    target = out / 'evidence-and-source.zip'
    if target.exists():
        raise FileExistsError('Move the existing bundle outside the submission folder before rebuilding')

    files = set()
    def add_tree(directory):
        for path in directory.rglob('*'):
            if (path.is_file() and not path.is_symlink() and
                    '__pycache__' not in path.parts and 'draft-history' not in path.parts and
                    path.name != '.DS_Store' and path.suffix not in ('.pyc', '.zip')):
                files.add(path)

    for name in ('src', 'verification', 'prompts', 'config', 'tests', 'docs'):
        add_tree(ROOT / name)
    for name in ('README.md', 'AGENTS.md', 'plan.md', 'mistakes.md', 'pyproject.toml',
                 '.python-version', '.gitignore', 'worker/Dockerfile',
                 'data/raw/.gitkeep', 'data/derived/restricted/.gitkeep', 'results/.gitkeep'):
        files.add(ROOT / name)
    if args.course:
        # Includes failed/development attempts so the submission does not select only successes.
        add_tree(ROOT / 'results')
    else:
        add_tree(study)
        prep = json.loads((study / 'protocol.json').read_text())['configuration']['preparation']
        files.add(ROOT / 'results/development' / prep / 'profile.json')
    # Exclude checksum documents that would otherwise introduce a circular ZIP hash.
    for path in out.iterdir():
        if path.is_file() and path.suffix in ('.md', '.pdf', '.csv', '.json', '.txt') and path.name not in (
                'checksums.json', 'submission-manifest.json'):
            files.add(path)
    manifest = {
        'study': study.name,
        'files': {str(p.relative_to(ROOT)): digest(p) for p in sorted(files)},
        'excluded': ['raw and derived data', 'model weights', 'credentials', 'virtual environment',
                     'Git history', 'caches', 'superseded reports and stage-approval handoffs',
                     'ZIP exports and circular export checksums'],
    }
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, path.relative_to(ROOT))
        archive.writestr('bundle-manifest.json', json.dumps(manifest, indent=2) + '\n')
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise ValueError('Bundle integrity check failed')
    if args.course:
        checksums = {p.name: digest(p) for p in sorted(out.iterdir())
                     if p.is_file() and p.name != 'checksums.json'}
        (out / 'checksums.json').write_text(json.dumps(checksums, indent=2) + '\n')
    print(f'{target}: {len(files)} source/evidence files, {target.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
