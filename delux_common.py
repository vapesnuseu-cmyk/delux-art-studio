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
    booking = '#booking' if section == 'contacts' or (section == 'catalog' and depth == 3) else p+'contacts/index.html#booking'
    def navlink(slug,label):
        state = (' aria-current="page"' if depth==1 else ' aria-current="location"') if section==slug else ''
        return f'<a href="{p}{slug}/index.html"{state}>{label}</a>'
    links=''.join(navlink(slug,label) for slug,label in SECTIONS)
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f7f1e7"><title>{escape(title)} · Delux Art Studio</title><link rel="icon" href="{p}mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{p}style.css"><link rel="stylesheet" href="{p}catalog.css"><link rel="stylesheet" href="{p}blog.css"><link rel="stylesheet" href="{p}ui.css"><link rel="stylesheet" href="{p}glass.css"><link rel="stylesheet" href="{p}works.css"><link rel="stylesheet" href="{p}home.css"><script defer src="{p}ui.js"></script></head>
<body><a class="skip" href="#content">К содержанию</a><header class="masthead"><div class="mast-inner container"><a class="wordmark" href="{home}" aria-label="Delux Art Studio — главная">{wordmark()}</a>
<nav id="main-nav" aria-label="Основное меню">{links}</nav>
<a class="header-phone" href="tel:+79994779993" aria-label="Позвонить в студию">+7 999 477-99-93</a><a class="book" href="{booking}">Записаться</a><button type="button" class="menu-button" data-menu aria-label="Меню" aria-controls="main-nav" aria-expanded="false"><svg width="23" height="19" viewBox="0 0 23 19" fill="none" aria-hidden="true"><path d="M1 4h21M1 10h21M1 16h21" stroke="currentColor"/></svg></button></div></header>
<main id="content">{inner}</main>
<footer class="studio-footer" id="site-footer"><div class="container studio-footer-inner"><a class="wordmark" href="{home}" aria-label="Delux Art Studio — главная">{wordmark()}</a>
<a href="{p}catalog/index.html#products">Мастер-классы и цены</a><a href="{p}contacts/index.html">Контакты</a></div></footer></body></html>'''
