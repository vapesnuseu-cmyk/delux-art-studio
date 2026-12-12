"""Primary studio pages. The supplied photo library and studio biography are shared with the home page."""
from html import escape
from urllib.parse import urlencode

from delux_common import shell
from delux_channels import links as social_links, booking_actions
from delux_works import COLLECTIONS, SUPPLIED_PAINTINGS, frames, frame_for, photo_for, supplied_photo
from delux_profile import detail as founder_profile

INTRO = 'Привет, я Камила! Мне 18 лет, и я изучаю дизайн и архитектуру в университете. С детства люблю рисовать и делать что-то своими руками. Я открыла Delux Art Studio в Москве. Приходите ко мне в мастерскую — будем творить вместе!'
ADDRESS = 'Москва, улица Крупской, 5'
YANDEX_BUILDING_URL = 'https://yandex.ru/maps/213/moscow/house/Z04YcwVnQUIBQFtvfXp5cH5qYQ==/'
WORKS = ((25,'Зимние сюжеты в рамках'),(3,'Картина с жемчугом «Ночное небо»'),(23,'Рельефные картины'),
         (12,'Эпоксидная смола'),(16,'Флюид-арт'),(13,'Десертная свеча с ягодами'),
         (15,'Шоколадная свеча'),(6,'Две десертные свечи'),(4,'Праздничная открытка'))
ROOMS = ((5,'Стол для занятий'),(7,'Зал мастерской'),
         (9,'Столик в вечернем свете'),(10,'Уголок с диваном'),(11,'Свет на кирпичной стене'),
         (14,'Вход в мастерскую'))

def photo(media, i, caption, cls='', prefix='', eager=False, context='room'):
    if context == 'work' and isinstance(i, str):
        if i in SUPPLIED_PAINTINGS:
            view=supplied_photo(i,prefix)
            caption=caption or SUPPLIED_PAINTINGS[i][0]
        else:
            view=frame_for(i, prefix)
            caption=caption or frames()[i]['title']
    else:
        view=photo_for(media[i], context=context, prefix=prefix)
        if context == 'work' and not caption:
            caption=dict(WORKS)[i]
    action='Рассмотреть картину' if view.individual else ('Открыть оригинал фотографии' if view.cutout else 'Рассмотреть фото')
    link=view.link(f'{action} «{caption}»', eager=eager)
    return f'<figure class="{escape(cls,quote=True)}">{link}<figcaption>{escape(caption)}</figcaption></figure>'

def studio_album(media, prefix='', eager=False):
    """Render the room viewer with one image request and browsable album metadata."""
    photos = sorted(ROOMS, key=lambda room: room[0] != 7)
    first, caption = photos[0]
    m = media[first]
    src = escape(prefix + m['src'], quote=True)
    priority = 'fetchpriority="high"' if eager else 'loading="lazy"'
    entries = ''.join(
        f'<li><a href="{escape(prefix + media[i]["src"], quote=True)}" data-description="{escape(media[i]["alt"], quote=True)}">{escape(label)}</a></li>'
        for i, label in photos
    )
    return f'''<figure class="spread-photo studio-album-viewer" data-studio-album data-gallery aria-label="Фотоальбом мастерской">
        <a class="studio-album-image" href="{src}" data-lightbox aria-label="Рассмотреть фото «{escape(caption)}»">
        <img {priority} decoding="sync" width="{m['width']}" height="{m['height']}" src="{src}" alt="{escape(m['alt'],quote=True)}"></a>
        <figcaption class="studio-album-toolbar">
        <span class="studio-album-label" aria-live="polite" aria-atomic="true"><span data-album-caption>{escape(caption)}</span><small data-album-count>1 / {len(photos)}</small></span>
        <span class="studio-album-controls" hidden>
        <button type="button" data-album-prev aria-label="Предыдущее фото мастерской"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14 6-6 6 6 6"/></svg></button>
        <button type="button" data-album-next aria-label="Следующее фото мастерской"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m10 6 6 6-6 6"/></svg></button></span>
        <noscript><a href="{escape(prefix, quote=True)}gallery/index.html#album">Все фото</a></noscript></figcaption>
        <ul data-album-list hidden>{entries}</ul></figure>'''

def crumbs(title):
    return f'<nav class="section-crumbs" aria-label="Хлебные крошки"><a href="../index.html">Главная</a><span aria-hidden="true">/</span><span aria-current="page">{escape(title)}</span></nav>'

def studio(media):
    album=studio_album(media,prefix='../',eager=True)
    return f'''<div class="page-tint"><div class="container">{crumbs('О студии')}
    <section class="page-split studio-intro">{album}<div class="page-copy"><p class="eyebrow"><span class="dash"></span> О СТУДИИ</p><h1>За одним<br><i>столом</i></h1>
    <p class="page-lede">Delux Art Studio — творческая мастерская в Москве. Здесь пишут картины, создают ароматические свечи и проводят арт-вечеринки для компаний.</p>
    <div class="hero-actions"><a class="primary" href="../catalog/index.html">Выбрать мастер-класс</a><a class="textlink" href="../contacts/index.html">Как нас найти</a></div></div>
    </section></div></div>
    <section class="container sub-section"><p class="eyebrow"><span class="dash"></span> МАСТЕРСКАЯ</p><div class="section-intro"><h2>Пространство <i>студии</i></h2><p>За общим столом пишут картины и делают свечи. Для компании можно выбрать занятие в закрытой студии.</p></div>
    <div class="section-actions"><a class="textlink" href="../gallery/index.html#album">Все фотографии мастерской</a><a class="textlink" href="../kamila/index.html">Познакомиться с основательницей</a></div></section>'''

def kamila(media):
    return founder_profile(crumbs)

def gallery(media):
    # Keep both framing collections individually browsable and show the group photographs separately.
    works_list=[(i,t) for i,t in WORKS if i not in COLLECTIONS]
    works_list.extend((item['id'],item['title']) for item in frames().values())
    works_list.extend((key,painting[0]) for key,painting in SUPPLIED_PAINTINGS.items())
    works=''.join(photo(media,i,t,prefix='../',eager=n==0,context='work') for n,(i,t) in enumerate(works_list))
    originals=''.join(f'<a class="textlink" data-lightbox data-description="{escape(media[i]["alt"],quote=True)}" href="../{escape(media[i]["src"],quote=True)}">{label}</a>' for i,label in ((23,'Пять золотистых рельефов'),(25,'Шесть зимних сюжетов')))
    rooms=''.join(photo(media,i,t,prefix='../') for i,t in ROOMS)
    return f'''<div class="page-tint"><div class="container">{crumbs('Галерея')}<header class="page-intro"><p class="eyebrow"><span class="dash"></span> ФОТОГРАФИИ СТУДИИ</p><h1>Создано <i>руками</i></h1><p class="page-lede">Рельеф на холсте, цветной акрил и десертные свечи. Откройте фотографию, чтобы рассмотреть фактуру и детали.</p><div class="page-jump"><a class="textlink" href="#works">Работы</a><a class="textlink" href="#album">Альбом мастерской</a></div></header></div></div>
    <section id="works" class="container sub-section archive-section"><h2>Работы <i>студии</i></h2><div class="archive-grid" data-gallery>{works}</div><aside class="work-collection-sources" aria-label="Исходные фотографии подборок"><p>Исходные фотографии подборок</p><div data-gallery>{originals}</div></aside><a class="textlink section-link" href="../media/works/Delux-Art-Transparent-Works.zip" download>Скачать работы без фона · PNG</a></section>
    <section id="album" class="album-section"><div class="container sub-section"><p class="eyebrow"><span class="dash"></span> ЗА КАДРОМ</p><div class="section-intro"><h2>Альбом <i>мастерской</i></h2><p>Зал, свет и небольшие детали, которые создают настроение в студии.</p></div><div class="archive-grid room-archive" data-gallery>{rooms}</div></div></section>'''

def studio_map():
    point = '37.527876,55.681295'
    widget = 'https://yandex.ru/map-widget/v1/?' + urlencode({
        'll': point, 'mode': 'whatshere', 'whatshere[point]': point,
        'whatshere[zoom]': '17', 'z': '17', 'lang': 'ru_RU',
    })
    return f'''<iframe data-yandex-map class="studio-location-map" title="Яндекс Карты — {ADDRESS}" loading="lazy"
      width="560" height="340" referrerpolicy="strict-origin-when-cross-origin" src="{escape(widget,quote=True)}"></iframe>'''

def contacts(media):
    return f'''<div class="container contact-page">{crumbs('Контакты')}<header class="journal-mast" id="booking"><h1>Запись в студию</h1>
    <p class="journal-lede">Назовите Камиле занятие и удобный день. Она подскажет свободное время и подтвердит запись.</p>
    {booking_actions()}<p class="booking-number">+7 999 477-99-93</p></header>
    <section class="contact-info"><div id="map"><h2>Как нас найти</h2><address>{ADDRESS}</address>
    <a class="textlink" href="{YANDEX_BUILDING_URL}" target="_blank" rel="noopener noreferrer">Открыть в Яндекс Картах</a>
    {studio_map()}</div>
    <div id="social"><h2>Соцсети студии</h2>{social_links(exclude=('Telegram',))}</div></section>
    <button type="button" class="textlink form-trigger booking-demo" data-inquiry>Посмотреть пример формы записи</button></div>'''

def build(out,media):
    for slug,title,content in [('studio','О студии',studio(media)),('kamila','Об основательнице',kamila(media)),('gallery','Галерея работ и мастерской',gallery(media)),('contacts','Контакты',contacts(media))]:
        target=out/slug/'index.html'
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(shell(title,content,depth=1,section=slug),encoding='utf-8')
