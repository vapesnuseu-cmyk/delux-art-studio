"""Public social links supplied by the studio, with verified availability."""
from html import escape
from pathlib import Path
import json

facts=json.loads((Path(__file__).parent/'social-source/facts.json').read_text('utf-8-sig'))
urls={s['id']:s['url'] for s in facts['sources']}
channels=(('Instagram','ig-profile','Работы и Reels'),('Telegram','tg-contact','Написать студии'),
          ('VK','vk-path','Профиль не подтверждён'),('MAX','max-path','Страница не найдена при проверке'))

def links(compact=False):
    cards=[]
    for label,key,note in channels:
        cards.append(f'''<a href="{escape(urls[key],quote=True)}" target="_blank" rel="noopener noreferrer" data-platform="{label}" aria-label="{label} · {note}"><strong>{label} <span aria-hidden="true">↗</span></strong><small>{note}</small></a>''')
    return '<div class="studio-channels '+('compact-channels' if compact else 'full-channels')+'">' + ''.join(cards)+'</div>'
