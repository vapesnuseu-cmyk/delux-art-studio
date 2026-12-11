from html import escape

def wordmark():
    return '<span class="logotype">DELUX ART<small>STUDIO · МОСКВА</small></span>'

SECTIONS = (
    ('catalog','Мастер-классы'),('gallery','Галерея'),('studio','О студии'),
    ('kamila','Об основательнице'),('blog','Блог'),('contacts','Контакты'),
)

def shell(title, inner, depth=0, section=None):
    p='../'*depth
    home=p+'index.html'
    catalog_style = {1:'collection',2:'categories',3:'product'}.get(depth) if section=='catalog' else None
    page_style = f'<link rel="stylesheet" href="{p}{catalog_style}.css">' if catalog_style else ''
    booking = '#booking' if section == 'contacts' or (section == 'catalog' and depth == 3) else p+'contacts/index.html#booking'
    def navlink(slug,label):
        state = (' aria-current="page"' if depth==1 else ' aria-current="location"') if section==slug else ''
        return f'<a href="{p}{slug}/index.html"{state}>{label}</a>'
    links=''.join(navlink(slug,label) for slug,label in SECTIONS)
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f7f1e7"><title>{escape(title)} · Delux Art Studio</title><link rel="icon" href="{p}mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{p}style.css"><link rel="stylesheet" href="{p}catalog.css"><link rel="stylesheet" href="{p}blog.css"><link rel="stylesheet" href="{p}ui.css"><link rel="stylesheet" href="{p}glass.css"><link rel="stylesheet" href="{p}works.css"><link rel="stylesheet" href="{p}home.css"><link rel="stylesheet" href="{p}editorial.css"><link rel="stylesheet" href="{p}navigation.css">{page_style}<script defer src="{p}ui.js"></script></head>
<body><a class="skip" href="#content">К содержанию</a><header class="masthead studio-mast"><div class="mast-inner container"><a class="wordmark" href="{home}" aria-label="Delux Art Studio — главная">{wordmark()}</a>
<nav id="main-nav" aria-label="Основное меню">{links}<a class="header-phone" href="tel:+79994779993" aria-label="Позвонить в студию" title="Позвонить в студию"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m8.7 3.8 1.5 3.5a1.6 1.6 0 0 1-.3 1.7L8.3 10.6a15 15 0 0 0 5.1 5.1l1.6-1.6a1.6 1.6 0 0 1 1.7-.3l3.5 1.5a1.6 1.6 0 0 1 .9 1.6l-.3 2.8a1.7 1.7 0 0 1-1.8 1.5C10.7 20.5 3.5 13.3 2.8 5a1.7 1.7 0 0 1 1.5-1.8l2.8-.3a1.6 1.6 0 0 1 1.6.9Z"/></svg><span>+7 999 477-99-93</span></a></nav>
<div class="mast-tools"><a class="book" href="{booking}">Записаться</a><button type="button" class="menu-button" data-menu aria-label="Меню" aria-controls="main-nav" aria-expanded="false"><svg width="23" height="22" viewBox="0 0 23 22" fill="none" aria-hidden="true"><g stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M2 7h19"/><path d="M2 15h19"/></g></svg></button></div></div></header>
<main id="content">{inner}</main>
<footer class="studio-footer" id="site-footer"><div class="container studio-footer-inner"><a class="wordmark" href="{home}" aria-label="Delux Art Studio — главная">{wordmark()}</a>
<a href="{p}catalog/index.html#products">Мастер-классы и цены</a><a href="{p}contacts/index.html">Контакты</a></div></footer></body></html>'''
