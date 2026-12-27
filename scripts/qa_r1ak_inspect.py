"""Inspect every source and control on the self-contained reader with network disabled."""
from pathlib import Path
import sys,json,shutil
from hashlib import sha256
from playwright.sync_api import sync_playwright


def run(html,root):
    root.mkdir(exist_ok=False)
    def pin(path):
        return sha256(path.read_bytes()).hexdigest()
    result=dict(index=pin(html),errors=[],passed=False,frames={})
    errors=result['errors']
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        try:
            for width in (1280,320):
                p=b.new_page(viewport=dict(width=width,height=850))
                p.context.set_offline(True)
                p.on('console',lambda e:errors.append(e.text[:130]) if e.type=='error' else None)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.set_content(html.read_text())
                for key in ('p5','p4','p3'):
                    p.click(f'label[for="{key}"]')
                    for version in ('original','study'):
                        p.click(f'label[for="{version}"]')
                        assert p.locator('article:visible').count()==1
                        assert p.locator('.'+key+' svg:visible').count()==2
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                        name=f'{width}-{key}-{version}'
                        f=root/(name+'.jpg')
                        p.screenshot(path=f,full_page=True,quality=94)
                        result['frames'][name]=dict(sha256=pin(f))
                        assert not errors
                    assert pin(f)!=result['frames'][f'{width}-{key}-original']['sha256']
                p.close()
            result['passed']=True
        finally:
            b.close()
            (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
