"""Delux Art workshop pages transcribed from the studio's supplied price boards."""
from dataclasses import dataclass
from pathlib import Path
from html import escape
from delux_works import MEDIA, photo_for, build_assets


@dataclass(frozen=True)
class Format:
    slug: str
    title: str
    category: str
    cover: int
    alt: str
    intro: str
    minimum: str
    boards: tuple
    offers: tuple


FORMATS = (
    Format("interior", "Интерьерная живопись", "painting", 23,
           "Серия светлых рельефных картин с золотыми деталями",
           "Создайте картину для дома. Выберите более сложный сюжет на холсте на картоне или напишите свой сюжет на холсте на подрамнике.",
           "2 000", (17, 19), (
               ("Интерьерная M", "2 000", "Холст на картоне 30 × 40, более сложный сюжет.", "2 часа"),
               ("Интерьерная L", "2 500 / 2 600", "Холст на подрамнике 30 × 40, любой сюжет. В двух прайсах студии указаны разные цены. Уточните стоимость при записи.", "3 часа"),
               ("Интерьерная PRO", "9 000", "Индивидуальный мастер-класс на условиях формата L. Занятие проходит в будний день.", ""),
           )),
    Format("candles", "Ароматические свечи", "candles", 13,
           "Красная десертная свеча с ягодным декором в прозрачной баночке",
           "Сделайте ароматическую свечу в баночке. Для десертной свечи можно выбрать лаконичный декор или любые украшения.",
           "1 600", (20,), (
               ("Свечи M", "2 000", "Одна аромасвеча в баночке, любые украшения.", "1,5 часа"),
               ("Десертные свечи S", "1 600", "Одна аромасвеча в баночке, минимум украшений.", "1,5 часа"),
               ("Десертные свечи M", "2 300", "Одна аромасвеча в баночке, любые украшения.", "2 часа"),
           )),
    Format("acrylic", "Живопись акрилом", "painting", 4,
           "Иллюстрация с мандаринами на столике рядом со свечами в студии",
           "Напишите картину акрилом на холсте 30 × 40. В формате L вы можете выбрать любой сюжет для своей работы.",
           "2 000", (21,), (
               ("Акрил M", "2 000", "Холст на картоне 30 × 40, более сложный сюжет.", "2 часа"),
               ("Акрил L", "2 500", "Холст на подрамнике 30 × 40, любой сюжет.", "3 часа"),
           )),
    Format("intuitive-painting", "Правополушарное рисование", "painting", 3,
           "Картина с луной и белыми точками на синем фоне в студии",
           "Для картины можно выбрать прямоугольный или квадратный холст. В будни студия также проводит индивидуальные занятия.",
           "2 000", (26,), (
               ("Правополушарие M", "2 000", "Холст 30 × 40 на картоне.", "1,5 часа"),
               ("Правополушарие L", "2 500", "Холст 30 × 40 или 40 × 40 на подрамнике.", "2 часа"),
               ("Правополушарие PRO", "9 000", "Индивидуальный мастер-класс на условиях формата L. Занятие проходит в будний день.", ""),
           )),
    Format("art-events", "Арт-вечеринки", "events", 7,
           "Мастерская с общим столом и праздничными украшениями",
           "Студия принимает компании друзей, пары и детские группы. Для вечеринки, девичника и детского праздника мастерскую закрывают для вашей компании.",
           "2 700", (22,), (
               ("Арт-вечеринка", "3 000", "Компания от 6 человек. Закрытая студия.", "3 часа"),
               ("Свидание", "8 500", "Индивидуальный мастер-класс для пары со свечами и вином.", ""),
               ("Девичник", "2 800", "Компания от 8 человек. Закрытая студия.", "2 часа"),
               ("Детский праздник", "2 700", "Компания до 6 детей. Закрытая студия.", "2 часа"),
           )),
)

CATEGORIES = {"all":"Все форматы", "painting":"Живопись", "candles":"Свечи", "events":"Арт-вечеринки"}

# Media are examples from the supplied studio collection, not guaranteed outcomes.
ITEMS = {
    "interior": (("m", 23), ("l", 25), ("pro", 3)),
    "candles": (("m", 6), ("dessert-s", 13), ("dessert-m", 15)),
    "acrylic": (("m", 4), ("l", 25)),
    "intuitive-painting": (("m", 3), ("l", 4), ("pro", 5)),
    "art-events": (("party", 7), ("date", 9), ("bachelorette", 5), ("kids", 8)),
}

def _view(fmt, photo_id, prefix):
    return photo_for(MEDIA[photo_id], context='room' if fmt.category == 'events' else 'work', prefix=prefix)


def _items(fmt):
    for (slug, cover), (title, price, desc, duration) in zip(ITEMS[fmt.slug],fmt.offers,strict=True):
        yield slug, cover, title, price, desc, duration


def _directory():
    groups = []
    for f in FORMATS:
        rows = "".join(f'<li><a href="{f.slug}/{slug}/index.html"><span>{title}</span><strong>{price}</strong></a></li>'
                       for slug, _, title, price, _, _ in _items(f))
        groups.append(f'<section class="dc-directory-group"><h3>{f.title}</h3><ul>{rows}</ul></section>')
    return f'''<section id="products" class="dc-directory dc-container" aria-labelledby="products-title">
<p class="dc-eyebrow">Прайс студии</p><h2 id="products-title">Все мастер-классы</h2>
<div class="dc-directory-grid">{''.join(groups)}</div></section>'''


def _section(index=False):
    root = "../" if index else ""
    catalog = "" if index else "catalog/"
    filters = "".join(
        f'<button type="button" class="dc-filter" data-filter="{key}" aria-pressed="{str(key=="all").lower()}">{name}</button>'
        for key,name in CATEGORIES.items())
    cards = []
    for f in FORMATS:
        href = f'{catalog}{f.slug}/index.html'
        cards.append(f'''<article class="dc-card" data-category="{f.category}">
<a href="{href}" class="dc-card-link">
<div class="dc-card-media">{_view(f, f.cover, root).img()}</div>
<div class="dc-card-foot"><div class="dc-card-category">{CATEGORIES[f.category]}</div><h3>{f.title}</h3>
<span class="dc-price">от {f.minimum}</span><span class="dc-card-detail">Подробнее</span></div></a></article>''')
    heading = "h1" if index else "h2"
    action = ('<a class="dc-index-action" href="#products">Все мастер-классы и цены</a>' if index else
              '<a class="dc-index-action" href="catalog/index.html#products">Полный каталог и цены</a>')
    return f'''<section data-catalog id="formats" class="dc-section"><span id="catalog"></span><div class="dc-container">
<div class="dc-intro"><div><p class="dc-eyebrow">Мастер-классы</p><{heading}>Выберите формат</{heading}></div>
<p class="dc-intro-note">Живопись, ароматические свечи и творческие встречи в мастерской.</p></div>
<div class="dc-filters" aria-label="Фильтр мастер-классов" role="group">{filters}</div>
<div class="dc-grid">{''.join(cards)}</div>{action}</div></section>'''


def home_section():
    return _section()


def detail(f):
    view = _view(f, f.cover, '../../')
    cover = view.link(f'Открыть оригинал фотографии «{f.title}»', 'dc-detail-media', eager=True) if view.cutout else f'<div class="dc-detail-media">{view.img(eager=True)}</div>'
    rows = []
    for slug, _, title, price, description, duration in _items(f):
        meta = f'<span class="dc-duration">{duration}</span>' if duration else ''
        rows.append(f'''<li class="dc-offer"><a class="dc-offer-link" href="{slug}/index.html"><div class="dc-offer-title"><h3>{title}</h3><span>{price}</span></div>
<p>{description}</p>{meta}<span class="dc-view">Подробнее о занятии</span></a></li>''')
    boards = "".join(
        f'<a href="../../media/{i:02}.webp"><img loading="lazy" decoding="async" src="../../media/{i:02}.webp" alt="Прайс студии — {f.title}, лист {n+1}"></a>'
        for n,i in enumerate(f.boards))
    return f'''<section class="dc-detail dc-container">
<nav class="dc-crumbs" aria-label="Навигация по каталогу"><a href="../../index.html">Главная</a>
<span aria-hidden="true">/</span><a href="../index.html">Мастер-классы</a></nav>
<div class="dc-detail-grid">{cover}
<div class="dc-detail-copy"><p class="dc-eyebrow">{CATEGORIES[f.category]}</p><h1>{f.title}</h1>
<p class="dc-summary">{f.intro}</p><p class="dc-detail-from">от {f.minimum}</p>
<button type="button" class="dc-cta" data-inquiry="{escape(f.title)}">Записаться в студию</button></div></div>
<div class="dc-offer-group"><div><p class="dc-eyebrow">Прайс студии</p><h2>Варианты участия</h2></div>
<ul class="dc-offers">{''.join(rows)}</ul></div>
<details class="dc-price-board"><summary>Посмотреть оригинальный прайс</summary><div>{boards}</div></details>
<a class="dc-back" href="../index.html">Все мастер-классы</a></section>'''


def product(f, item):
    slug, photo, title, price, desc, duration = item
    title = escape(title)
    view = _view(f, photo, '../../../')
    cover = view.link(f'Открыть оригинал фотографии «{item[2]}»', 'dc-detail-media', eager=True, show_label=True)
    duration_markup = f'<p class="dc-product-duration">{duration}</p>' if duration else ''
    boards = "".join(
        f'<figure><a href="../../../media/{i:02}.webp" data-lightbox><img loading="lazy" decoding="async" src="../../../media/{i:02}.webp" alt="{escape(MEDIA[i]["alt"])}"></a></figure>'
        for i in f.boards)
    siblings = "".join(
        f'<li><a href="../{other}/index.html"><span>{name}</span><strong>{cost}</strong></a></li>'
        for other, _, name, cost, _, _ in _items(f) if other != slug)
    return f'''<article class="dc-detail dc-container dc-product">
<nav class="dc-crumbs" aria-label="Навигация по каталогу"><a href="../../index.html#products">Каталог</a>
<span aria-hidden="true">/</span><a href="../index.html">{f.title}</a></nav>
<div class="dc-detail-grid"><figure class="dc-product-figure" data-gallery>{cover}<figcaption>Из коллекции студии</figcaption></figure>
<div class="dc-detail-copy"><p class="dc-eyebrow">{f.title}</p><h1>{title}</h1>
{duration_markup}<p class="dc-summary">{escape(desc)}</p>
<p class="dc-product-price"><span>Стоимость по прайсу</span>{price}</p>
<button type="button" class="dc-cta" data-inquiry="{title}">Уточнить дату и записаться</button></div></div>
<div class="dc-product-notes"><section><p class="dc-eyebrow">Делюкс Арт</p><h2>Прайс студии</h2>
<div class="dc-product-boards" data-gallery>{boards}</div></section>
<section class="dc-directory-group"><p class="dc-eyebrow">В этом направлении</p><h2>Другие занятия</h2><ul>{siblings}</ul>
<a class="dc-back" href="../../index.html#products">Полный каталог</a></section></div></article>'''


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
"""


def build(out: Path):
    from delux_common import shell
    out = Path(out)
    build_assets(out)
    dest = out / "catalog"
    dest.mkdir(parents=True, exist_ok=True)
    (out/"catalog.css").write_text(CSS,encoding="utf-8")
    (dest/"index.html").write_text(shell("Мастер-классы",_section(index=True)+_directory(),depth=1,section="catalog"),encoding="utf-8")
    for f in FORMATS:
        folder = dest/f.slug
        folder.mkdir(exist_ok=True)
        (folder/"index.html").write_text(shell(f.title,detail(f),depth=2,section="catalog"),encoding="utf-8")
        for item in _items(f):
            page = folder/item[0]
            page.mkdir(exist_ok=True)
            (page/"index.html").write_text(shell(item[2],product(f,item),depth=3,section="catalog"),encoding="utf-8")
