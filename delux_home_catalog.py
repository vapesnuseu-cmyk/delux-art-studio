"""Homepage summaries of the studio catalog, using the same records as the detail pages."""

from html import escape
from delux_catalog import FORMATS, ITEMS, format_price


def overview():
    groups = []
    for fmt in FORMATS:
        group = f'catalog/{fmt.slug}/'
        offers = []
        for (slug, _photo), (name, price, description, duration) in zip(
                ITEMS[fmt.slug], fmt.offers, strict=True):
            route = escape(f'{group}{slug}/index.html', quote=True)
            item_id = escape(f'home-offer-{fmt.slug}-{slug}', quote=True)
            time = (f'<span class="home-offer-time">{escape(duration)}</span>'
                    if duration else '')
            offers.append(f'''<article class="home-offer" data-home-page="{route}" aria-labelledby="{item_id}">
<h4 id="{item_id}"><a href="{route}">{escape(name)} <span aria-hidden="true">↗</span></a></h4>
<p>{escape(description)}</p>
<div class="home-offer-meta"><span class="home-offer-price"><span class="home-visually-hidden">Стоимость по прайсу </span>{escape(format_price(price))}</span>{time}</div></article>''')

        route = escape(group + 'index.html', quote=True)
        heading = escape(f'home-offers-{fmt.slug}', quote=True)
        groups.append(f'''<section class="home-offer-group" data-home-page="{route}" aria-labelledby="{heading}">
<div class="home-offer-intro"><h3 id="{heading}"><a href="{route}">{escape(fmt.title)} <span aria-hidden="true">↗</span></a></h3>
<p>{escape(fmt.intro)}</p><p class="home-offer-minimum">Занятия от {escape(format_price(fmt.minimum))}</p></div><div class="home-offer-list">{''.join(offers)}</div></section>''')
    return f'''<section class="home-price-guide" id="home-prices" aria-labelledby="home-prices-heading">
<div class="dc-container"><header class="home-price-heading"><p class="dc-eyebrow">Прайс мастерской</p>
<h2 id="home-prices-heading">Занятия и цены</h2><p>Выберите занятие по материалам, длительности и стоимости.</p></header>
{''.join(groups)}<a class="textlink" href="catalog/index.html#techniques">Техники и занятия по запросу</a></div></section>'''


CSS = """
.home-price-guide{background:#f8f3ec;color:var(--ink);padding-block:clamp(38px,5vw,76px)}
.home-price-heading{margin:0 0 clamp(22px,3vw,40px)}
.home-price-heading h2{margin:5px 0 10px;font:500 clamp(38px,5vw,67px)/1.02 var(--serif);letter-spacing:-.04em}
.home-price-heading>p:last-child,.home-offer-intro p,.home-offer>p{margin:0;color:var(--muted);line-height:1.55}
.home-offer-group{display:grid;grid-template-columns:minmax(0,.71fr) minmax(0,1.9fr);gap:clamp(18px,4vw,70px);border-top:1px solid var(--line);padding-block:clamp(25px,3vw,44px)}
.home-offer-group:last-child{padding-bottom:0}
.home-offer-intro h3{margin:0 0 12px;font:500 clamp(27px,2.4vw,38px)/1.06 var(--serif);letter-spacing:-.025em}
.home-offer-intro p,.home-offer>p{font-size:.94rem}
.home-offer-intro .home-offer-minimum{margin-top:9px;font-weight:600;color:var(--ink)}
.home-offer-intro h3 a,.home-offer h4 a{color:inherit;text-decoration:underline;text-underline-offset:.18em;text-decoration-color:#b29883;text-decoration-thickness:1px}
.home-offer-intro h3 a:hover,.home-offer h4 a:hover{text-decoration-color:currentColor}
.home-offer-intro a:focus-visible,.home-offer a:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.home-offer-intro a span,.home-offer h4 a span{display:inline-block;font:400 .64em/1 system-ui,sans-serif;color:var(--gold)}
.home-offer-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px clamp(20px,3vw,44px)}
.home-offer{display:flex;flex-direction:column;align-items:flex-start;min-width:0}
.home-offer h4{margin:0 0 8px;font:500 clamp(23px,1.8vw,30px)/1.13 var(--serif);letter-spacing:-.02em}
.home-offer-meta{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 12px;padding-top:8px;line-height:1.4}
.home-offer-price{font-weight:600;font-variant-numeric:tabular-nums}
.home-offer-time{border-left:1px solid #cdbfae;padding-left:12px;color:var(--muted);font-size:.86rem}
.home-visually-hidden{position:absolute;height:1px;width:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media(max-width:780px){.home-offer-group{grid-template-columns:minmax(0,1fr);gap:20px}.home-offer-intro p{max-width:60ch}}
@media(max-width:510px){.home-offer-list{grid-template-columns:minmax(0,1fr);gap:0}.home-offer{padding:14px 0;border-top:1px solid var(--line)}.home-offer:last-child{padding-bottom:0}}
"""
