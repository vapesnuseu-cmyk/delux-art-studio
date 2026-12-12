"""Delux Art workshop pages transcribed from the studio's supplied price boards."""
from dataclasses import dataclass
from pathlib import Path
from html import escape
from delux_channels import booking_actions
from delux_channels import urls
import delux_figurines
from delux_works import MEDIA, SCENTED_KEY, SUPPLIED_PAINTINGS, supplied_photo, supplied_image, photo_for, build_assets

ABSTRACT = supplied_image('right-brain-abstract')
ACRYLIC = supplied_image('acrylic-rabbit')
SCENTED = supplied_image(SCENTED_KEY)


@dataclass(frozen=True)
class Format:
    slug: str
    title: str
    category: str
    cover: int | tuple
    alt: str
    intro: str
    minimum: str
    boards: tuple
    offers: tuple


FORMATS = (
    Format("candles", "Ароматические свечи", "candles", SCENTED, SCENTED[1],
           "Сделайте ароматическую свечу в баночке или оформите её как десерт.",
           "2 000", (), (
               ("Свечи M", "2 000", "Сделайте одну ароматическую свечу в баночке и украсьте её по своему вкусу.", "1,5 часа"),
               ("Десертные свечи M", "2 300", "Оформите одну свечу в баночке как десерт и выберите любые украшения.", "2 часа"),
           )),
    Format("acrylic", "Живопись акрилом", "painting", ACRYLIC, ACRYLIC[1],
           "Напишите картину акрилом на холсте 30 × 40. В формате L вы можете выбрать любой сюжет для своей работы.",
           "2 000", (21,), (
               ("Акрил M", "2 000", "Напишите детальный сюжет акрилом на холсте 30 × 40 см на картонной основе.", "2 часа"),
               ("Акрил L", "2 500", "Выберите свой сюжет и напишите его акрилом на холсте 30 × 40 см на подрамнике.", "3 часа"),
           )),
    Format("intuitive-painting", "Правополушарное рисование", "painting", ABSTRACT, ABSTRACT[1],
           "Для картины можно выбрать прямоугольный или квадратный холст. В будни студия также проводит индивидуальные занятия.",
           "2 000", (26,), (
               ("Правополушарие M", "2 000", "Нарисуйте картину на холсте 30 × 40 см на картонной основе.", "1,5 часа"),
               ("Правополушарие L", "2 500", "Нарисуйте картину на подрамнике. Выберите холст 30 × 40 или 40 × 40 см.", "2 часа"),
               ("Правополушарие PRO", "9 000", "Нарисуйте картину на холсте 30 × 40 или 40 × 40 см на подрамнике. Занятие индивидуальное, в будний день.", ""),
           )),
    Format("art-events", "Арт-вечеринки", "events", 7,
           "Мастерская с общим столом и праздничными украшениями",
           "Студия принимает компании друзей, пары и детские группы. Для вечеринки, девичника и детского праздника мастерскую закрывают для вашей компании.",
           "2 700", (), (
               ("Арт-вечеринка", "3 000", "Соберите компанию до 8 человек на арт-вечеринку. Мастерская будет только для вас.", "3 часа"),
               ("Свидание", "8 500", "Приходите вдвоём на индивидуальный творческий мастер-класс со свечами и вином.", ""),
               ("Девичник", "2 800", "Устройте творческий девичник для компании до 8 человек. Студия будет только для вас.", "2 часа"),
               ("Детский праздник", "2 700", "Соберите до 8 детей на творческое занятие. На время праздника студия будет только для вашей группы.", "2 часа"),
           )),
)

CATEGORIES = {
    'all':'Все форматы', 'painting':'Живопись', 'oil':'Живопись маслом', 'acrylic':'Живопись акрилом',
    'texture':'Текстурная живопись', 'pearl':'Картина с жемчугом', 'resin':'Эпоксидная смола',
    'fluid':'Флюид-арт', 'intuitive':'Правополушарное рисование', 'candles':'Свечи', 'events':'Арт-вечеринки',
    'seasonal':'Сезонные мастер-классы',
}

TECHNIQUES = {
    'oil': ('painting oil', 'oil-lemons',
            'Напишите картину маслом. В подборке мастерской — натюрморт с лимонами.'),
    'texture': ('painting texture', 'textured-mountains',
                'Создайте картину с объёмной фактурой. На фото горы написаны рельефными мазками.'),
    'pearl': ('painting pearl', 3,
              'Украсьте картину жемчугом. На холсте «Ночное небо» ряды бусин складываются в волны.'),
    'resin': ('resin', 12,
              'Создайте декоративную работу из эпоксидной смолы. На фото — бирюзовое кольцо с золотистыми блёстками.'),
    'fluid': ('fluid', 16,
              'Покройте фигурку текучей краской. На фото видно, как цвета смешиваются на фигурке медвежонка.'),
}
TECHNIQUE_RATES = {
    'oil': (('M', '2 500'), ('L', '3 000')),
    'texture': (('M', '2 500'), ('L', '3 000')),
    'pearl': (('M', '2 500'), ('L', '3 000')),
    'resin': (('M', '2 000'), ('L', '2 500')),
    'fluid': (('M', '2 000'),),
}
FLUID_SURCHARGE = 'За некоторые фигурки предусмотрена доплата.'

def technique_booking_name(key, size):
    return f'{CATEGORIES[key]} {size}'

FORMAT_FILTERS = {'acrylic':'painting acrylic', 'intuitive-painting':'painting intuitive',
                  'candles':'candles', 'art-events':'events'}

# Media are examples from the supplied studio collection, not guaranteed outcomes.
ITEMS = {
    "candles": (("m", SCENTED), ("dessert-m", 15)),
    "acrylic": (("m", ACRYLIC), ("l", ACRYLIC)),
    "intuitive-painting": (("m", ABSTRACT), ("l", ABSTRACT), ("pro", ABSTRACT)),
    "art-events": (("party", 7), ("date", 9), ("bachelorette", 5), ("kids", 8)),
}

def format_price(raw):
    """Display each confirmed ruble amount while leaving source records untouched."""
    return ' / '.join(value.strip() + '\u00a0₽' for value in raw.split('/') if value.strip())


_FORMAT_HEADINGS = {
    'candles': 'Мастер-классы по ароматическим свечам',
    'art-events': 'Арт-вечеринки и творческие свидания',
}
_PRODUCT_HEADINGS = {
    ('candles', 'm'): 'Ароматическая свеча M',
    ('candles', 'dessert-m'): 'Десертная свеча M',
    ('acrylic', 'm'): 'Живопись акрилом M',
    ('acrylic', 'l'): 'Живопись акрилом L',
    ('intuitive-painting', 'm'): 'Правополушарное рисование M',
    ('intuitive-painting', 'l'): 'Правополушарное рисование L',
    ('intuitive-painting', 'pro'): 'Индивидуальное правополушарное рисование PRO',
    ('art-events', 'party'): 'Арт-вечеринка для компании',
    ('art-events', 'date'): 'Творческое свидание для двоих',
    ('art-events', 'bachelorette'): 'Творческий девичник',
    ('art-events', 'kids'): 'Детский творческий праздник',
}

def _view(fmt, photo_id, prefix):
    if isinstance(photo_id, tuple):
        return supplied_photo(Path(photo_id[0]).stem,prefix)
    return photo_for(MEDIA[photo_id], context='room' if fmt.category == 'events' else 'work', prefix=prefix)

def _technique_photo(photo,prefix):
    return supplied_photo(photo,prefix) if photo in SUPPLIED_PAINTINGS else photo_for(MEDIA[photo],context='work',prefix=prefix)


def _items(fmt):
    rows = zip(ITEMS[fmt.slug], fmt.offers, strict=True)
    if fmt.slug == 'candles':
        rows = sorted(rows, key=lambda row: int(''.join(row[1][1].split())))
    for (slug, cover), (title, price, desc, duration) in rows:
        yield slug, cover, title, price, desc, duration


# Every homepage example links to the exact workshop whose price and duration it shows.
PICKS = {
    'acrylic': ('m', 'Живопись акрилом'),
    'candles': ('m', 'Ароматическая свеча'),
    'intuitive-painting': ('m', 'Правополушарное рисование'),
    'art-events': ('party', 'Арт-вечеринка'),
}
EXPLANATIONS = {
    'candles': 'Сделайте одну ароматическую свечу в баночке.',
    'acrylic': 'Напишите картину акрилом на холсте 30 × 40.',
    'intuitive-painting': 'Нарисуйте картину на холсте в технике правополушарного рисования.',
    'art-events': 'Для групп студия уточнит программу и полную стоимость при записи.',
}
DURATION_ON_REQUEST = 'Длительность уточняется при записи'

def group_price_note(fmt, slug):
    if fmt.slug == 'art-events' and slug != 'date':
        return '<small class="group-price-note">Итоговую цену для группы уточнит студия.</small>'
    return ''

def featured_candle():
    candles = next(fmt for fmt in FORMATS if fmt.slug == 'candles')
    slug, cover, _, price, _, duration = next(item for item in _items(candles) if item[0] == 'dessert-m')
    return f'''<a class="atelier-feature pick-card" href="catalog/candles/{slug}/index.html">
    <span class="atelier-print"><span class="atelier-object">{_view(candles,cover,'').img(eager=True)}</span></span>
    <span class="atelier-caption"><span class="atelier-name">{_PRODUCT_HEADINGS['candles',slug]}</span>
    <span class="pick-meta"><strong>{format_price(price)}</strong><span>{duration}</span></span>
    <span class="atelier-open" aria-hidden="true">↗</span></span></a>'''

def seasonal_note():
    return '''<aside class="seasonal-note" data-category="seasonal" aria-labelledby="seasonal-title">
    <div><h2 id="seasonal-title">Сезонные мастер-классы</h2>
    <p>Всю информацию о сезонных мастер-классах, включая даты и стоимость, уточняйте в директе студии.</p></div>
    <a class="textlink" href="https://ig.me/m/delux_art_studio" target="_blank" rel="noopener noreferrer">Написать в директ <span aria-hidden="true">↗</span></a></aside>'''


def workshop_prices():
    def row(href, title, price):
        return f'<li><a href="{href}"><span>{escape(title)}</span><strong>{format_price(price)}</strong></a></li>'

    def group(title, rows, note=''):
        footnote = f'<p>{note}</p>' if note else ''
        return f'<div><h3>{title}</h3><ul>{"".join(rows)}</ul>{footnote}</div>'

    groups = []
    for fmt in FORMATS:
        rows = []
        for slug, _, _, price, _, _ in _items(fmt):
            title = _PRODUCT_HEADINGS[fmt.slug, slug]
            rows.append(row(f'catalog/{fmt.slug}/{slug}/index.html', title, price))
        note = 'Итоговую стоимость вечеринки, девичника и детского праздника студия уточнит при записи.' if fmt.slug == 'art-events' else ''
        groups.append(group(fmt.title, rows, note))
    for heading, techniques in (('Живопись и декоративные картины', ('oil','texture','pearl')), ('Смола и флюид-арт', ('resin','fluid'))):
        rows = [row('catalog/index.html#technique-' + key + '-' + size.lower(), technique_booking_name(key,size), price)
                for key in techniques for size,price in TECHNIQUE_RATES[key]]
        groups.append(group(heading, rows, FLUID_SURCHARGE if 'fluid' in techniques else ''))
    return f'''<details class="workshop-prices" id="workshop-prices"><summary>Цены на мастер-классы</summary>
    <div class="workshop-price-groups">{"".join(groups)}</div></details>'''


def home_section():
    cards = []
    for key, (slug, headline) in PICKS.items():
        fmt = next(f for f in FORMATS if f.slug == key)
        _, cover, _, price, _, duration = next(item for item in _items(fmt) if item[0] == slug)
        cards.append(f'''<a class="pick-card" href="catalog/{fmt.slug}/{slug}/index.html">
        <div class="dc-card-media">{_view(fmt,cover,'').img()}</div><div class="pick-info"><h3>{headline}</h3>
        <div class="pick-meta"><strong>{format_price(price)}</strong><span>{duration}</span>{group_price_note(fmt,slug)}</div></div></a>''')
    return f'''<section data-catalog id="formats" class="dc-section home-picks"><span id="catalog"></span><div class="dc-container">
    <div class="pick-heading"><h2>Мастер-классы</h2><a class="textlink pick-more" href="catalog/index.html#products">Весь каталог <span aria-hidden="true">→</span></a></div>
    <div class="pick-grid">{''.join(cards)}</div>{workshop_prices()}{seasonal_note()}</div></section>'''

def _technique_details():
    cards=[]
    for key, (tags, photo, description) in TECHNIQUES.items():
        image=_technique_photo(photo,'../').link(f'Рассмотреть пример техники «{CATEGORIES[key]}»', 'dc-technique-sample', show_label=False)
        heading = f'technique-{key}-title'
        rows = []
        for size, price in TECHNIQUE_RATES[key]:
            anchor = f'technique-{key}-{size.lower()}'
            name = escape(technique_booking_name(key, size), quote=True)
            rows.append(f'''<li id="{anchor}"><span id="{anchor}-size">{size}</span>
            <strong>{format_price(price)}</strong>
            <a class="choice-book" id="{anchor}-book" aria-labelledby="{anchor}-book {heading} {anchor}-size"
             data-booking-workshop="{name}" href="{escape(urls['tg-contact'],quote=True)}">Записаться в Telegram</a></li>''')
        surcharge = f'<p class="technique-surcharge">{FLUID_SURCHARGE}</p>' if key == 'fluid' else ''
        designs = delux_figurines.gallery() if key == 'fluid' else ''
        cards.append(f'''<article data-category="{tags}" id="technique-{key}" class="dc-technique-note"><figure data-gallery>{image}</figure><div><h3 id="{heading}">{CATEGORIES[key]}</h3>
        <p>{escape(description)}</p></div><div class="technique-prices"><ul>{''.join(rows)}</ul>{surcharge}</div>{designs}</article>''')
    return f'''<section id="techniques" class="dc-techniques" data-result-section aria-labelledby="technique-title">
    <h2 id="technique-title">Материалы и техники</h2>
    <div class="dc-technique-grid">{''.join(cards)}</div></section>'''

def catalog_page():
    groups=[]
    for fmt in FORMATS:
        rows=[]
        for slug, cover, title, price, description, duration in _items(fmt):
            photo=_view(fmt,cover,'../').img(eager=(fmt.slug=='candles' and slug=='m'))
            rows.append(f'''<li class="collection-piece">
            <a class="offer-choice" href="{fmt.slug}/{slug}/index.html">
            <div class="choice-image piece-{fmt.slug}-{slug}">{photo}</div>
            <div class="choice-text"><h3>{escape(_PRODUCT_HEADINGS[fmt.slug,slug])}</h3>
            <div class="pick-meta"><strong>{format_price(price)}</strong><span>{duration or DURATION_ON_REQUEST}</span></div></div></a>
            {group_price_note(fmt,slug)}
            <a class="choice-book" data-booking-workshop="{escape(title,quote=True)}" href="{escape(urls['tg-contact'],quote=True)}">Записаться в Telegram <span aria-hidden="true">↗</span></a>
            <p class="piece-outcome">{escape(description)}</p></li>''')
        groups.append(f'''<section data-category="{FORMAT_FILTERS[fmt.slug]}" class="choice-group" aria-labelledby="formats-{fmt.slug}">
        <h2 id="formats-{fmt.slug}"><a href="{fmt.slug}/index.html">{fmt.title} <span aria-hidden="true">↗</span></a></h2>
        <ul>{''.join(rows)}</ul></section>''')
    options=''.join(f'<option data-filter="{key}" value="{key}">{name}</option>' for key,name in CATEGORIES.items())
    return f'''<div id="formats" class="dc-section dc-shop" data-catalog><div class="dc-container" id="catalog">
    <header id="products" class="shop-header"><h1>Мастер-классы <i>в Москве</i></h1>
    <label class="shop-filter" hidden>Вид занятия <select data-offer-filter>{options}</select></label></header>
    <div class="choice-grid" data-result-section>{''.join(groups)}</div>{_technique_details()}{seasonal_note()}</div></div>'''

def detail(f):
    introductions = {
        'candles': 'Залейте ароматическую свечу в баночке. Выберите украшения или сделайте декор в виде десерта.',
        'acrylic': 'Напишите картину 30 × 40 см. Выберите холст на картоне или на подрамнике.',
        'intuitive-painting': 'Нарисуйте картину на прямоугольном или квадратном холсте. Индивидуальные занятия проходят в будни.',
        'art-events': 'Приходите вдвоём на творческое свидание или соберите до 8 человек на праздник. Итоговую цену для группы уточнит студия.',
    }
    cover = _view(f, f.cover, '../../')
    cover_link = cover.link(f'Открыть оригинал фотографии «{f.title}»', 'collection-image', eager=True, show_label=False)
    rows = []
    for slug, _, title, price, description, duration in _items(f):
        rows.append(f'''<li><a class="dc-offer-link collection-option" href="{slug}/index.html">
        <h3>{escape(title)}</h3><p>{escape(description)}</p>
        <div class="collection-rate"><strong>{format_price(price)}</strong><small>{duration or DURATION_ON_REQUEST}</small></div>
        <span class="collection-arrow" aria-hidden="true">→</span></a></li>''')
    boards = ''.join(
        f'<a href="../../media/{i:02}.webp" data-lightbox><img loading="lazy" decoding="async" src="../../media/{i:02}.webp" '
        f'width="{MEDIA[i]["width"]}" height="{MEDIA[i]["height"]}" alt="{escape(MEDIA[i]["alt"],quote=True)}"></a>'
        for i in f.boards)
    price_board = f'<details class="dc-price-board collection-board"><summary>Посмотреть оригинальный прайс</summary><div data-gallery>{boards}</div></details>' if boards else ''
    return f'''<article class="workshop-collection collection-{f.slug} dc-container">
    <nav class="collection-breadcrumbs" aria-label="Навигация по каталогу"><a href="../../index.html">Главная</a>
    <span aria-hidden="true">/</span><a href="../index.html#products">Мастер-классы</a></nav>
    <header class="collection-cover"><h1>{escape(f.title)}</h1>
    <div class="collection-lead"><p class="collection-start">от {format_price(f.minimum)}</p>
    <p class="collection-intro">{introductions[f.slug]}</p>
    <a class="collection-jump" href="#variants">Выбрать занятие <span aria-hidden="true">↓</span></a></div>
    <figure class="collection-plate" data-gallery>{cover_link}</figure></header>
    <section class="collection-options" id="variants" aria-labelledby="variant-heading">
    <h2 id="variant-heading">Варианты и запись</h2><ul>{''.join(rows)}</ul></section>
    {price_board}
    </article>'''


def product(f, item):
    slug, photo, title, price, desc, duration = item
    view = _view(f, photo, '../../../')
    media_style = 'print'
    caption = 'Пример работы в этой технике'
    if photo == SCENTED:
        media_style, caption = 'photo', 'Свечи Delux Art «Апельсин и корица»'
    elif f.category == 'events':
        media_style, caption = 'room', 'Мастерская Delux Art Studio'
    elif view.cutout:
        media_style, caption = 'still-life', 'Из коллекции студии'
    cover = view.link(f'Открыть оригинал фотографии «{title}»', 'dc-detail-media', eager=True, show_label=False)
    boards = "".join(
        f'<figure><a href="../../../media/{i:02}.webp" data-lightbox><img loading="lazy" decoding="async" src="../../../media/{i:02}.webp" alt="{escape(MEDIA[i]["alt"])}"></a></figure>'
        for i in f.boards)
    price_board = f'<details class="dc-price-board"><summary>Посмотреть оригинальный прайс</summary><div class="dc-product-boards" data-gallery>{boards}</div></details>' if boards else ''
    related = []
    for other, other_photo, _, cost, _, other_duration in _items(f):
        if other == slug:
            continue
        picture = ''
        if other_photo != photo:
            picture = f'<span class="related-work-image" aria-hidden="true">{_view(f, other_photo, "../../../").img()}</span>'
        related.append(f'''<li><a href="../{other}/index.html">{picture}<span class="related-work-copy">
        <span class="related-work-title">{escape(_PRODUCT_HEADINGS[f.slug,other])}</span>
        <span class="related-work-duration">{escape(other_duration or DURATION_ON_REQUEST)}</span></span>
        <strong>{format_price(cost)}</strong></a></li>''')
    return f'''<article class="dc-detail dc-container dc-product atelier-workshop" data-work-media="{media_style}">
<nav class="dc-crumbs" aria-label="Навигация по каталогу"><a href="../../index.html#products">Каталог</a>
<span aria-hidden="true">/</span><a href="../index.html">{f.title}</a></nav>
<div class="dc-detail-grid workshop-spread"><div class="dc-detail-copy"><h1>{escape(_PRODUCT_HEADINGS[f.slug,slug])}</h1>
<p class="dc-summary">{escape(desc)}</p>
<div class="product-meta"><strong>{format_price(price)}</strong><span>{escape(duration or DURATION_ON_REQUEST)}</span>{group_price_note(f,slug)}</div>
<section class="workshop-booking" id="booking" aria-label="Запись на занятие">{booking_actions(title)}</section></div>
<figure class="dc-product-figure" data-gallery>{cover}<figcaption>{caption}</figcaption></figure></div>
{price_board}
<div class="dc-product-notes"><section class="dc-directory-group"><div class="related-work-heading"><h2>Другие занятия</h2>
<a class="dc-back" href="../../index.html#products">Полный каталог</a></div><ul>{''.join(related)}</ul></section></div></article>'''


CSS = """
.dc-container{width:min(1200px,calc(100% - clamp(40px,10vw,144px)));margin-inline:auto}
.dc-section,.dc-detail{--dc-rule:#d7c6ae;--dc-ink:#38291f;--dc-secondary:#6b5744;--dc-serif:Georgia,'Times New Roman',serif;color:var(--dc-ink)}
.dc-section{position:relative;padding:clamp(54px,8vw,108px) 0}
.dc-intro{display:flex;align-items:end;justify-content:space-between;gap:32px}
.dc-eyebrow,.dc-card-category{font:500 11px/1.5 Arial,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:var(--dc-secondary);margin:0 0 12px}
.dc-intro h1,.dc-intro h2,.dc-detail h1,.dc-offer-group h2{font:400 clamp(38px,5vw,70px)/1.07 var(--dc-serif);letter-spacing:-.045em;margin:0;color:inherit}
.dc-intro-note{max-width:320px;line-height:1.55;color:var(--dc-secondary);margin:0 0 5px}
.dc-filters{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0}
.dc-filter{padding:9px 16px;border:1px solid var(--dc-rule);border-radius:100px;font:inherit;font-size:14px;color:var(--dc-ink);background:transparent;cursor:pointer}
.dc-filter[aria-pressed=true],.dc-filter:hover{color:#fff7e7;background:#543d2a;border-color:#543d2a}
.dc-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:36px 22px}
.dc-card{min-width:0;grid-column:span 2}.dc-card:nth-child(n+4){grid-column:span 3}
.dc-grid:has(.dc-card[hidden]) .dc-card{grid-column:span 2}
.dc-card[hidden]{display:none!important}
.dc-card-link,.dc-card-link:visited{display:block;color:inherit;text-decoration:none}
.dc-card-media{width:100%;aspect-ratio:1.36;overflow:hidden;background:#e7d8c5}
.dc-card:nth-child(n+4) .dc-card-media{aspect-ratio:1.7}
.dc-card-media img,.dc-detail-media img{width:100%;height:100%;display:block;object-fit:cover}
.dc-card-media img{transition:transform .35s ease}
.dc-card-link:hover img{transform:scale(1.025)}
.dc-card-foot{display:grid;grid-template-columns:1fr auto;column-gap:7px;align-items:baseline;padding:17px 0 13px;border-bottom:1px solid var(--dc-rule)}
.dc-card-category,.dc-card h3{grid-column:1/-1}
.dc-card-category{font-size:10px;margin-bottom:4px}
.dc-card h3,.dc-offer h3{font:400 clamp(25px,2.4vw,36px)/1.14 var(--dc-serif);margin:0 0 12px;letter-spacing:-.025em}
.dc-price{color:var(--dc-ink);font:500 16px/1.45 Arial,sans-serif}.dc-card-detail,.dc-back{color:var(--dc-secondary);text-decoration:underline;text-underline-offset:4px;font-size:14px}
.dc-detail{padding-top:25px;padding-bottom:75px}
.dc-crumbs{display:flex;align-items:center;gap:10px;margin-bottom:24px;color:var(--dc-secondary);font-size:14px}.dc-crumbs a,.dc-crumbs a:visited,.dc-back:visited{color:inherit}
.dc-detail-grid{display:grid;grid-template-columns:1.02fr 1fr;align-items:center;gap:clamp(26px,5vw,75px)}
.dc-detail-media{aspect-ratio:1.07;overflow:hidden;background:#e7d8c5}
.dc-summary{max-width:500px;line-height:1.6;color:var(--dc-secondary);font-size:18px;margin:22px 0}
.dc-detail-from{font:400 27px/1.2 var(--dc-serif);margin:0 0 20px}
.dc-cta,.dc-cta:visited{display:inline-block;background:#543d2a;color:#fff7ea;text-decoration:none;padding:14px 23px;border-radius:2px;font-size:15px}
.dc-offer-group{margin:clamp(52px,8vw,110px) 0 30px;display:grid;grid-template-columns:1fr 1.65fr;gap:clamp(25px,5vw,80px)}
.dc-offer-group h2{font-size:clamp(37px,4vw,58px)}
.dc-offers{margin:0;padding:0;list-style:none}
.dc-offer{padding:20px 0;border-top:1px solid var(--dc-rule)}.dc-offer:last-child{border-bottom:1px solid var(--dc-rule)}
.dc-offer-title{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.dc-offer-title span{font:400 clamp(18px,2vw,27px)/1.15 var(--dc-serif);white-space:nowrap}.dc-offer p{margin:0;max-width:540px;line-height:1.55;color:var(--dc-secondary)}.dc-duration{display:inline-block;margin-top:8px;font-size:14px;font-weight:600}
.dc-price-board{margin:20px 0 40px}.dc-price-board summary{cursor:pointer;color:var(--dc-secondary);text-decoration:underline;text-underline-offset:4px}
.dc-price-board div{display:flex;gap:12px;align-items:start;flex-wrap:wrap;margin:15px 0}.dc-price-board img{display:block;max-width:min(100%,360px);height:auto}
@media(max-width:850px){.dc-intro{display:block}.dc-intro-note{max-width:480px;margin-top:14px}.dc-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 18px}.dc-card,.dc-card:nth-child(n+4),.dc-grid:has(.dc-card[hidden]) .dc-card{grid-column:span 1}.dc-card:nth-child(n+4) .dc-card-media{aspect-ratio:1.36}.dc-detail-grid{gap:25px}.dc-offer-group{grid-template-columns:1fr 1.5fr;gap:24px}.dc-detail h1{font-size:clamp(35px,5vw,55px)}}
@media(max-width:600px){.dc-container{width:calc(100% - 36px)}.dc-grid,.dc-detail-grid,.dc-offer-group{grid-template-columns:minmax(0,1fr)}.dc-detail h1{font-size:clamp(37px,9vw,54px)}.dc-detail-media{aspect-ratio:1.38}.dc-card h3{font-size:28px}.dc-card-media,.dc-card:nth-child(n+4) .dc-card-media{aspect-ratio:1.5}.dc-section{padding:60px 0}.dc-offer-title{flex-wrap:wrap}.dc-filters{gap:6px}.dc-filter{padding:7px 12px;font-size:13px}}
@media(prefers-reduced-motion:reduce){.dc-card-media img{transition:none}}
.dc-cta,.dc-index-action{font-family:inherit;border:0;cursor:pointer}
.dc-index-action{display:inline-block;margin-top:30px;background:#543d2a;color:#fff7ea!important;padding:14px 23px;text-decoration:none}
.dc-offer-link,.dc-offer-link:visited{display:block;color:inherit;text-decoration:none}
.dc-view{display:block;margin-top:12px;color:#614932;text-decoration:underline;text-underline-offset:3px;font-size:14px}
.dc-directory{padding-bottom:80px;color:#38291f}.dc-directory h2,.dc-product-notes h2{font:400 clamp(33px,4vw,48px)/1.13 Georgia,serif;letter-spacing:-.03em;margin:4px 0 24px}
.dc-directory-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:30px}
.dc-directory-group h3{font:400 27px/1.1 Georgia,serif;margin:5px 0 15px}
.dc-directory-group ul{list-style:none;padding:0;margin:0 0 22px}
.dc-directory-group li{border-top:1px solid #d7c6ae}
.dc-directory-group li a,.dc-directory-group li a:visited{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:12px 0;text-decoration:none;color:inherit}
.dc-directory-group li a span{text-decoration:underline;text-underline-offset:3px}
.dc-directory-group li strong{font:500 16px/1.35 Arial,sans-serif;white-space:nowrap}
.dc-crumbs{flex-wrap:wrap}
.dc-product-figure{margin:0}.dc-product-figure .dc-detail-media{display:block}
.dc-product-figure figcaption{font-size:13px;margin:6px 0;color:#6b5744}
.dc-product-price{font:400 clamp(30px,3.8vw,48px)/1.1 Georgia,serif;margin:26px 0}
.dc-product-price span{display:block;font:500 12px/1.5 Arial,sans-serif;text-transform:uppercase;letter-spacing:.13em;color:#6b5744;margin-bottom:4px}
.dc-product-duration{font-size:15px;margin-top:15px;color:#6b5744}
.dc-product-notes{display:grid;grid-template-columns:1.28fr 1fr;gap:clamp(28px,6vw,86px);padding-top:clamp(40px,6vw,85px)}
.dc-product-boards{display:flex;align-items:start;gap:12px}.dc-product-boards figure{margin:0;min-width:0;max-width:360px}.dc-product-boards img{max-width:100%;height:auto;display:block}
@media(max-width:850px){.dc-directory-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.dc-directory-grid,.dc-product-notes{grid-template-columns:1fr}}
.dc-section,.dc-detail{--dc-rule:var(--line);--dc-ink:var(--ink);--dc-secondary:var(--muted);--dc-serif:var(--serif)}
.dc-intro h1,.dc-intro h2,.dc-detail h1,.dc-offer-group h2,.dc-card h3,.dc-offer h3,.dc-detail-from,.dc-directory h2,.dc-directory-group h3,.dc-product-notes h2,.dc-product-price{font-family:var(--serif);font-weight:500}
.dc-filter[aria-pressed=true],.dc-filter:hover{background:var(--studio-button);border-color:var(--studio-accent)}
.dc-card-link{background:#fffaf4;border:1px solid #e8dbd0;border-radius:18px;overflow:hidden;height:100%;transition:border-color .2s,box-shadow .2s}
.dc-card-link:hover,.dc-card-link:focus-visible{border-color:#cfb7a4;box-shadow:var(--shadow)}
.dc-card-foot{padding:17px clamp(14px,1.8vw,25px) 20px;border:0}
.dc-card-category,.dc-eyebrow{color:#795c48;font-size:12px;letter-spacing:.13em}
.dc-detail-media,.dc-product-boards img,.dc-price-board img{border-radius:clamp(13px,1.7vw,24px)}
.dc-cta,.dc-cta:visited,.dc-index-action{background:var(--studio-button);color:#fff8f1;border-radius:999px;padding:13px 24px;min-height:46px;font-weight:500}
.dc-cta:hover,.dc-index-action:hover{background:#624148}
.dc-directory-group{border-radius:18px;background:#fffaf5;border:1px solid var(--line);padding:clamp(16px,2.1vw,28px)}
.dc-directory-group ul{margin-bottom:0}.dc-directory-group li:first-child{border-top:0}
.dc-crumbs a,.dc-card-detail,.dc-back,.dc-view{text-underline-offset:4px;color:#705246}.dc-crumbs{font-size:14px}.dc-product-figure figcaption{color:var(--muted)}
.dc-directory-group li a{flex-wrap:wrap}.dc-directory-group li strong{white-space:normal}
.dc-section .dc-grid,.dc-technique-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2.4vw,30px)}
.dc-section .dc-grid .dc-card,.dc-section .dc-grid:has(.dc-card[hidden]) .dc-card{grid-column:auto}
.dc-section .dc-card .dc-card-media{aspect-ratio:1.55}
.dc-card-media{position:relative}
.dc-photo-credit{position:absolute;bottom:5px;left:6px;border-radius:4px;padding:2px 6px;background:#fff9efeb;color:#403733;font:500 11px/1.4 system-ui,sans-serif}
.dc-card-media img.dc-native-art,.dc-detail-media img.dc-native-art,.archive-grid img.dc-native-art,.dc-technique-sample img.dc-native-art,.delux-viewer-img[src*="/media/workshops/"]{object-fit:scale-down;background:#f3ece3}
.archive-grid img.dc-native-art{padding:10px 10px 36px;box-sizing:border-box}
.dc-card-link:has(img.dc-native-art):hover img{transform:none}
.dc-techniques{padding:0 0 clamp(44px,6vw,80px)}
.dc-techniques h2{margin-bottom:12px}.dc-techniques>p:not(.dc-eyebrow){max-width:660px;color:var(--muted)}
.dc-technique-grid{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:22px}
.dc-technique-note{display:grid;grid-template-columns:minmax(105px,.62fr) minmax(0,1.38fr);align-items:start;gap:16px;padding:clamp(16px,2vw,28px);border:1px solid var(--line);border-radius:18px;background:#fffaf4}
.dc-technique-note figure{margin:0;min-width:0}
.dc-technique-sample{display:block;width:100%;aspect-ratio:3/4;position:relative;overflow:hidden;border-radius:12px;background:#f3ece3}
.dc-technique-sample img{display:block;width:100%;height:100%;box-sizing:border-box;object-fit:contain;padding:7px 7px 32px}
.dc-technique-sample .work-original-hint{left:4px;right:4px;text-align:center;padding:4px 5px}
.dc-technique-note h3{margin:0 0 10px;font:500 clamp(25px,2.5vw,36px)/1.08 var(--serif)}
.dc-technique-note p{color:var(--muted);margin:0 0 10px}
.dc-technique-note:target{border-color:#a38262}
@media(max-width:850px){.dc-section .dc-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.dc-section .dc-grid,.dc-technique-grid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:420px){.dc-technique-note{grid-template-columns:minmax(0,1fr)}.dc-technique-sample{max-width:180px;aspect-ratio:1.04}}
/* Keep each published option and its decision information together. */
.home-picks,.dc-shop{padding-block:clamp(34px,5vw,68px)}
.pick-heading,.shop-header{margin-bottom:20px}
.pick-heading{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}
.pick-heading h2,.shop-header h1,.dc-techniques h2{margin:0;font:500 clamp(34px,4.4vw,60px)/1.04 var(--serif);letter-spacing:-.04em}
.pick-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(12px,1.8vw,22px)}
.pick-card,.choice-group,.dc-technique-note{color:var(--ink);border:1px solid var(--line);border-radius:18px;background:#fffaf4}
.pick-card{overflow:hidden;display:flex;flex-direction:column;text-decoration:none}
.pick-card .dc-card-media{aspect-ratio:1.75}
.pick-info{padding:clamp(12px,1.6vw,20px);display:flex;flex:1;flex-direction:column}
.pick-info h3,.choice-group h2,.offer-choice h3{margin:0;font:500 clamp(23px,2.1vw,33px)/1.12 var(--serif);letter-spacing:-.025em}
.pick-info p,.choice-group>p,.choice-text p,.shop-header p{margin:7px 0 12px;color:var(--muted);line-height:1.42}
.pick-meta,.product-meta{display:flex;align-items:baseline;flex-wrap:wrap;gap:3px 12px;font-variant-numeric:tabular-nums}
.pick-meta{margin-top:auto}.pick-meta strong,.product-meta strong{white-space:nowrap;color:var(--ink)}
.pick-meta span,.product-meta span,.offer-credit{font-size:.875rem;color:var(--muted)}
.pick-card:hover h3,.offer-choice:hover h3,.choice-group>h2 a:hover{text-decoration:underline;text-underline-offset:.18em}
.shop-filter{display:flex;align-items:center;gap:10px;font-weight:600;flex-wrap:wrap}
.shop-filter select{max-width:100%;min-height:44px;background:#fffaf4;border:1px solid #ba9f88;border-radius:12px;padding:8px 11px;font:inherit;color:var(--ink)}
.shop-filter[hidden],[data-result-section][hidden],[data-category][hidden]{display:none!important}
.choice-grid{display:grid;grid-template-columns:1fr 1fr;gap:clamp(14px,2.4vw,30px);align-items:start}
.choice-group{padding:clamp(14px,2vw,26px);min-width:0}
.choice-group>h2 a{text-decoration:underline;text-decoration-color:#c3ab97;text-underline-offset:.16em}
.choice-group>p{margin-bottom:14px}
.choice-group ul{list-style:none;padding:0;margin:0}
.offer-choice{display:grid;grid-template-columns:64px minmax(0,1fr) 1rem;gap:12px;align-items:center;border-top:1px solid var(--line);padding:12px 0;color:inherit;text-decoration:none}
.choice-image{border-radius:9px;overflow:hidden;background:#f3ece3;height:70px}
.choice-image img{width:100%;height:100%;object-fit:contain}.choice-image img:not(.dc-native-art):not(.delux-work-image){object-fit:cover}
.choice-text h3{font-size:clamp(20px,1.6vw,25px)}.choice-text p{font-size:.9rem;margin:4px 0}
.choice-arrow{font-weight:600;color:#805d4f}.offer-credit{display:block;margin-top:8px}
.dc-shop .dc-techniques{padding:clamp(26px,4vw,60px) 0 0}
.dc-technique-grid{margin-top:16px}.dc-technique-note{grid-template-columns:84px minmax(0,1fr);gap:14px;padding:14px}
.dc-technique-note .dc-technique-sample{aspect-ratio:3/4}.dc-technique-note .dc-technique-sample img{padding:2px}
.dc-technique-note h3{font-size:clamp(23px,1.9vw,30px)}
.dc-detail .dc-detail-grid{gap:clamp(20px,4vw,52px)}.dc-detail .dc-detail-media{max-height:395px}
.dc-detail .dc-offer-group{margin:clamp(26px,4vw,56px) 0 20px}
.dc-product-notes{display:block;padding:0;max-width:770px}
.product-meta{margin:16px 0 20px}.product-meta strong{font:500 32px/1.1 var(--serif)}
.dc-detail-copy .hero-actions{margin-top:14px;gap:14px}.form-trigger{background:transparent;cursor:pointer;border:0;border-bottom:1px solid var(--line);padding:8px 0}
@media(max-width:850px){.pick-grid{grid-template-columns:1fr 1fr}.choice-grid{grid-template-columns:1fr}}
@media(max-width:600px){.pick-grid{gap:10px}.pick-info{padding:11px}.pick-info h3{font-size:22px;overflow-wrap:break-word}
.pick-info p{font-size:.86rem}.pick-meta{gap:3px 8px}.pick-meta span{font-size:.8rem}
.dc-detail-grid .dc-detail-copy{grid-row:1}.dc-detail .dc-detail-media{max-height:210px}
.choice-image{height:60px}.offer-choice{grid-template-columns:46px minmax(0,1fr) .8rem;gap:10px}
.dc-shop .dc-technique-grid{grid-template-columns:minmax(0,1fr)}
.dc-shop .dc-technique-note{grid-template-columns:68px minmax(0,1fr);gap:10px}}
@media(max-width:370px){.pick-grid{grid-template-columns:1fr}.pick-card{display:grid;grid-template-columns:75px minmax(0,1fr)}.pick-card .dc-card-media{aspect-ratio:auto;height:100%}.pick-info p{margin:4px 0 6px}}

/* Standalone workshop catalogue and workshop sheets. */
.dc-shop,.dc-detail {
  --atelier-wine: #612e38;
  --atelier-walnut: #493129;
  --atelier-rule: #d7c6b6;
  --atelier-mat: #f1e9dd;
}
.dc-shop.dc-section { padding-top:clamp(16px,2.4vw,36px); }
.dc-shop .shop-header {
  padding:clamp(28px,3vw,48px) clamp(28px,4.7vw,72px); margin-bottom:clamp(28px,3.8vw,56px);
  color:#fff9ed; border-radius:clamp(14px,2vw,26px);
  background-color:#4d3433; background-size:cover;
  background-image:linear-gradient(90deg,rgba(49,26,34,.97) 0%,rgba(55,31,34,.88) 43%,rgba(61,36,32,.21) 83%),url("media/responsive/05-960.webp");
  background-position:center,center 56%;
}
.dc-shop .shop-header h1 { max-width:18ch; color:#fff8eb; font-size:clamp(39px,5.1vw,72px); line-height:.97; }
.dc-shop .shop-header p { max-width:36ch; margin:14px 0 20px; color:#f4e3d3; }
.dc-shop .shop-filter { font-size:14px; color:#fff6e8; }
.dc-shop .shop-filter select { color:#3e2b27; background:#fff8eb; border:1px solid #e6d4bb; border-radius:8px; }
.dc-shop .choice-grid { gap:clamp(35px,4.6vw,66px); }
.dc-shop .choice-group,.dc-shop .dc-technique-note {
  border:0; border-top:1px solid var(--atelier-rule); border-radius:0; background:transparent;
}
.dc-shop .choice-group { padding:16px 0 0; }
.dc-shop .choice-group h2 { font-size:clamp(29px,3.2vw,45px); }
.dc-shop .choice-group h2 a { color:var(--atelier-walnut); text-decoration:none; }
.dc-shop .choice-group h2 a:hover { text-decoration:underline; text-decoration-thickness:1px; }
.dc-shop .choice-group>p { max-width:55ch; margin:8px 0 16px; }
.dc-shop .offer-choice {
  grid-template-columns:clamp(76px,7vw,99px) minmax(0,1fr) 22px;
  gap:clamp(12px,1.3vw,20px); padding:14px 0; border-color:#e6d9cd;
}
.dc-shop .choice-image {
  display:grid; height:auto; aspect-ratio:1 / 1.05; background:var(--atelier-mat);
  border-radius:10px; outline:1px solid #a48d7129; outline-offset:-1px;
}
.dc-shop .choice-image img { display:block; min-height:0; min-width:0; }
.dc-shop .choice-text h3 { color:var(--atelier-walnut); font-size:clamp(22px,1.85vw,29px); }
.dc-shop .choice-text p { margin:5px 0 8px; line-height:1.42; }
.dc-shop .pick-meta strong { color:var(--atelier-wine); }
.dc-shop .pick-meta span:not(.group-price-note),
.dc-detail .product-meta span:not(.group-price-note) { border-left:1px solid #bfaa98; padding-left:10px; }
.dc-shop .choice-arrow { color:var(--atelier-wine); font-size:20px; font-weight:400; }
.dc-shop .offer-credit { font-size:12px; }
.dc-shop .dc-techniques { margin-top:clamp(32px,5vw,70px); padding:0; }
.dc-shop .dc-technique-grid { gap:8px clamp(32px,4.6vw,66px); }
.dc-shop .dc-technique-note { grid-template-columns:clamp(90px,9vw,125px) minmax(0,1fr); gap:18px; padding:16px 0; }
.dc-shop .dc-technique-sample { background:var(--atelier-mat); }
.dc-shop .dc-technique-note h3 { color:var(--atelier-walnut); }
.dc-detail .dc-detail-grid { gap:clamp(25px,5vw,76px); }
.dc-detail .dc-detail-copy h1 { color:var(--atelier-walnut); line-height:1.01; text-wrap:balance; }
.dc-detail .dc-detail-media {
  display:block; max-height:460px; position:relative; border-radius:clamp(13px,1.7vw,22px);
  background:var(--atelier-mat); outline:1px solid #ab947840; outline-offset:-1px;
}
.dc-detail .dc-product-figure figcaption { color:#735f51; font-family:var(--serif); font-style:italic; font-size:16px; }
.dc-detail.dc-product .product-meta { column-gap:12px; }
.dc-detail.dc-product .product-meta strong,.dc-detail .dc-detail-from { color:var(--atelier-wine); font-size:clamp(32px,3.5vw,48px); }
.dc-detail .mobile-book-actions .telegram-book,.dc-detail .dc-cta {
  background:var(--atelier-wine); color:#fff7ef; border-color:var(--atelier-wine);
}
.dc-detail .mobile-book-actions .telegram-book:hover,.dc-detail .dc-cta:hover { background:#47202b; }
.dc-detail .mobile-book-actions .call-studio { border-color:#ad907f; color:var(--atelier-walnut); }
.dc-detail .dc-product-notes .dc-directory-group { border:0; border-radius:0; background:transparent; padding:0; }
.dc-detail .dc-product-notes h2 { color:var(--atelier-walnut); margin-bottom:14px; }
.dc-detail .dc-directory-group li { border-top:1px solid var(--atelier-rule); }
.dc-detail .dc-price-board { border-block:1px solid var(--atelier-rule); margin:clamp(23px,3.6vw,52px) 0; }
.dc-detail .dc-price-board summary { padding:14px 1px; color:var(--atelier-walnut); text-decoration:none; }
.dc-detail .dc-price-board summary:hover { text-decoration:underline; }
.dc-detail .dc-offer-title span { white-space:nowrap; color:var(--atelier-wine); }
.dc-shop :is(a,select):focus-visible,.dc-detail :is(a,summary):focus-visible { outline:2px solid #91562f; outline-offset:3px; }
@media(max-width:640px) {
  .dc-shop.dc-section { padding-top:10px; }
  .dc-shop .shop-header { padding:17px; margin-bottom:21px; background-position:center,61% center; }
  .dc-shop .shop-header h1 { font-size:clamp(35px,9vw,48px); }
  .dc-shop .shop-header p { max-width:32ch; margin:7px 0 10px; font-size:15px; }
  .dc-shop .shop-filter { gap:6px 10px; }
  .dc-shop .shop-filter select { min-width:0; min-height:44px; font-size:16px; }
  .dc-shop .choice-group { padding-top:12px; }
  .dc-shop .offer-choice { grid-template-columns:clamp(64px,18vw,82px) minmax(0,1fr) 12px; gap:9px; padding:12px 0; }
  .dc-shop .choice-arrow { font-size:15px; }
  .dc-shop .choice-text h3 { font-size:22px; }
  .dc-shop .dc-technique-note { grid-template-columns:76px minmax(0,1fr); gap:13px; }
  .dc-detail { padding-top:12px; }
  .dc-detail .dc-crumbs { margin-bottom:12px; }
  .dc-detail .dc-detail-grid { gap:12px; }
  .dc-detail.dc-product .product-meta { margin:4px 0 0; }
  .dc-detail.dc-product .mobile-book-actions { gap:8px; }
  .dc-detail.dc-product .mobile-book-actions a { padding-inline:13px; }
}
@media(max-width:360px) {
  .dc-shop .shop-header { padding:13px 15px; margin-bottom:15px; }
  .dc-shop .choice-group { padding-top:9px; }
  .dc-shop .choice-group>p { margin:5px 0 9px; }
  .dc-shop .offer-choice { padding:10px 0; }
}
"""


def build(out: Path):
    from delux_common import shell
    out = Path(out)
    build_assets(out)
    delux_figurines.build_assets(out)
    dest = out / "catalog"
    dest.mkdir(parents=True, exist_ok=True)
    (out/"catalog.css").write_text(CSS,encoding="utf-8")
    (dest/"index.html").write_text(shell("Мастер-классы",catalog_page(),depth=1,section="catalog"),encoding="utf-8")
    for f in FORMATS:
        folder = dest/f.slug
        folder.mkdir(exist_ok=True)
        (folder/"index.html").write_text(shell(f.title,detail(f),depth=2,section="catalog"),encoding="utf-8")
        for item in _items(f):
            page = folder/item[0]
            page.mkdir(exist_ok=True)
            (page/"index.html").write_text(shell(item[2],product(f,item),depth=3,section="catalog"),encoding="utf-8")
