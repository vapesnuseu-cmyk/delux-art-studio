"""Public social links supplied by the studio, with verified availability."""
from html import escape
from pathlib import Path
import json
from urllib.parse import urlencode

facts=json.loads((Path(__file__).parent/'social-source/facts.json').read_text('utf-8-sig'))
urls={s['id']:s['url'] for s in facts['sources']}
channels=(('Instagram','ig-profile','Работы и Reels'),('Telegram','tg-contact','Написать студии'),
          ('VK','vk-path','Профиль не подтверждён'),('MAX','max-path','Страница не найдена при проверке'))

def telegram_booking_url(workshop='', lang='ru'):
    if not workshop:
        return urls['tg-contact']
    if lang == 'en':
        draft = f'Hello! I’m interested in {workshop}. Could you confirm the price and available dates?'
    else:
        draft = f'Здравствуйте! Меня интересует занятие «{workshop}». Подскажите, пожалуйста, стоимость и свободные даты.'
    return urls['tg-contact'] + '?' + urlencode({'text': draft})

def booking_actions(workshop=''):
    draft = escape(telegram_booking_url(workshop), quote=True)
    name = escape(workshop, quote=True)
    return f'''<div class="mobile-book-actions"><a class="dc-cta telegram-book" href="{draft}" data-booking-workshop="{name}" data-platform="Telegram">Записаться в Telegram</a>
    <a class="call-studio" href="tel:+79994779993" aria-label="Позвонить в студию">Позвонить</a></div>'''

def links(compact=False, exclude=()):
    cards=[]
    for label,key,note in channels:
        if label in exclude:
            continue
        cards.append(f'''<a href="{escape(urls[key],quote=True)}" target="_blank" rel="noopener noreferrer" data-platform="{label}" aria-label="{label} · {note}"><strong>{label} <span aria-hidden="true">↗</span></strong><small>{note}</small></a>''')
    return '<div class="studio-channels '+('compact-channels' if compact else 'full-channels')+'">' + ''.join(cards)+'</div>'
