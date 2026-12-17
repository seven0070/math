"""Optional integration check using playwright and Chromium."""
from playwright.sync_api import sync_playwright
import os,dashboard,tempfile,threading,shutil
from pathlib import Path
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw,dashboard.ThreadingHTTPServer(('127.0.0.1',0),dashboard.UI) as server:
    dashboard.HOME=Path(d)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'),args=['--no-sandbox'])
    p=b.new_page()
    p.set_default_timeout(4000)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.goto(Path('Studio28/ProofStudio.html').resolve().as_uri())
    p.wait_for_selector('#steps p')
    for j in range(10):
        p.locator('#roster button').nth(j).click()
        p.wait_for_function("j=>document.querySelectorAll('#roster button')[j].className==='on'",arg=j)
        p.click('#alt')
        p.wait_for_selector('tr.bad')
        assert 'Counterexample' in p.text_content('#steps')
    p.click('#restart');p.click('#next')
    assert p.locator('#steps p').count()==2
    p.fill('#notes','check at zero');p.reload();assert p.input_value('#notes')=='check at zero'
    p.locator('#shelf summary').click();p.fill('#search','Gauss');assert p.locator('#refs a').count()==1
    p.set_viewport_size(dict(width=375,height=830))
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.goto('http://127.0.0.1:'+str(server.server_port)+'/proof28#6-0')
    p.locator('#custom summary').click()
    p.click('#calc button')
    p.wait_for_selector('tr.bad')
    assert 'unchecked' in p.text_content('#formal')
    p.fill('#lhs','x/2');p.click('#calc button');p.locator('#error').filter(has_text='powers').wait_for()
    p.fill('#lhs','(x+1)^2');p.fill('#rhs','x^2+2*x+1');p.click('#calc button')
    p.locator('#steps').filter(has_text='confirmed').wait_for()
    p.click('#chalk')
    p.wait_for_selector('#writing')
    assert 'Einstein' in p.text_content('#name')
    assert 'Identity confirmed' in p.text_content('#log')
    assert not errors,errors
    b.close();server.shutdown();print('Proof Studio browser checks passed.')
