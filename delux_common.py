from html import escape

MARK = '''<svg class="rosette" width="36" height="36" viewBox="0 0 48 48" fill="none" aria-hidden="true"><g stroke="currentColor" stroke-width="1.25"><path d="M24 2c2.8 12.8 8.6 18.3 22 22-13.4 3.7-19.2 9.2-22 22C20.8 33.2 15.4 27.5 2 24 15.5 20.6 21.4 14.5 24 2Z"/><path d="M24 8c0 11.6-2 15.8-11 24 7.7-6.5 14.3-7.7 24-7.9-10-2.7-11-6.6-13-16.1Z"/><circle cx="24" cy="24" r="13"/></g></svg>'''

def wordmark():
    return MARK+'<span class="logotype">DELUX ART<small>STUDIO · МОСКВА</small></span>'

def shell(title, inner, depth=0):
    p='../'*depth
    home=p+'index.html'
    anchor=home if depth else ''
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#f7f1e7"><meta name="description" content="Делюкс Арт — творческая студия в Москве. Интерьерная живопись, ароматические свечи и арт-вечеринки."><title>{escape(title)} · Delux Art Studio</title><link rel="icon" href="{p}mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{p}style.css"><link rel="stylesheet" href="{p}catalog.css"><link rel="stylesheet" href="{p}ui.css"><script defer src="{p}ui.js"></script></head>
<body><a class="skip" href="#content">К содержанию</a><header class="masthead"><div class="mast-inner container"><a class="wordmark" href="{home}" aria-label="Delux Art Studio — главная">{wordmark()}</a>
<nav id="main-nav" aria-label="Основное меню"><a href="{anchor}#formats">Мастер-классы</a><a href="{anchor}#gallery">Галерея</a><a href="{anchor}#studio">О студии</a><a href="{anchor}#contacts">Контакты</a></nav>
<a class="header-phone" href="tel:+79994779993" aria-label="Позвонить в студию">+7 999 477-99-93</a><button type="button" class="book" data-inquiry>Записаться</button><button type="button" class="menu-button" data-menu aria-label="Меню" aria-controls="main-nav" aria-expanded="false"><svg width="23" height="19" viewBox="0 0 23 19" fill="none" aria-hidden="true"><path d="M1 4h21M1 10h21M1 16h21" stroke="currentColor"/></svg></button></div></header>
<main id="content">{inner}</main>
<footer id="contacts"><div class="container footgrid"><div><div class="eyebrow footlabel">КОНТАКТЫ · МОСКВА</div><h2>До встречи <i>в студии</i></h2></div><div class="footcontact"><p>Камила Рамазанова<br><span class="founder-role">Основательница и владелица Delux Art Studio</span></p><a class="contact-number" href="tel:+79994779993">+7 999 477-99-93</a><a class="social" href="https://www.instagram.com/delux_art_studio/" target="_blank" rel="noopener noreferrer">@delux_art_studio</a></div></div><div class="container footbase"><a class="wordmark" href="{home}">{wordmark()}</a><div class="brand-files"><a href="{p}brandbook/index.html">Брендбук</a><a href="{p}brandbook/Delux-Art-Studio-SVG-Kit.zip" download>Скачать SVG-комплект</a></div><span>Частная версия для просмотра</span></div></footer></body></html>'''
