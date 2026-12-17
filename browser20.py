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
    p.goto(Path('Institute20.html').resolve().as_uri())
    assert p.locator('#history button').count()==60
    p.screenshot(path=d+'/room.png')
    for j in range(10):
        p.locator('#roster button').nth(j).click()
        p.wait_for_function("j=>document.querySelector('#roster button.on').innerText.includes(document.querySelector('#who').textContent) && document.querySelectorAll('#roster button')[j].className==='on'",arg=j)
    p.click('#play');p.click('#play');p.click('#step')
    p.select_option('#round','59')
    p.set_viewport_size(dict(width=375,height=820))
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.goto('http://127.0.0.1:'+str(server.server_port)+'/local20')
    p.get_by_text('Run local round').click()
    p.wait_for_selector('#history button')
    assert p.locator('#history button').count()==1
    p.locator('#roster button').nth(5).click()
    p.get_by_text('Continue in chalk room').click()
    p.wait_for_selector('#writing')
    assert 'Checked count' in p.text_content('#writing')
    assert 'Einstein' in p.text_content('#name')
    assert not errors,errors
    b.close()
    server.shutdown()
    print('Browser tests passed')
