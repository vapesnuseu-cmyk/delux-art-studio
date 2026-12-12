"""Crawl the built studio website, including bilingual pages, gallery order and video captions."""
from argparse import ArgumentParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit, urljoin, unquote
from xml.etree import ElementTree as ET
import re
import json
from bs4 import BeautifulSoup

ORIGIN='https://delux-art-studio.vercel.app'
NS={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','x':'http://www.w3.org/1999/xhtml',
    'v':'http://www.google.com/schemas/sitemap-video/1.1'}
def verify(root):
    sm=ET.parse(root/'sitemap.xml')
    defs={u.findtext('s:loc',namespaces=NS).removeprefix(ORIGIN):u for u in sm.findall('s:url',NS)}
    real={'/'+p.relative_to(root).as_posix().removesuffix('index.html') for p in root.rglob('index.html')
          if p.relative_to(root).parts[0]!='brandbook'}
    assert set(defs)==real and len(real)%2==0
    assert ORIGIN+'/sitemap.xml' in (root/'robots.txt').read_text('utf8')
    docs={url:BeautifulSoup((root/url.strip('/')/'index.html').read_text('utf8'),'html.parser') for url in real}
    titles=set();descs=set();seen_films=set();offers=0
    for url,doc in docs.items():
        lang='en' if url.startswith('/en/') else 'ru'
        ru=url[3:] if lang=='en' else url
        alternates={'ru':ORIGIN+ru,'en':ORIGIN+'/en'+ru,'x-default':ORIGIN+ru}
        assert doc.html['lang']==lang and len(doc.select('main h1'))==1,url
        assert 'noindex' not in doc.select_one('meta[name=robots]')['content'],url
        assert doc.select_one('link[rel=canonical]')['href']==ORIGIN+url,url
        assert {a['hreflang']:a['href'] for a in doc.select('link[hreflang]')}==alternates,url
        assert {a.get('hreflang'):a.get('href') for a in defs[url].findall('x:link',NS)}==alternates,url
        counterpart=alternates['ru' if lang=='en' else 'en'].removeprefix(ORIGIN)
        assert doc.select_one('a[data-language-switch]')['href']==counterpart,url
        title=doc.title.get_text(strip=True);desc=doc.select_one('meta[name=description]')['content']
        assert title and desc and title not in titles and desc not in descs,url
        titles.add(title);descs.add(desc)
        assert doc.select_one('meta[property="og:url"]')['content']==ORIGIN+url,url
        image=doc.select_one('meta[property="og:image"]')['content'].removeprefix(ORIGIN+'/')
        assert (root/image).is_file(),(url,image)
        graph=json.loads(doc.select_one('script[type="application/ld+json"]').string)['@graph']
        booking = doc.select_one('#booking')
        target = urlsplit(urljoin(ORIGIN+url,doc.select_one('header a.book')['href']))
        contact_path = '/en/contacts/' if lang=='en' else '/contacts/'
        assert target.fragment=='booking' and target.path==(url if booking else contact_path),url
        if booking:
            assert booking.select_one('a[href="tel:+79994779993"]') and booking.select_one('a.telegram-book'),url
        for link in doc.select('a[data-booking-workshop]'):
            name=link['data-booking-workshop']
            dest=urlsplit(link['href'])
            assert dest.netloc=='t.me' and dest.path.rstrip('/')=='/delux_art_studio',url
            if name:
                assert name in parse_qs(dest.query)['text'][0],url
        assert any(n['@type']=='WebPage' and n['url']==ORIGIN+url and n['inLanguage']==lang for n in graph),url
        for n in graph:
            if n['@type']=='Offer':
                assert n['priceCurrency']=='RUB' and int(n['price'])>0 and '₽' in doc.main.get_text(),url
                price=doc.select_one('.product-meta strong').get_text()
                assert int(''.join(re.findall(r'\d',price)))==int(n['price']),url
                assert booking and booking.select_one('a.telegram-book')['data-booking-workshop'],url
                assert ru!='/catalog/interior/l/',url
                offers+=1
        for node in doc.select('body [href], [src], [poster], [srcset], link[rel=stylesheet],link[rel=icon]'):
            links=[node.get(k,'') for k in ('href','src','poster')]
            links += [c.strip().split()[0] for c in node.get('srcset','').split(',') if c.strip()]
            for href in filter(None,links):
                u=urlsplit(urljoin(ORIGIN+url,href))
                if u.scheme not in ('http','https') or u.netloc!=urlsplit(ORIGIN).netloc:continue
                p=unquote(u.path);resource=root/p.strip('/')
                if p.endswith('/'):resource=resource/'index.html'
                assert resource.is_file(),(url,href)
                if p in docs and u.fragment:assert docs[p].find(id=unquote(u.fragment)),(url,href)
                if p in docs and not node.has_attr('data-language-switch'):
                    assert lang==docs[p].html['lang'],(url,href)
        if doc.select_one('video'):
            v=doc.video
            assert {t['srclang'] for t in v.select('track')}=={'ru','en'} and len(v.select('track[default]'))==1
            assert v.select_one('track[default]')['srclang']==lang and doc.audio and doc.select('[data-seek]'),url
            assert (root/v.select_one('track[default]')['src'].strip('/')).read_text('utf8').startswith('WEBVTT'),url
            film=defs[url].find('v:video',NS)
            assert film is not None and film.findtext('v:content_loc',namespaces=NS)==ORIGIN+v.source['src'],url
            assert film.findtext('v:thumbnail_loc',namespaces=NS)==ORIGIN+v['poster'],url
            seen_films.add(v.source['src'])
        if ru=='/':
            assert len(doc.select('#album [data-album-list] a'))==6,url
            assert doc.select_one('#faq > details:not([open])'),url
            assert not doc.select('.studio-channels'),url
            assert len(doc.select('.workshop-benefits li svg[aria-hidden=true]'))==5,url
            prices=doc.select('#workshop-prices li a')
            assert len(prices)==20 and len({a['href'] for a in prices})==20,url
            for entry in prices:
                loc=urlsplit(entry['href'])
                dest=docs[loc.path]
                rate=dest.find(id=loc.fragment).strong if loc.fragment else dest.select_one('.product-meta strong')
                assert rate.get_text()==entry.strong.get_text(),(url,entry['href'])
        if ru in ('/','/catalog/'):
            assert len(doc.select('.seasonal-note a[href="https://ig.me/m/delux_art_studio"]'))==1,url
        if ru=='/links/':
            profile=doc.select_one('article.profile-links')
            prefix='/en/' if lang=='en' else '/'
            assert profile.select_one('.profile-links-site')['href']==prefix,url
            assert profile.select_one(f'a[href="{prefix}kamila/"]'),url
            assert [a['href'] for a in profile.select('.profile-links-phones a')]==['tel:+79804673380','tel:+79994779993'],url
            assert {a['data-platform'] for a in profile.select('a[data-platform]')}=={'Instagram','Telegram','VK','MAX'},url
        if ru=='/gallery/':
            album=[img['src'] for img in doc.select('#album .room-archive img')]
            assert album==[f'/media/{n:02}.webp' for n in (5,7,9,10,11,14)],(url,album)
        if ru=='/gallery/':
            assert len(doc.select('#works .archive-grid figure'))==10,url
            assert not doc.select('#works [href*="/frames/"], #works [href$="/04.webp"], #works [href$="/23.webp"], #works [href$="/25.webp"], #works [download]'),url
        if ru=='/catalog/':
            assert len(doc.select('a.offer-choice'))==11,url
            assert len(doc.select('.technique-prices [data-booking-workshop]'))==9,url
            assert len(doc.select('#fluid-figurines [data-lightbox]'))==6,url
            for listing in doc.select('.collection-piece'):
                detail=docs[listing.select_one('.offer-choice')['href']]
                book=listing.select_one('a.choice-book')
                assert book['href']==detail.select_one('#booking .telegram-book')['href'],url
                assert listing.select_one('.pick-meta strong').get_text()==detail.select_one('.product-meta strong').get_text(),url
            filters={el['data-filter'] for el in doc.select('[data-offer-filter] [data-filter]')}
            assert {'oil','acrylic','texture','pearl','resin','fluid','intuitive','candles','events','seasonal'}<=filters,url
        if ru in ('/catalog/art-events/party/','/catalog/art-events/bachelorette/','/catalog/art-events/kids/'):
            limit=r'up to (?:8|eight)\b' if lang=='en' else r'до 8\b'
            assert re.search(limit,doc.main.get_text(' ',strip=True),re.I),url
            assert not doc.select_one('a[href$="/22.webp"]'),url
        if ru in ('/', '/catalog/', '/catalog/candles/', '/catalog/candles/m/', '/catalog/candles/dessert-m/'):
            candle = '/media/workshops/orange-cinnamon-candles'
            shot = doc.select_one(f'img[src="{candle}.webp"]')
            assert shot and shot['alt'] and (shot['width'], shot['height']) == ('1280', '1169'),url
            assert not doc.select('[src*="/scented-candle."], [href*="/scented-candle."]') and '@li.candle' not in doc.main.get_text(),url
            if ru in ('/catalog/candles/', '/catalog/candles/m/'):
                assert shot.parent.has_attr('data-lightbox') and shot.parent['href'] == candle+'.png',url
                assert image == 'media/share/workshops/orange-cinnamon-candles.jpg',url
        if ru in ('/','/contacts/'):
            section=doc.select_one('#contacts' if ru=='/' else '#map')
            frames=section.select('iframe[data-yandex-map][title]')
            assert len(frames)==1 and frames[0]['loading']=='lazy',url
            src=urlsplit(frames[0]['src'])
            assert src.hostname=='yandex.ru' and src.path=='/map-widget/v1/',url
            params=parse_qs(src.query)
            assert params['lang']==[lang+'_RU'] and params['whatshere[point]']==params['ll'],url
            assert section.select_one('a[href^="https://yandex.ru/maps/213/moscow/house/"]'),url
        assert ru!='/catalog/candles/dessert-s/' and not doc.select('a[href*="/dessert-s/"]'),url
        if ru in ('/catalog/acrylic/','/catalog/acrylic/m/','/catalog/acrylic/l/'):
            assert doc.select_one('img[src="/media/workshops/acrylic-rabbit.png"]'),url
    if '/en/' in docs:
        for code in ('','en/'):
            front=docs['/'+code];blog=docs['/'+code+'blog/']
            for page in [url for url,doc in docs.items() if doc.video and doc.html['lang']==front.html['lang']]:
                assert blog.select_one('a[href="'+page+'"]'),page
    assert offers==22,offers
    cfg=json.loads((root.parent/'vercel.json').read_text('utf8'))
    assert all(h['key'].lower()!='x-robots-tag' for rule in cfg['headers'] if rule['source']=='/(.*)' for h in rule['headers'])
    assert not (root/'brandbook').exists()
    assert not any('/catalog/interior/' in url for url in real)
    assert not any(doc.select('a[href*="/brandbook"]') for doc in docs.values())
    return {'pages':len(real),'offers_per_language':offers//2,'unique_films':len(seen_films),'album_photos':6}

if __name__=='__main__':
    parser=ArgumentParser();parser.add_argument('dist',nargs='?',type=Path,default=Path(__file__).with_name('dist'))
    print(json.dumps(verify(parser.parse_args().dist)))
