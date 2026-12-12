"""Page-scoped JSON-LD using the same public studio facts and prices as the site."""
from collections.abc import Mapping
from functools import lru_cache
import re
from urllib.parse import urljoin

from delux_channels import facts, urls


SECTIONS = {
    'catalog': 'Мастер-классы', 'gallery': 'Галерея', 'studio': 'О студии',
    'kamila': 'Об основательнице', 'links': 'Сайт и соцсети студии', 'blog': 'Блог мастерской', 'contacts': 'Контакты',
}


@lru_cache(maxsize=1)
def _content():
    # Templates import the common page shell, so load their records after initialization.
    from delux_catalog import FORMATS, ITEMS
    from delux_blog import STORIES
    from delux_video import SLUG, TITLE, SUMMARY

    categories = {fmt.slug: fmt.title for fmt in FORMATS}
    workshops = {
        (fmt.slug, item_slug): (title, displayed_price, description)
        for fmt in FORMATS
        for (item_slug, _), (title, displayed_price, description, _) in
        zip(ITEMS[fmt.slug], fmt.offers, strict=True)
    }
    articles = {s.slug: (s.title, s.section, s.summary, f'media/{s.img:02}.webp') for s in STORIES}
    articles[SLUG] = (TITLE, 'Дневник открытия', SUMMARY, 'media/blog-video/poster.webp')
    return categories, workshops, articles


def _ref(url):
    return {'@id': url}


def _value(meta, name):
    return meta.get(name) if isinstance(meta, Mapping) else getattr(meta, name, None)

def _catalog_offers(canonical, workshops, business_id):
    from delux_catalog import FLUID_SURCHARGE, TECHNIQUE_RATES, technique_booking_name

    offers = []
    for (category, slug), (title, amount, _) in workshops.items():
        url = urljoin(canonical, f'{category}/{slug}/')
        offers.append({'@type': 'Offer', '@id': url + '#offer', 'url': url, 'name': title,
                       'price': ''.join(amount.split()), 'priceCurrency': 'RUB',
                       'itemOffered': _ref(url + '#service'), 'seller': _ref(business_id)})
    for key, rates in TECHNIQUE_RATES.items():
        for size, amount in rates:
            url = canonical + f'#technique-{key}-{size.lower()}'
            offer = {'@type': 'Offer', 'url': url, 'name': technique_booking_name(key, size),
                     'price': ''.join(str(amount).split()), 'priceCurrency': 'RUB',
                     'seller': _ref(business_id)}
            if key == 'fluid':
                offer['description'] = FLUID_SURCHARGE
            offers.append(offer)
    return {'@type': 'OfferCatalog', '@id': canonical + '#offers',
            'name': 'Мастер-классы', 'numberOfItems': len(offers), 'itemListElement': offers}


def schema(route, canonical, meta, origin):
    """Return one graph per document. The origin may include a hosting base path."""
    home = origin.rstrip('/') + '/'
    if canonical.endswith('/index.html'):
        canonical = canonical[:-len('index.html')]
    route = str(route).strip('/')
    path = route.split('/') if route else []
    if path and path[-1] == 'index.html':
        path.pop()
    categories, workshops, articles = _content()
    section = path[0] if path else ''
    workshop = workshops.get(tuple(path[1:])) if section == 'catalog' else None
    category_name = categories.get(path[1]) if section == 'catalog' and len(path) >= 2 else None
    article = articles.get(path[1]) if section == 'blog' and len(path) == 2 else None

    name = facts['studio']
    supplied = facts['studio_supplied']
    address = facts['instagram']['street_address']
    website_id, business_id = home + '#website', home + '#business'
    founder_url = urljoin(home, 'kamila/')
    founder_id = founder_url + '#person'
    page_id = canonical + '#webpage'
    title = _value(meta, 'title') or (article[0] if article else None) or (
        workshop[0] if workshop else category_name) or SECTIONS.get(section, name)
    description = _value(meta, 'description')
    website = {
        '@type': 'WebSite', '@id': website_id, 'url': home, 'name': name,
        'alternateName': 'Делюкс Арт', 'inLanguage': 'ru', 'publisher': _ref(business_id),
    }
    business = {
        '@type': 'LocalBusiness', '@id': business_id, 'name': name, 'alternateName': 'Делюкс Арт',
        'url': home, 'image': urljoin(home, 'media/05.webp'), 'founder': _ref(founder_id),
        'telephone': re.sub(r'[^+0-9]', '', supplied['phone_display']),
        'address': {'@type': 'PostalAddress', 'streetAddress': f"{address['street']}, {address['building']}",
                    'addressLocality': address['city'], 'addressCountry': 'RU'},
        'sameAs': [urls['ig-profile'], urls['tg-contact']],
    }
    founder = {
        '@type': 'Person', '@id': founder_id, 'name': supplied['founder_owner'],
        'url': founder_url, 'image': urljoin(home, 'media/founder.webp'),
        'jobTitle': 'Основательница Delux Art Studio',
    }
    page = {
        '@type': 'WebPage', '@id': page_id, 'url': canonical, 'name': title,
        'inLanguage': 'ru', 'isPartOf': _ref(website_id), 'publisher': _ref(business_id),
    }
    if description:
        page['description'] = description
    if _value(meta, 'image'):
        page['image'] = urljoin(home, str(_value(meta, 'image')))
    graph = [website, business, founder, page]
    if not path or path == ['studio'] or path == ['contacts']:
        page['mainEntity'] = _ref(business_id)
    elif path in (['kamila'], ['links']):
        page['mainEntity'] = _ref(founder_id)
        if path == ['links']:
            founder['telephone'] = re.sub(r'[^+0-9]', '', supplied['founder_phone_display'])
    elif path == ['catalog']:
        catalog = _catalog_offers(canonical, workshops, business_id)
        page['mainEntity'] = _ref(catalog['@id'])
        graph.append(catalog)

    if path:
        labels = [('Главная', home)]
        if len(path) > 1:
            labels.append((SECTIONS.get(section, section), urljoin(home, f'{section}/')))
        if workshop:
            labels.append((category_name, urljoin(home, f'catalog/{path[1]}/')))
        current_label = workshop[0] if workshop else article[0] if article else category_name
        if not current_label:
            current_label = 'Студия в соцсетях' if path == ['blog','istochniki'] else SECTIONS.get(section, title)
        labels.append((current_label, canonical))
        breadcrumb_id = canonical + '#breadcrumbs'
        page['breadcrumb'] = _ref(breadcrumb_id)
        graph.append({'@type': 'BreadcrumbList', '@id': breadcrumb_id, 'itemListElement': [
            {'@type': 'ListItem', 'position': n, 'name': label, 'item': url}
            for n, (label, url) in enumerate(labels, 1)
        ]})

    if workshop:
        item_title, displayed_price, details = workshop
        service_id = canonical + '#service'
        service = {'@type': 'Service', '@id': service_id, 'url': canonical, 'name': item_title,
                   'serviceType': category_name, 'description': details, 'provider': _ref(business_id),
                   'areaServed': address['city'], 'mainEntityOfPage': _ref(page_id)}
        page['mainEntity'] = _ref(service_id)
        graph.append(service)
        # A conflicting pair of source prices is never interpreted as an offer or price range.
        digits = ''.join(displayed_price.split())
        if re.fullmatch(r'[0-9]+', digits):
            offer_id = canonical + '#offer'
            service['offers'] = _ref(offer_id)
            graph.append({'@type': 'Offer', '@id': offer_id, 'url': canonical, 'name': item_title,
                          'price': digits, 'priceCurrency': 'RUB', 'seller': _ref(business_id),
                          'itemOffered': _ref(service_id)})
    elif article:
        headline, topic, summary, image = article
        article_id = canonical + '#article'
        page['mainEntity'] = _ref(article_id)
        # The diary's WhatsApp filename dates a file, not its first publication.
        graph.append({'@type': 'BlogPosting', '@id': article_id, 'url': canonical, 'headline': headline,
                      'articleSection': topic, 'description': summary, 'inLanguage': 'ru',
                      'image': urljoin(home, image), 'mainEntityOfPage': _ref(page_id),
                      'publisher': _ref(business_id)})
    return {'@context': 'https://schema.org', '@graph': graph}
