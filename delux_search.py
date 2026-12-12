"""Compile canonical, crawlable Russian and English static pages from the studio templates."""
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from copy import deepcopy
from xml.etree import ElementTree as ET
import json
import posixpath
import re
from bs4 import BeautifulSoup, Comment
from PIL import Image
from delux_search_copy import metadata
from delux_channels import telegram_booking_url
from delux_search_media import optimize
from delux_search_schema import schema

ROOT=Path(__file__).parent
ORIGIN='https://delux-art-studio.vercel.app'
CYR=re.compile(r'[А-Яа-яЁё]')
LOCALES=('ru','en')
PUBLIC_ROBOTS='index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'

# Former public pages are removed from static output and retain a permanent redirect.
RETIRED_ROUTES = {
    'catalog/interior/': 'catalog/',
    'catalog/interior/m/': 'catalog/',
    'catalog/interior/l/': 'catalog/',
    'catalog/interior/pro/': 'catalog/',
    'catalog/candles/dessert-s/': 'catalog/candles/',
}

def remove_retired_pages(out):
    for locale in ('', 'en'):
        for route in RETIRED_ROUTES:
            (out / locale / route / 'index.html').unlink(missing_ok=True)

def urlpath(route,lang):
    return ('/en/' if lang=='en' else '/')+route.removesuffix('index.html')

def read_dictionary():
    pairs={}
    for path in sorted((ROOT/'i18n').glob('en-*.json')):
        pairs.update(json.loads(path.read_text('utf-8-sig')))
    from delux_diaries import translation_pairs
    pairs.update(translation_pairs())
    return pairs

def translated(s,d):
    if not CYR.search(s):return s
    key=s.strip()
    if key not in d:raise ValueError('Missing English translation for '+repr(key))
    start=len(s)-len(s.lstrip())
    return s[:start]+d[key]+s[start+len(key):]

def target(raw,route,lang,routes):
    u=urlsplit(raw)
    if not u.path or u.scheme or u.netloc:return raw
    dest=posixpath.normpath(posixpath.join(posixpath.dirname(route),u.path)).lstrip('/')
    normalized=dest if dest.endswith('index.html') else dest.rstrip('/')+'/index.html'
    if normalized in routes:path=urlpath(normalized,lang)
    else:path='/'+dest
    return urlunsplit(('', '',path,u.query,u.fragment))

def english_js(out,d):
    extra={
      'Делюкс Арт':'Delux Art', 'Рассмотреть фото «':'View photo “','»':'”',
      'Закрыть меню':'Close menu','Открыть меню':'Open menu','Закрыть окно':'Close dialog',
      'Количество показанных форматов — ':'Workshops shown: ', 'Пример формы записи':'Booking form preview',
      'Форма работает в режиме просмотра. Записаться можно через Telegram или по телефону.':'This is a preview. To book, message the studio on Telegram or call.',
      'позвоните в студию':'call the studio','Как к вам обращаться?':'Your name','Имя':'Name','Телефон':'Phone',
      'Мастер-класс':'Workshop','Выберите мастер-класс':'Choose a workshop','Желаемая дата':'Preferred date',
      'необязательно':'optional','Отправить заявку':'Send enquiry',
      'формат не выбран':'format not selected','Работа студии':'Studio artwork',
      'Галерея студии':'Studio gallery','Предыдущее фото':'Previous photo','Следующее фото':'Next photo'}
    sheet={**d,**extra}
    js=(ROOT/'delux_ui.js').read_text('utf-8')
    # Translate single-quoted JS strings and visible template fragments without replacing JS identifiers.
    for ru in sorted((s for s in sheet if CYR.search(s) or s=='»'),key=len,reverse=True):
        if ru in js:js=js.replace(ru,sheet[ru].replace("'",'’'))
    if CYR.search(js):raise ValueError('Untranslated script text: '+next(s for s in js.splitlines() if CYR.search(s)))
    (out/'ui-en.js').write_text(js,'utf8')

def share_image(out,meta):
    src=out/meta['image']
    relative=Path('media/share')/src.relative_to(out/'media').with_suffix('.jpg')
    dest=out/relative
    if not dest.is_file() or dest.stat().st_mtime_ns<src.stat().st_mtime_ns:
        dest.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(src) as orig:
            im=orig.convert('RGB');im.thumbnail((1200,1200),Image.Resampling.LANCZOS)
            im.save(dest,'JPEG',quality=86,optimize=True,progressive=True)
    with Image.open(dest) as im:return ORIGIN+'/'+relative.as_posix(),im.width,im.height

def add_tag(doc,tag_name,**attrs):
    tag=doc.new_tag(tag_name)
    for key,value in attrs.items():tag[key]=value
    doc.head.append(tag)
    return tag

def graph_for(route,lang,base_meta,d,diary):
    canonical=ORIGIN+urlpath(route,lang)
    graph=schema(route,canonical,base_meta,ORIGIN)
    if diary:
        art_id=canonical+'#article'; page_id=canonical+'#webpage'
        for node in graph['@graph']:
            if node['@type']=='WebPage':node['mainEntity']={'@id':art_id}
            if node['@type']=='BreadcrumbList':node['itemListElement'][-1]['name']=diary['title_ru']
        graph['@graph'].append({'@type':'BlogPosting','@id':art_id,'url':canonical,'headline':diary['title_ru'],
            'description':diary['summary_ru'],'image':ORIGIN+'/'+base_meta['image'],'inLanguage':'ru','mainEntityOfPage':{'@id':page_id},
            'publisher':{'@id':ORIGIN+'/#business'}})
    def local(value,key=''):
        if isinstance(value,dict):return {k:local(v,k) for k,v in value.items()}
        if isinstance(value,list):return [local(v,key) for v in value]
        if isinstance(value,str):
            if key=='inLanguage':return lang
            if lang=='en' and key=='item' and value.startswith(ORIGIN+'/') and not value.startswith(ORIGIN+'/en/'):
                return ORIGIN+'/en'+value[len(ORIGIN):]
            if lang=='en' and CYR.search(value):
                if key=='alternateName' and value=='Делюкс Арт':return value
                return translated(value,d)
        return value
    graph=local(graph)
    for node in graph['@graph']:
        if node['@type']=='WebSite':node['inLanguage']=['ru','en']
    return graph

def compile_page(route,lang,out,src,routes,d,diary):
    doc=BeautifulSoup(src,'html.parser');doc.html['lang']=lang
    if lang=='en':
        for node in list(doc.body.find_all(string=True)):
            if isinstance(node,Comment) or node.parent.name in ('script','style'):continue
            if CYR.search(str(node)):node.replace_with(translated(str(node),d))
        for el in doc.body.find_all(True):
            for key in ('alt','aria-label','title','placeholder','data-description','data-inquiry','label'):
                if el.has_attr(key):el[key]=translated(str(el[key]),d)
        if route=='blog/index.html':
            h=doc.body.find('h1');h.clear();h.append('Studio ');i=doc.new_tag('i');i.string='journal';h.append(i)
        book=doc.select_one('.mast-inner .book')
        book.string='Book';book['aria-label']='Contact the studio to book'
        for iframe in doc.select('iframe[data-yandex-map]'):
            iframe['src'] = iframe['src'].replace('lang=ru_RU', 'lang=en_RU')
    for action in doc.select('a[data-booking-workshop]'):
        workshop = action['data-booking-workshop']
        if lang == 'en':
            workshop = translated(workshop,d)
        action['href'] = telegram_booking_url(workshop,lang)
        action['data-booking-workshop'] = workshop
    for el in doc.find_all(True):
        for key in ('href','src','poster'):
            if not el.has_attr(key):continue
            v=target(el[key],route,lang,routes)
            if lang=='en' and v=='/ui.js':v='/ui-en.js'
            if lang=='en' and v.endswith('/transcript.txt') and v.startswith('/media/'):v=v.replace('/transcript.txt','/transcript-en.txt')
            el[key]=v
        if el.has_attr('srcset'):
            candidates=[]
            for item in el['srcset'].split(','):
                path,size=item.strip().split();candidates.append(target(path,route,lang,routes)+' '+size)
            el['srcset']=', '.join(candidates)
    for track in list(doc.select('video track[srclang="ru"]')):
        if not track.parent.select_one('track[srclang="en"]'):
            english=deepcopy(track);english['srclang']='en';english['label']='English'
            english['src']=track['src'].replace('captions.vtt','captions-en.vtt')
            track.insert_after(english)
        track['label']='Русский'
    for track in doc.select('video track'):
        track.attrs.pop('default',None)
        if track.get('srclang')==lang:track['default']=''
    if diary:
        ru={'title':diary['title_ru']+' | Delux Art Studio','description':diary['summary_ru'],'image':'media/diaries/'+diary['id']+'/poster.webp','image_alt':diary['title_ru']}
        en={'title':diary['title_en']+' | Delux Art Studio','description':diary['summary_en'],'image':ru['image'],'image_alt':diary['title_en']}
    else:
        ru=metadata(route)
        en={k:translated(v,d) if k!='image' else v for k,v in ru.items()}
    if lang=='en' and diary:d[ru['title']]=en['title']
    m=en if lang=='en' else ru
    doc.title.string=m['title']
    for n in doc.head.select('meta[name=robots],meta[name=description],link[rel=canonical]'):n.decompose()
    canonical=ORIGIN+urlpath(route,lang)
    add_tag(doc,'meta',**{'name':'description','content':m['description']})
    add_tag(doc,'meta',**{'name':'robots','content':PUBLIC_ROBOTS})
    add_tag(doc,'link',rel='canonical',href=canonical)
    for code in ('ru','en','x-default'):add_tag(doc,'link',rel='alternate',hreflang=code,href=ORIGIN+urlpath(route,'en' if code=='en' else 'ru'))
    img,w,h=share_image(out,m)
    art=route.startswith('blog/') and route not in ('blog/index.html','blog/istochniki/index.html')
    for prop,value in {'og:type':'article' if art else 'website','og:site_name':'Delux Art Studio','og:title':m['title'],
          'og:description':m['description'],'og:url':canonical,'og:locale':'ru_RU' if lang=='ru' else 'en_GB',
          'og:locale:alternate':'en_GB' if lang=='ru' else 'ru_RU','og:image':img,'og:image:alt':m['image_alt'],
          'og:image:type':'image/jpeg','og:image:width':str(w),'og:image:height':str(h)}.items():add_tag(doc,'meta',property=prop,content=value)
    for key,value in {'card':'summary_large_image','title':m['title'],'description':m['description'],'image':img,'image:alt':m['image_alt']}.items():
        add_tag(doc,'meta',**{'name':'twitter:'+key,'content':value})
    record=add_tag(doc,'script',type='application/ld+json')
    record.string=json.dumps(graph_for(route,lang,ru,d,diary),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    other='en' if lang=='ru' else 'ru'
    switch=doc.new_tag('a',href=urlpath(route,other),hreflang=other,lang=other)
    switch['class']='language-switch';switch['aria-label']='Switch this page to English' if other=='en' else 'Переключить эту страницу на русский'
    switch['title']='English' if other=='en' else 'Русский';switch['data-language-switch']='';switch.string=other.upper()
    doc.select_one('header .book').insert_after(switch)
    outpage=out/(('en/' if lang=='en' else '')+route);outpage.parent.mkdir(parents=True,exist_ok=True)
    outpage.write_text(str(doc),'utf8')
    pics=list(dict.fromkeys(el.get('src') for el in doc.select('main img[src]') if el.get('src','').startswith('/media/')))
    v=doc.select_one('main video')
    film=None if v is None else {'title':doc.body.h1.get_text(' ',strip=True),'description':m['description'],
        'thumbnail_loc':ORIGIN+v['poster'],'content_loc':ORIGIN+v.source['src'],
        'duration':str(int(round(diary['duration'] if diary else 112.1)))}
    return pics,film

def compile_site(out):
    from delux_diaries import entries
    out=Path(out);d=read_dictionary()
    remove_retired_pages(out)
    diaries={'blog/'+r['slug']+'/index.html':r for r in entries()}
    routes={p.relative_to(out).as_posix() for p in out.rglob('index.html') if p.relative_to(out).parts[0] not in ('en','brandbook')}
    original={}
    for route in sorted(routes):
        original[route]=optimize((out/route).read_text('utf8'),route,out)
    from delux_locale_media import original_diary_captions
    original_diary_captions(out,d)
    english_js(out,d)
    for lang in LOCALES:
        for route,src in original.items():
            images,film=compile_page(route,lang,out,src,routes,d,diaries.get(route))
            yield route,lang,images,film

def write_search_files(out):
    out=Path(out)
    sm='http://www.sitemaps.org/schemas/sitemap/0.9';xh='http://www.w3.org/1999/xhtml';image='http://www.google.com/schemas/sitemap-image/1.1'
    ET.register_namespace('',sm);ET.register_namespace('xhtml',xh);ET.register_namespace('image',image)
    video='http://www.google.com/schemas/sitemap-video/1.1';ET.register_namespace('video',video)
    smap=ET.Element('{'+sm+'}urlset')
    for route,lang,pics,film in compile_site(out):
        u=ET.SubElement(smap,'{'+sm+'}url');ET.SubElement(u,'{'+sm+'}loc').text=ORIGIN+urlpath(route,lang)
        for x in ('ru','en','x-default'):
            ET.SubElement(u,'{'+xh+'}link',rel='alternate',hreflang=x,href=ORIGIN+urlpath(route,'en' if x=='en' else 'ru'))
        for pic in pics:
            e=ET.SubElement(u,'{'+image+'}image');ET.SubElement(e,'{'+image+'}loc').text=ORIGIN+pic
        if film:
            e=ET.SubElement(u,'{'+video+'}video')
            for tag in ('thumbnail_loc','title','description','content_loc','duration'):
                ET.SubElement(e,'{'+video+'}'+tag).text=film[tag]
    ET.indent(smap);ET.ElementTree(smap).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (out/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+ORIGIN+'/sitemap.xml\n','utf-8')
    config={'$schema':'https://openapi.vercel.sh/vercel.json','framework':None,'outputDirectory':'dist',
        'buildCommand':None,'installCommand':None,'cleanUrls':False,'trailingSlash':True,'git':{'deploymentEnabled':False},
        'redirects':[], 'headers':[{'source':'/(.*)','headers':[
        {'key':'X-Content-Type-Options','value':'nosniff'},{'key':'Referrer-Policy','value':'strict-origin-when-cross-origin'}]}]}
    for path in sorted(out.rglob('index.html')):
        request='/'+path.relative_to(out).as_posix()
        config['redirects'].append({'source':request,'destination':request.removesuffix('index.html'),'permanent':True})
    for locale in ('/', '/en/'):
        for old_route, destination in RETIRED_ROUTES.items():
            for suffix in ('', 'index.html'):
                config['redirects'].append({'source':locale + old_route + suffix,
                                            'destination':locale + destination,'permanent':True})
    for pattern in ('/blog/istochniki/facts.json','/media/works/Delux-Art-Transparent-Works.zip'):
        config['headers'].append({'source':pattern,'headers':[{'key':'X-Robots-Tag','value':'noindex, follow'}]})
    (out.parent/'vercel.json').write_text(json.dumps(config,indent=2)+'\n','utf-8')
