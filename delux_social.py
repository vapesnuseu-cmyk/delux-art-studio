"""Render the studio's archived Instagram video links for the journal."""
from html import escape
import json
from pathlib import Path
import shutil

from delux_common import shell

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'social-source'


def guide(data, local=False):
    items = []
    for row in data['instagram']['reels']:
        label = row['public_title'] or row['verified_topic'] or f"Видео {row['grid_order']}"
        items.append(f'<li><a href="{escape(row["permalink"], quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)} <span aria-hidden="true">↗</span></a></li>')
    crumb = '' if local else '<nav class="journal-crumb" aria-label="Хлебные крошки"><a href="../../index.html">Главная</a> / <a href="../index.html">Блог</a></nav>'
    return f'''<article class="container journal journal-reels">{crumb}<header class="journal-mast"><h1>Ролики студии в Instagram</h1>
      <p class="journal-lede">Десять публикаций из архива студии. Первая посвящена открытию мастерской.</p></header>
      <ul class="reel-links">{''.join(items)}</ul></article>'''


def build(out):
    source = SOURCE / 'facts.json'
    data = json.loads(source.read_text('utf-8-sig'))
    assert len({row['permalink'] for row in data['instagram']['reels']}) == 10
    local = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ролики студии в Instagram</title></head><body><main>{guide(data, local=True)}</main></body></html>'''
    (SOURCE/'index.html').write_text(local, encoding='utf-8')
    destination = Path(out)/'blog'/'istochniki'
    destination.mkdir(parents=True, exist_ok=True)
    (destination/'index.html').write_text(shell('Ролики студии в Instagram', guide(data), depth=2, section='blog'), encoding='utf-8')
    shutil.copyfile(source, destination/'facts.json')
