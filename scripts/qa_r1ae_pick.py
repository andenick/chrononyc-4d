"""Private desktop QA for divider hit testing and superseded aerial requests.

Usage: python scripts/qa_r1ae_pick.py ROOT OUT
"""
import sys
from io import BytesIO

from qa_r1ae_divider import (Host, ThreadingHTTPServer, Thread, partial, digest,
                            sync_playwright, shutil, Path, json, STABLE, np, Image, b64decode)

TIMEOUT = 180_000


def run(root, out, models=False):
    out.mkdir(parents=True, exist_ok=True)
    errors, frames = [], {}
    report = dict(index=digest((root / 'index.html').read_bytes()), frames=frames,
                  errors=errors, models=models, passed=False, viewport=[1440, 900])

    def save():
        (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')

    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Host, directory=root)) as host, sync_playwright() as pw:
        Thread(target=host.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{host.server_port}/'
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'), timeout=TIMEOUT,
                                     args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        report['browser'] = browser.version
        p = browser.new_page(viewport=dict(width=1440, height=900), reduced_motion='reduce')
        p.set_default_timeout(TIMEOUT)
        p.set_default_navigation_timeout(TIMEOUT)
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.on('console', lambda e: errors.append(e.text[:500]) if e.type == 'error' else None)
        p.on('request', lambda r: errors.append(r.url[:150]) if not r.url.startswith((url, 'blob:', 'data:')) else None)
        grip = p.locator('#source-grip')
        toggle = p.locator('#compare-source')
        overlay = p.locator('#models-on-aerial')
        inspector = p.locator('#inspector-body')

        def ready(image):
            p.wait_for_selector(f'#aerial-status[data-state="ready"][data-image="{image}"]')
            p.evaluate('window.stable=null')
            p.wait_for_function(STABLE)

        def shot(key):
            rec = p.evaluate("""async()=>{
              for(let i=0;i<2;i++)await new Promise(requestAnimationFrame);
              const el=id=>document.getElementById(id), a=el('aerial-status'), g=el('source-grip'),
                t=el('compare-source'), c=el('viewport-canvas').getBoundingClientRect();
              return {state:a.dataset.state,image:+a.dataset.image,label:a.textContent,
                year:+el('hud-year').textContent,pilot:document.querySelector('[data-pilot].active').dataset.pilot,
                selected:+document.querySelector('[data-ortho].active').dataset.ortho,
                visible:!!g.getClientRects().length,models:!!el('models-on-aerial')?.checked,checked:t.checked,disabled:t.disabled,
                percent:+g.getAttribute('aria-valuenow'),divider:el('source-divider').getBoundingClientRect().x,
                canvas:[c.x,c.y,c.width,c.height],badge:el('inspector-badge').textContent,
                inspector:el('inspector-body').innerText};
            }""")
            data = p.screenshot(path=out / (key + '.jpg'), quality=93)
            frames[key] = dict(**rec, sha256=digest(data))
            save()
            print(key, rec['label'], rec['badge'], flush=True)
            assert not errors, errors
            return rec

        def active(rec, year):
            assert rec['state'] == 'ready' and rec['image'] == rec['selected'] == year
            assert rec['visible'] and rec['checked'] and not rec['disabled']
            assert 'Aerial left' in rec['label']
            assert ('Models right' if rec['models'] else 'Scene right') in rec['label']

        def source():
            # Read the WebGL canvas in a render frame, excluding DOM and the scene side.
            encoded = p.evaluate("""async()=>{
              await new Promise(requestAnimationFrame);
              return document.querySelector('#viewport-canvas').toDataURL().split(',')[1];
            }""")
            with Image.open(BytesIO(b64decode(encoded))) as im:
                return np.asarray(im.convert('RGB'), dtype=np.int16)[180:-130, 20:int(im.width*.80)]

        try:
            p.goto(url + '?audit=1')
            p.wait_for_selector('#moment-presets button')
            ready(1951)
            with p.expect_response('**/eastern_pkwy_buildings.geojson'):
                p.click('[data-pilot="eastern_pkwy"]')
            p.get_by_text('2026 Cultural Spine', exact=True).click()
            ready(2024)
            toggle.check()
            if models:
                overlay.check()
            grip.press('End')
            before = inspector.inner_text()
            assert p.locator('#inspector-badge').text_content() == 'Click mesh'
            p.mouse.click(742, 728)
            blocked = shot('bk-source-arch')
            active(blocked, 2024)
            assert blocked['models']==models
            assert blocked['year'] == 2026 and blocked['percent'] == 85 and blocked['divider'] > 742
            assert blocked['inspector'] == before and blocked['badge'] == 'Click mesh'

            grip.press('Home')
            for x, y, lp in [(742, 728, 'LP-00821'), (632, 453, 'LP-01963')]:
                p.mouse.click(x, y)
                inspector.get_by_text(lp, exact=False).first.wait_for(state='attached')
                rec = shot('bk-scene-' + lp)
                active(rec, 2024)
                assert rec['models']==models
                assert rec['percent'] == 15 and rec['divider'] < x
                assert lp in rec['inspector'] and 'v2.0' in rec['badge']
                if lp == 'LP-00821':
                    assert 'LOCKED OFF' in rec['inspector']
                    field = inspector.get_by_text('allow_shader_windows', exact=True)
                    assert field.evaluate('e=>e.nextElementSibling.textContent.trim()') == 'false'

            grip.press('End')
            baseline = source()
            assert baseline.std() > 1
            held = []
            pattern = '**/eastern_pkwy/ortho_1924_bw.ktx2'
            p.route(pattern, lambda route: held.append(route), times=1)
            with p.expect_request(pattern):
                p.click('[data-ortho="1924"]')
            p.wait_for_selector('#aerial-status[data-state="loading"]')
            pending = shot('bk-pending-1924')
            assert len(held) == 1 and pending['selected'] == 1924 and pending['image'] == 0
            assert pending['disabled'] and not pending['visible'] and not pending['models'] and 'Aerial left' not in pending['label']
            p.click('[data-ortho="2024"]')
            ready(2024)
            active(shot('bk-superseded-2024'), 2024)
            report['delayed'] = held[0].request.url
            # The color channel is requested after the held BW channel has decoded.
            with p.expect_response('**/eastern_pkwy/ortho_1924_color.ktx2') as color:
                held[0].continue_()
            assert color.value.ok
            report['releasedColor'] = digest(color.value.body())
            assert report['releasedColor'] == digest((root / 'maps/eastern_pkwy/ortho_1924_color.ktx2').read_bytes())
            p.evaluate('async()=>{for(let i=0;i<12;i++)await new Promise(requestAnimationFrame)}')
            released = shot('bk-released-2024')
            active(released, 2024)
            assert released['percent'] == 85 and not released['models']
            if models:
                assert overlay.is_visible() and not p.is_disabled('#ortho-opacity')
            delta = np.abs(source() - baseline).max(axis=2)
            report['sourceWithin8'] = float(np.mean(delta <= 8))
            assert report['sourceWithin8'] >= .98, 'Aerial pixels changed after obsolete request'

            if models:
                overlay.check()
            with p.expect_response('**/charlotte_st_buildings.geojson'):
                p.click('[data-pilot="charlotte_st"]')
            ready(1951)
            closed = shot('bx-closed')
            assert closed['pilot'] == 'charlotte_st' and not closed['visible'] and not closed['checked'] and not closed['models']
            toggle.check()
            active(shot('bx-compare-1951'), 1951)
            assert not errors, errors
            report['passed'] = True
        except Exception as exc:
            errors.append(repr(exc))
            try:
                p.screenshot(path=out / 'failure.jpg', quality=93, timeout=TIMEOUT)
            except Exception as capture_error:
                errors.append(repr(capture_error))
            raise
        finally:
            save()
            browser.close()


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]), '--models' in sys.argv[3:])
