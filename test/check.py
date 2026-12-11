import pathlib, json, sys
from playwright.sync_api import sync_playwright

URL = pathlib.Path('work/beauty-atelier/index.html').resolve().as_uri()
SHOTS = pathlib.Path('browser'); SHOTS.mkdir(exist_ok=True)
errs, logs = [], []

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: (errs.append('console.'+m.type+': '+m.text) if m.type in ('error',) else None))
    pg.goto(URL)
    pg.wait_for_timeout(400)

    print('title:', pg.title())
    print('tabs:', pg.locator('.tab').count())
    print('html theme:', pg.evaluate("document.documentElement.getAttribute('data-theme')"))
    print('wide attr on mobile:', pg.evaluate("document.documentElement.hasAttribute('data-wide')"))

    # 1) five tabs
    for name in ['routine','dict','makeup','vanity','tips']:
        pg.click(f'.tab[data-tab="{name}"]')
        pg.wait_for_timeout(180)
        vis = pg.locator(f'#panel-{name}').is_visible()
        cards = pg.locator(f'#panel-{name} [data-s], #panel-{name} .card').count()
        print(f'tab {name}: visible={vis} blocks={cards} hash={pg.evaluate("location.hash")}')
        pg.screenshot(path=str(SHOTS / f'ba-m-{name}.png'), full_page=False)

    # 2) routine check persistence
    pg.click('.tab[data-tab="routine"]'); pg.wait_for_timeout(150)
    pg.locator('.step[data-step="am-am1"] .chk').click()
    print('checkbox input state:', pg.locator('input[data-chk="am:am1"]').is_checked())
    pg.wait_for_timeout(150)
    print('checked persisted key:', pg.evaluate("localStorage.getItem('ba.chk.'+ (new Date()).toISOString().slice(0,10) +'.am.am1')"))
    print('pct text:', pg.locator('#pct-am').inner_text())
    pg.reload(); pg.wait_for_timeout(350)
    print('after reload am:am1 checked =', pg.locator('input[data-chk="am:am1"]').is_checked())
    print('steps count am:', pg.locator('#panel-routine .step').count())

    # 3) vanity add / edit / delete
    pg.click('.tab[data-tab="vanity"]'); pg.wait_for_timeout(200)
    pg.fill('#vName','테스트 로션'); pg.fill('#vBrand','테스트'); 
    pg.fill('#vOpened','2026-01-05'); pg.select_option('#vPao','12')
    pg.click('#vSubmit'); pg.wait_for_timeout(250)
    print('vanity items after add:', pg.evaluate("JSON.parse(localStorage.getItem('ba.vanity.v1')||'[]').length"))
    print('list text:', pg.locator('#vList .vitem .nm').first.inner_text())
    print('dday badge:', pg.locator('#vList .dday').first.inner_text())
    pg.click('#vList [data-edit]'); pg.wait_for_timeout(200)
    pg.fill('#vNote','수정됨'); pg.click('#vSubmit'); pg.wait_for_timeout(250)
    print('memo after edit:', pg.evaluate("JSON.parse(localStorage.getItem('ba.vanity.v1'))[0].note"))
    pg.on('dialog', lambda d: d.accept())
    pg.click('#vList [data-del]'); pg.wait_for_timeout(250)
    print('vanity items after delete:', pg.evaluate("JSON.parse(localStorage.getItem('ba.vanity.v1')||'[]').length"))

    # 4) search
    pg.click('#searchBtn'); pg.wait_for_timeout(250)
    pg.fill('#sInput','나이아신아마이드'); pg.wait_for_timeout(300)
    print('search results:', pg.locator('#sRes .r').count())
    print('first result:', pg.locator('#sRes .r b').first.inner_text())
    pg.fill('#sInput','쿠션'); pg.wait_for_timeout(300)
    print('query 쿠션 results:', pg.locator('#sRes .r').count())
    pg.click('#sRes .r'); pg.wait_for_timeout(500)
    print('after result click: sheet open =', pg.locator('#sheet').evaluate("el=>el.classList.contains('on')"), 'hash=', pg.evaluate('location.hash'))
    pg.screenshot(path=str(SHOTS/'ba-m-searchresult.png'))

    # 5) dark mode
    pg.click('#themeBtn'); pg.wait_for_timeout(250)
    print('theme after toggle:', pg.evaluate("document.documentElement.getAttribute('data-theme')"),
          'stored:', pg.evaluate("localStorage.getItem('ba.theme')"))
    pg.click('.tab[data-tab="dict"]'); pg.wait_for_timeout(200)
    pg.screenshot(path=str(SHOTS/'ba-m-dark-dict.png'))
    pg.click('#themeBtn'); pg.wait_for_timeout(200)
    print('theme back:', pg.evaluate("document.documentElement.getAttribute('data-theme')"))

    # 6) broad layout + external resource check
    ext = pg.evaluate("""() => {
      const bad=[];
      document.querySelectorAll('[src],[href],[style]').forEach(el=>{
        const v=(el.getAttribute('src')||el.getAttribute('href')||'');
        if(/^https?:/.test(v) && !(el.tagName==='A')) bad.push(el.tagName+' '+v);
        if(el.getAttribute('style') && /url\\(/.test(el.getAttribute('style'))) bad.push('inline-url');
      });
      return bad;
    }""")
    print('external resource loads:', ext)

    # desktop wide
    ctx2 = b.new_context(viewport={'width':1280,'height':900})
    pg2 = ctx2.new_page()
    pg2.on('pageerror', lambda e: errs.append('desktop pageerror: '+str(e)))
    pg2.goto(URL); pg2.wait_for_timeout(400)
    print('desktop wide attr:', pg2.evaluate("document.documentElement.hasAttribute('data-wide')"))
    pg2.screenshot(path=str(SHOTS/'ba-d-routine.png'))
    pg2.click('.tab[data-tab="dict"]'); pg2.wait_for_timeout(200)
    pg2.screenshot(path=str(SHOTS/'ba-d-dict.png'))
    pg2.click('.tab[data-tab="makeup"]'); pg2.wait_for_timeout(200)
    pg2.screenshot(path=str(SHOTS/'ba-d-makeup.png'))

    print('ERRORS:', json.dumps(errs, ensure_ascii=False, indent=1) if errs else 'none')
    b.close()
