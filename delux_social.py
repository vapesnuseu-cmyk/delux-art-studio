"""Generate the studio's social-source guide from the dated, local evidence file."""
from datetime import date
from html import escape
import json
from pathlib import Path
import shutil

from delux_common import shell

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'social-source'
MONTHS=('января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря')

def dated(value):
    d=date.fromisoformat(value)
    return f'{d.day} {MONTHS[d.month-1]} {d.year}'

def external(url,label,cls=''):
    return f'<a class="{cls}" href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'

CSS='''
.src-guide{--sc-ink:#382d28;--sc-muted:#695b53;--sc-rule:#d8cab9;--sc-tint:#f5ece0;max-width:1010px;margin:0 auto;color:var(--sc-ink);padding-bottom:clamp(42px,6vw,85px)}
.src-guide .src-crumb{display:flex;flex-wrap:wrap;gap:.55rem;font-size:.87rem;color:var(--sc-muted);padding-top:25px}
.src-guide .src-crumb a,.src-guide .src-body a,.src-guide .src-links a{text-decoration:underline;text-underline-offset:.2em;color:inherit}
.src-guide .src-mast{padding:clamp(35px,5vw,68px) 0 30px}
.src-guide .src-kicker{font:600 .77rem/1.5 system-ui,sans-serif;letter-spacing:.13em;color:#775b4c;text-transform:uppercase}
.src-guide h1,.src-guide h2,.src-guide h3{font-family:var(--serif,Georgia,serif);font-weight:500;line-height:1.04;margin:0;letter-spacing:-.03em}
.src-guide h1{font-size:clamp(42px,6vw,78px);margin:14px 0 18px}.src-guide h2{font-size:clamp(26px,3.8vw,42px);margin:0 0 1rem}
.src-guide h3{font-size:clamp(22px,2.4vw,27px);margin:0 0 .45rem}.src-guide p{line-height:1.55;margin:.6rem 0 1rem}.src-intro{font-size:clamp(17px,2vw,21px);max-width:43rem;color:var(--sc-muted)}
.src-guide .src-section{border-top:1px solid var(--sc-rule);padding:clamp(23px,3.2vw,40px) 0}
.src-guide .src-split{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.3fr);gap:clamp(22px,4vw,62px)}
.src-guide .src-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.5rem;margin:16px 0;padding:17px 12px;border:1px solid var(--sc-rule);border-radius:15px;background:var(--sc-tint)}
.src-metrics div{display:flex;flex-direction:column;align-items:center;text-align:center}.src-metrics dt{font-size:clamp(.76rem,1.8vw,.9rem);color:var(--sc-muted);order:2}.src-metrics dd{margin:0;font:500 clamp(26px,4.3vw,40px)/1.1 var(--serif,Georgia,serif)}
.src-guide .src-links{display:flex;gap:.8rem 1.5rem;flex-wrap:wrap}
.src-guide .src-reels{columns:2;column-gap:2.2rem;padding-left:1.7rem;margin:1.2rem 0 0}
.src-guide .src-reels li{break-inside:avoid;padding:8px 0 10px 3px;border-top:1px solid var(--sc-rule);line-height:1.4}
.src-guide .src-reels small{display:block;color:var(--sc-muted);font-size:.84rem;margin-top:3px}
.src-guide .src-note{font-size:.94rem;color:var(--sc-muted)}.src-channels>div+div{margin-top:20px;padding-top:16px;border-top:1px solid var(--sc-rule)}
.src-guide a:focus-visible{outline:2px solid #884e30;outline-offset:3px}
@media(max-width:700px){.src-guide .src-split{grid-template-columns:minmax(0,1fr);gap:8px}.src-guide .src-reels{columns:1}.src-guide .src-mast{padding-bottom:22px}}
'''

def guide(data,local=False):
    ig=data['instagram'];obs={s['id']:s for s in data['sources']}; day=dated(data['checked_on']);supply=data['studio_supplied']
    if local:crumb=''
    else:crumb='<nav class="src-crumb" aria-label="Хлебные крошки"><a href="../../index.html">Главная</a><span aria-hidden="true">/</span><a href="../index.html">Блог</a><span aria-hidden="true">/</span><span aria-current="page">Соцсети студии</span></nav>'
    m=ig['snapshot_metrics']
    numbers=''.join(f'<div><dt>{label}</dt><dd>{m[k]}</dd></div>' for k,label in [('followers','подписчиков'),('following','подписки'),('posts','публикаций')])
    reels=[]
    for row in ig['reels']:
        label=row['public_title'] or f'Открыть Reel {row["id"]}'
        detail=[]
        if row['verified_topic']:
            detail.append(escape(row['verified_topic'])+' · '+dated(row['publication_date']))
        if row['displayed_preview_count'] is not None:
            detail.append('Число на превью — '+str(row['displayed_preview_count']))
        reels.append('<li>'+external(row['permalink'],label)+('<small>'+'. '.join(detail)+'</small>' if detail else '')+'</li>')
    more='' if local else '<a href="../../contacts/index.html">Контакты студии</a><a href="../../catalog/index.html">Мастер-классы и цены</a>'
    return f'''<article class="src-guide container">{crumb}<header class="src-mast"><p class="src-kicker">Блог мастерской · Проверено {day}</p><h1>Студия в соцсетях</h1>
    <p class="src-intro">Где посмотреть работы Delux Art Studio, найти прайс и написать в мастерскую. Здесь собраны ссылки и сведения, доступные при проверке {day} года.</p></header>
    <section class="src-section src-split"><div><p class="src-kicker">Профиль студии</p><h2>Instagram</h2><p class="src-links">{external(obs['ig-profile']['url'],ig['handle'])}</p></div>
    <div class="src-body"><h3>{escape(ig['display_name'])}</h3><p>{escape(ig['bio_summary'])}</p><p><strong>Адрес в профиле</strong><br>{escape(ig['street_address']['display'])}</p>
    <dl class="src-metrics" aria-label="Показатели на дату проверки">{numbers}</dl><p class="src-note">Количество подписчиков и публикаций может измениться.</p>
    <p>В разделе актуального есть подборка {external(obs['ig-price']['url'],'«'+obs['ig-price']['title']+'»')}. Текущую стоимость занятия лучше уточнить у студии.</p></div></section>
    <section class="src-section src-body"><p class="src-kicker">Публикации Instagram</p><h2>Десять ссылок на Reels</h2>
    <p>В {external(obs['ig-reels']['url'],'сетке профиля')} были видны десять ссылок. У первого превью было объявление об открытии студии. Числа рядом с остальными роликами приведены в том виде, в каком они отображались при проверке. Полные подписи и содержание видео не проверялись.</p>
    <ol class="src-reels">{''.join(reels)}</ol></section>
    <section class="src-section src-split"><div><p class="src-kicker">Другие площадки</p><h2>Telegram, VK и MAX</h2><p class="src-note">Студия указывает одинаковое имя аккаунта на этих площадках.</p></div>
    <div class="src-body src-channels"><div><h3>Telegram</h3><p>{external(obs['tg-contact']['url'],'Карточка Delux Art')} предлагает написать сообщение. Открытая ссылка на ленту переходила к этой карточке, список публикаций не отображался.</p></div>
    <div><h3>VK</h3><p>По {external(obs['vk-path']['url'],'адресу с именем студии')} показывалось служебное сообщение браузера. Подтвердить страницу и прочитать записи не удалось.</p></div>
    <div><h3>MAX</h3><p>При проверке {external(obs['max-path']['url'],'адрес с именем студии')} вернул ошибку 404. Публичный профиль по этой ссылке не подтверждён.</p></div></div></section>
    <section class="src-section src-split"><div><p class="src-kicker">Отдельный источник</p><h2>Сведения от студии</h2></div><div class="src-body">
    <p>Для сайта студия предоставила имя основательницы — {escape(supply['founder_owner'])} — и телефон <a href="tel:+79994779993">{escape(supply['phone_display'])}</a>. Каталог подготовлен по переданным карточкам с ценами.</p>
    <p>{escape(', '.join(supply['catalog_formats']))}.</p><div class="src-links">{more}<a href="facts.json" download>Скачать сведения в JSON</a></div></div></section></article>'''

def build(out):
    out=Path(out)
    f=SOURCE/'facts.json'
    data=json.loads(f.read_text('utf-8'))
    assert len({x['permalink'] for x in data['instagram']['reels']})==10
    standalone=f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Студия в соцсетях · Delux Art Studio</title><style>body{{margin:0;background:#faf5ec;color:#382d28;font:16px/1.55 system-ui,sans-serif}}main{{width:min(1010px,calc(100% - 40px));margin:auto}}{CSS}</style></head><body><main>{guide(data,local=True)}</main></body></html>'''
    (SOURCE/'index.html').write_text(standalone,encoding='utf-8')
    destination=out/'blog'/'istochniki'
    destination.mkdir(parents=True,exist_ok=True)
    full=shell('Студия в соцсетях',guide(data),depth=2,section='blog')
    (destination/'index.html').write_text(full.replace('</head>',f'<style>{CSS}</style></head>',1),encoding='utf-8')
    shutil.copyfile(f,destination/'facts.json')

if __name__=='__main__':
    build(ROOT/'dist')
