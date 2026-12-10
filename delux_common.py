from html import escape
from delux_channels import links as social_links

def wordmark():
    return '<span class="logotype">DELUX ART<small>STUDIO · МОСКВА</small></span>'

SECTIONS = (
    ('catalog','Мастер-классы'),('gallery','Галерея'),('studio','О студии'),
    ('kamila','Об основательнице'),('blog','Блог'),('contacts','Контакты'),
)

def shell(title, inner, depth=0, section=None):
    p='../'*depth
    home=p+'index.html'
    def navlink(slug,label):
        state = (' aria-current="page"' if depth==1 else ' aria-current="location"') if section==slug else ''
        return f'<a href="{p}{slug}/index.html"{state}>{label}</a>'
    links=''.join(navlink(slug,label) for slug,label in SECTIONS)
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#f7f1e7"><meta name="description" content="Делюкс Арт — творческая студия в Москве. Интерьерная живопись, ароматические свечи и арт-вечеринки."><title>{escape(title)} · Delux Art Studio</title><link rel="icon" href="{p}mark.svg" type="image/svg+xml"><link rel="stylesheet" href="{p}style.css"><link rel="stylesheet" href="{p}catalog.css"><link rel="stylesheet" href="{p}blog.css"><link rel="stylesheet" href="{p}ui.css"><link rel="stylesheet" href="{p}glass.css"><link rel="stylesheet" href="{p}works.css"><link rel="stylesheet" href="{p}home.css"><script defer src="{p}ui.js"></script></head>
<body><a class="skip" href="#content">К содержанию</a><header class="masthead"><div class="mast-inner container"><a class="wordmark" href="{home}" aria-label="Delux Art Studio — главная">{wordmark()}</a>
<nav id="main-nav" aria-label="Основное меню">{links}</nav>
<a class="header-phone" href="tel:+79994779993" aria-label="Позвонить в студию">+7 999 477-99-93</a><button type="button" class="book" data-inquiry>Записаться</button><button type="button" class="menu-button" data-menu aria-label="Меню" aria-controls="main-nav" aria-expanded="false"><svg width="23" height="19" viewBox="0 0 23 19" fill="none" aria-hidden="true"><path d="M1 4h21M1 10h21M1 16h21" stroke="currentColor"/></svg></button></div></header>
<main id="content">{inner}</main>
<footer id="{'site-footer' if depth==0 else 'contacts'}"><div class="container footgrid"><div><div class="eyebrow footlabel">КОНТАКТЫ · МОСКВА</div><h2>До встречи <i>в студии</i></h2></div><div class="footcontact"><p>Камила Рамазанова<br><span class="founder-role">Основательница и владелица Delux Art Studio</span></p><a class="contact-number" href="tel:+79994779993">+7 999 477-99-93</a>{social_links(compact=True)}</div></div><nav class="container footnav" aria-label="Разделы сайта"><a href="{home}">Главная</a>{links}</nav><div class="container footbase"><a class="wordmark" href="{home}">{wordmark()}</a><div class="brand-files"><a href="{p}brandbook/index.html">Брендбук</a><a href="{p}brandbook/Delux-Art-Studio-SVG-Kit.zip" download>Скачать SVG-комплект</a></div><span>Delux Art Studio · Москва</span></div></footer></body></html>'''
