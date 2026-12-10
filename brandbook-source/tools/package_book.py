import json,html,re,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
SOURCE=Path(__file__).resolve().parents[1]
RELEASE=SOURCE.name=='brandbook-source' and (SOURCE.parent/'dist'/'brandbook').is_dir()
ROOT=SOURCE.parent/'dist'/'brandbook' if RELEASE else SOURCE
pages=json.loads((ROOT/'contents.json').read_text('utf-8'))
options=''.join(f'<option value="{i}">{i+1:02} · {html.escape(title)}</option>' for i,(_,title) in enumerate(pages))
index=f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Delux Art Studio · Брендбук</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#e6dcce;color:#39291f;font:16px/1.5 system-ui,sans-serif}}header{{padding:14px clamp(14px,4vw,48px);background:#fffaF2;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;border-bottom:1px solid #d6c6b0}}h1{{font:normal clamp(22px,3vw,34px)/1.2 Georgia,serif;margin:0}}header small{{font-size:13px}}nav{{display:flex;gap:7px;align-items:center;flex-wrap:wrap}}select,button,a{{font:inherit;color:inherit}}button,select{{border:1px solid #cbb99f;background:#f8f2e8;border-radius:12px;padding:8px;cursor:pointer}}button:disabled{{opacity:.4}}main{{max-width:760px;margin:18px auto}}#page{{display:block;width:100%;border-radius:8px;box-shadow:0 12px 40px #4c352833}}footer{{text-align:center;padding:0 10px 24px}}a{{text-underline-offset:3px}}@media(max-width:600px){{header{{padding:12px}}nav{{width:100%;justify-content:space-between}}select{{max-width:70%}}main{{margin:10px auto}}}}</style>
<header><div><h1>Delux Art Studio</h1><small>Руководство по стилю · Издание 01</small></div><nav aria-label="Страницы"><button id="prev" aria-label="Предыдущая страница">‹</button><select id="jump" aria-label="Выбрать страницу">{options}</select><button id="next" aria-label="Следующая страница">›</button></nav></header>
<main><img id="page" src="pages/{pages[0][0]}" alt="Обложка"></main>
<footer><a id="open" href="pages/{pages[0][0]}">Открыть страницу SVG</a> · <a href="Delux-Art-Studio-Brandbook.svg">Вся книга в SVG</a><br><a href="assets/logos/delux-art-full.svg">Полный знак</a> · <a href="assets/logos/delux-art-transparent.svg">Векторный знак HD</a> · <a href="photographic-master/delux-art-transparent-master.png">Фотомастер PNG</a> · <a href="assets/logos/delux-art-text.svg">Текстовое имя</a></footer>
<script>const items={json.dumps(pages,ensure_ascii=False)}, el=id=>document.getElementById(id);let pos=0;function show(n){{pos=Math.max(0,Math.min(items.length-1,n));const [file,title]=items[pos];el('page').src='pages/'+file;el('page').alt=title;el('open').href='pages/'+file;el('jump').value=pos;el('prev').disabled=pos===0;el('next').disabled=pos===items.length-1;history.replaceState(null,'','#'+(pos+1))}}el('jump').onchange=e=>show(Number(e.target.value));el('prev').onclick=()=>show(pos-1);el('next').onclick=()=>show(pos+1);onkeydown=e=>{{if(e.target.matches('select'))return;if(e.key==='ArrowRight')show(pos+1);if(e.key==='ArrowLeft')show(pos-1)}};show((Number(location.hash.slice(1))||1)-1)</script></html>'''
(ROOT/'index.html').write_text(index,encoding='utf-8')
allpages=['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="14010" viewBox="0 0 840 14010"><title>Delux Art Studio · Руководство по стилю</title>']
for i,(file,_) in enumerate(pages):
    p=(ROOT/'pages'/file).read_text('utf-8');allpages.append(p.replace('<svg xmlns=','<svg y="'+str(934*i)+'" xmlns=',1))
allpages.append('</svg>');(ROOT/'Delux-Art-Studio-Brandbook.svg').write_text(''.join(allpages),encoding='utf-8')
for f in ROOT.rglob('*.svg'):
    doc=ET.parse(f)
    if any(n.tag.rsplit('}',1)[-1] in ('image','script','foreignObject') for n in doc.iter()): raise ValueError(f'Unexpected non-vector element in {f}')
with zipfile.ZipFile(ROOT.parent/'Delux-Art-Studio-SVG-Kit.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for f in sorted(ROOT.rglob('*')):
        if f.is_file() and f.suffix.lower() != '.zip' and not any(p in ('_qa','__pycache__') for p in f.relative_to(ROOT).parts): z.write(f,'Delux-Art-Studio/'+f.relative_to(ROOT).as_posix())
    if RELEASE:
        for folder in ('README.md','production-prompt.md','tools'):
            location=SOURCE/folder
            files=sorted(location.glob('*.py')) if location.is_dir() else [location]
            for f in files:
                z.write(f,'Delux-Art-Studio/'+f.relative_to(SOURCE).as_posix())
if RELEASE:
    import os
    os.replace(ROOT.parent/'Delux-Art-Studio-SVG-Kit.zip',ROOT/'Delux-Art-Studio-SVG-Kit.zip')
print(f'{len(pages)} pages, {len(list((ROOT/"assets").rglob("*.svg")))} vector assets, {len(list((ROOT/"templates").glob("*.svg")))} templates verified.')
