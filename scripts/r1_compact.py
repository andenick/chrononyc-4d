"""Encode private review derivatives losslessly in a separate, audited build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from PIL import Image
from r1_candidate_audit import audit

ROOT = Path(__file__).resolve().parents[1]


def encode(source, dest):
    with Image.open(source) as original:
        original.save(dest, format='WEBP', lossless=True, quality=90, method=6, exact=True)
        with Image.open(dest) as copy:
            raw=original.convert('RGBA').tobytes()
            if original.size!=copy.size or raw!=copy.convert('RGBA').tobytes():
                raise ValueError('Image changed '+str(source))
    return sha256(raw).hexdigest()


def compact(source, destination):
    source, destination = source.resolve(),destination.resolve()
    if source.is_relative_to(ROOT) or destination.is_relative_to(ROOT) or destination.is_relative_to(source):
        raise ValueError('Use separate private directories outside the checkout')
    if destination.exists() or any(p.is_symlink() for p in source.rglob('*')):
        raise ValueError('Need a new directory and an unlinked source')
    baseline=audit(source)
    with TemporaryDirectory(dir=destination.parent) as temp:
        work=Path(temp)
        shutil.copytree(source,work,dirs_exist_ok=True)
        report=[]
        for file in sorted((work/'review').glob('*/scene.json')):
            doc=json.loads(file.read_bytes())
            for layer in doc['images'].values():
                # Retain both legacy pilots' PNG fallbacks and the original receipts.
                if not layer['path'].startswith('review/'):
                    continue
                src=work/layer['path']
                if src.parent.resolve()!=file.parent or src.suffix!='.png':
                    raise ValueError('Unexpected review asset')
                dest=src.with_suffix('.webp')
                rgba=encode(src,dest)
                layer['source_png_sha256']=layer['sha256']
                layer['sha256']=sha256(dest.read_bytes()).hexdigest()
                layer['path']=dest.relative_to(work).as_posix()
                report.append(dict(path=layer['path'],rgba_sha256=rgba,bytes=dest.stat().st_size,
                                   png_sha256=layer['source_png_sha256'],webp_sha256=layer['sha256']))
                src.unlink()
            file.write_text(json.dumps(doc,separators=(',',':'),allow_nan=False))
        result=audit(work)
        if len(report)!=12 or result['above_release_budget']:
            raise ValueError('Incomplete or oversized review build')
        result['verified_derivatives']=report
        result['original_build']=baseline['sha256']
        work.rename(destination)
        return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('report',type=Path)
    args=cli.parse_args()
    result=compact(args.source,args.destination)
    args.report.write_text(json.dumps(result,indent=2)+'\n')
    print('Exact RGBA matches',len(result['verified_derivatives']),'Default MiB',result['default_tree_bytes']/2**20)
