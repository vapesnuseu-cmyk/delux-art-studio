"""Primary studio pages. The supplied photo library and studio biography are shared with the home page."""
from html import escape
from urllib.parse import quote

from delux_common import shell

INTRO = 'Привет, я Камила! Мне 18 лет, и я изучаю дизайн и архитектуру в университете. С детства люблю рисовать и делать что-то своими руками. Я открыла Delux Art Studio в Москве. Приходите ко мне в мастерскую — будем творить вместе!'
PROFILE = 'https://www.instagram.com/delux_art_studio/'
ADDRESS = 'Москва, улица Крупской, 5'
WORKS = ((25,'Зимние сюжеты в рамках'),(3,'Ночное небо'),(23,'Рельефные картины'),
         (12,'Бирюза и золото'),(16,'Фигурка медведя'),(13,'Десертная свеча с ягодами'),
         (15,'Шоколадная свеча'),(6,'Свечи на полке'))
ROOMS = ((5,'Стол для занятий'),(7,'Зал мастерской'),(1,'Декоративный камин'),
         (2,'Детали у камина'),(4,'Праздничная открытка'),(8,'Зимние гномы'),
         (9,'Столик в вечернем свете'),(10,'Уголок с диваном'),(11,'Свет на кирпичной стене'),
         (14,'Вход в мастерскую'))

def photo(media, i, caption, cls='', prefix='', eager=False):
    m=media[i]
    src=escape(prefix+m['src'],quote=True)
    alt=escape(m['alt'],quote=True)
    priority='fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<figure class="{cls}"><a href="{src}" data-lightbox aria-label="Рассмотреть фото: {escape(caption,quote=True)}"><img {priority} decoding="async" width="{m["width"]}" height="{m["height"]}" src="{src}" alt="{alt}"></a><figcaption>{escape(caption)}</figcaption></figure>'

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
    return f'''<div class="page-tint"><div class="container">{crumbs('Об основательнице')}<section class="page-split about-top">
    <div class="page-copy"><p class="eyebrow"><span class="dash"></span> ОБ ОСНОВАТЕЛЬНИЦЕ</p><h1>Камила<br><i>Рамазанова</i></h1>
    <p class="page-lede">{INTRO}</p><div class="hero-actions"><a class="primary" href="../studio/index.html">Заглянуть в мастерскую</a><a class="textlink" href="../contacts/index.html">Связаться со мной</a></div></div>
    <figure class="page-portrait" data-gallery><a href="../media/founder.webp" data-lightbox aria-label="Открыть портрет Камилы"><img src="../media/founder.webp" width="876" height="1280" fetchpriority="high" alt="Камила Рамазанова, основательница Delux Art Studio"></a><figcaption>Камила Рамазанова · Москва</figcaption></figure></section></div></div>
    <section class="container booking-info founder-invite"><div><p class="eyebrow">ПРИГЛАШЕНИЕ В МАСТЕРСКУЮ</p><h2>Будем творить <i>вместе</i></h2></div><a class="primary" href="../catalog/index.html">Выбрать занятие</a></section>'''

def gallery(media):
    works=''.join(photo(media,i,t,prefix='../',eager=n==0) for n,(i,t) in enumerate(WORKS))
    rooms=''.join(photo(media,i,t,prefix='../') for i,t in ROOMS)
    return f'''<div class="page-tint"><div class="container">{crumbs('Галерея')}<header class="page-intro"><p class="eyebrow"><span class="dash"></span> ФОТОГРАФИИ СТУДИИ</p><h1>Создано <i>руками</i></h1><p class="page-lede">Рельеф на холсте, цветной акрил и десертные свечи. Откройте фотографию, чтобы рассмотреть фактуру и детали.</p><div class="page-jump"><a class="textlink" href="#works">Работы</a><a class="textlink" href="#album">Альбом мастерской</a></div></header></div></div>
    <section id="works" class="container sub-section archive-section"><h2>Работы <i>студии</i></h2><div class="archive-grid" data-gallery>{works}</div></section>
    <section id="album" class="album-section"><div class="container sub-section"><p class="eyebrow"><span class="dash"></span> ЗА КАДРОМ</p><div class="section-intro"><h2>Альбом <i>мастерской</i></h2><p>Зал, свет и небольшие детали, которые создают настроение в студии.</p></div><div class="archive-grid room-archive" data-gallery>{rooms}</div></div></section>'''

def contacts(media):
    route='https://yandex.ru/maps/?text='+quote(ADDRESS)
    image=photo(media,5,'Delux Art Studio · Москва','contact-photo',prefix='../',eager=True)
    return f'''<div class="page-tint"><div class="container">{crumbs('Контакты')}<section class="page-split contacts-top"><div class="page-copy">
    <p class="eyebrow"><span class="dash"></span> КОНТАКТЫ</p><h1>До встречи<br><i>в студии</i></h1><p class="page-lede">Позвоните или напишите Камиле, чтобы выбрать мастер-класс и узнать свободные даты.</p></div><div data-gallery>{image}</div></section></div></div>
    <section class="container sub-section contact-info"><div><p class="eyebrow"><span class="dash"></span> МОСКВА</p><h2>Как нас <i>найти</i></h2><address>{ADDRESS}</address><a class="textlink" href="{route}" target="_blank" rel="noopener noreferrer">Открыть в Яндекс Картах</a></div>
    <dl><div><dt>Телефон</dt><dd><a href="tel:+79994779993">+7 999 477-99-93</a></dd></div><div><dt>Instagram</dt><dd><a href="{PROFILE}" target="_blank" rel="noopener noreferrer">@delux_art_studio</a></dd></div></dl></section>
    <section class="container booking-info"><div><h2>Запись на <i>занятие</i></h2><p>В предварительной версии можно посмотреть форму записи. Для реального бронирования свяжитесь со студией по телефону или в Instagram.</p></div><button class="primary" type="button" data-inquiry>Открыть форму записи</button></section>'''

def build(out,media):
    for slug,title,content in [('studio','О студии',studio(media)),('kamila','Об основательнице',kamila(media)),('gallery','Галерея работ и мастерской',gallery(media)),('contacts','Контакты',contacts(media))]:
        target=out/slug/'index.html'
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(shell(title,content,depth=1,section=slug),encoding='utf-8')
