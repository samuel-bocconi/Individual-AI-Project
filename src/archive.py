"""Package and verify frozen execution evidence without expanding it into Git."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile
from prepare_olist import ROOT,digest


def verify(path):
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(set(names))!=len(names) or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts for n in names):
            raise ValueError('Unsafe or duplicate archive paths')
        manifest=json.loads(archive.read('manifest.json'))
        for name,expected in manifest['files'].items():
            if hashlib.sha256(archive.read(name)).hexdigest()!=expected:
                raise ValueError('Evidence hash mismatch: '+name)
        checked=0
        for name in names:
            if PurePosixPath(name).name!='seal.json':continue
            base=PurePosixPath(name).parent
            for relative,expected in json.loads(archive.read(name)).items():
                file=str(base/relative)
                if hashlib.sha256(archive.read(file)).hexdigest()!=expected:
                    raise ValueError('Original seal mismatch: '+file)
                checked+=1
        return {'files':len(manifest['files']),'seal_entries_checked':checked,'status':'verified'}


def pack(inputs,target):
    files=set()
    for folder in inputs:
        folder=folder.resolve()
        if not folder.is_relative_to(ROOT.resolve()/'results') or not (folder/'seal.json').exists():
            raise ValueError('Select a sealed run inside this checkout results/ directory')
        files.update(p for p in folder.rglob('*') if p.is_file() and not p.is_symlink())
    target.parent.mkdir(parents=True,exist_ok=True)
    manifest={'description':'Observable execution evidence; consult each run protocol for classification',
              'files':{str(p.relative_to(ROOT.resolve())):digest(p) for p in sorted(files)}}
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(files):archive.write(p,p.relative_to(ROOT.resolve()))
        archive.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    result=verify(target)
    target.with_suffix('.sha256').write_text(digest(target)+'  '+target.name+'\n')
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('pack');p.add_argument('inputs',type=Path,nargs='+');p.add_argument('--output',type=Path,required=True)
    p=sub.add_parser('verify');p.add_argument('archive',type=Path)
    args=parser.parse_args()
    print(json.dumps(pack(args.inputs,args.output) if args.action=='pack' else verify(args.archive),indent=2))


if __name__=='__main__':main()
