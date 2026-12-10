from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
SOURCE=Path(__file__).resolve().parents[1]
RELEASE=SOURCE.name=='brandbook-source' and (SOURCE.parent/'dist'/'brandbook').is_dir()
ROOT=SOURCE.parent/'dist'/'brandbook' if RELEASE else SOURCE
qa=ROOT/'_qa';qa.mkdir(exist_ok=True)
items=json.loads((ROOT/'contents.json').read_text('utf-8')); problems=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':840,'height':934},device_scale_factor=1)
    for i,(name,_) in enumerate(items,1):
        page.goto((ROOT/'pages'/name).as_uri());page.wait_for_load_state('load');page.screenshot(path=str(qa/f'{i:02}.png'))
        overflow=page.evaluate("""[...document.querySelectorAll('svg > text, svg > g > text')].filter(n=>n.ownerSVGElement===document.documentElement).map(t=>[t.textContent,t.getBBox()]).filter(([s,r])=>r.x<0||r.x+r.width>840||r.y+r.height>934).map(([s,r])=>s)""")
        if overflow:problems.append((name,overflow))
    page.goto((ROOT/'index.html').as_uri());page.locator('#next').click();assert page.locator('#page').get_attribute('alt')==items[1][1]
    page.locator('#jump').select_option(str(len(items)-1));assert page.locator('#next').is_disabled()
    browser.close()
sheet=Image.new('RGB',(960,((len(items)+3)//4)*279),'#c9b9a5');draw=ImageDraw.Draw(sheet)
for i,(_name,title) in enumerate(items):
    im=Image.open(qa/f'{i+1:02}.png');im.thumbnail((232,254));x=i%4*240+4;y=i//4*279+4;sheet.paste(im,(x,y));draw.text((x+3,y+256),str(i+1),fill='#39291f')
sheet.save(qa/'contact-sheet.jpg',quality=90)
print('SVG page checks:',len(items),'overflow:',problems)
if problems:raise SystemExit(1)
