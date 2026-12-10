"""Publish the studio's reviewed short video diaries and their bilingual captions."""
from html import escape
from math import isfinite
from pathlib import Path
import json
import re
import shutil

from delux_common import shell

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'media-source' / 'diaries'
MEDIA = 'media/diaries/'
BASE_PAIRS = {
    'Хлебные крошки': 'Breadcrumb navigation', 'Главная': 'Home', 'Блог': 'Blog',
    'Видеодневник': 'Video diary', 'ВИДЕОДНЕВНИК МАСТЕРСКОЙ': 'STUDIO VIDEO DIARY',
    'Видео из мастерской': 'Studio video', 'Об этой записи': 'About this recording',
    'Из архива мастерской': 'From the studio archive',
    'Это архивная запись мастерской.': 'This recording comes from the studio archive.',
    'Скидка на заставке относилась к открытию студии.': 'The discount on the title card was an opening offer.',
    'Актуальные мастер-классы и цены': 'Current workshops and prices',
    'Открыть видео отдельным файлом': 'Open the video file',
    'Послушать запись': 'Listen to the recording', 'Скачать аудио · M4A': 'Download audio · M4A',
    'К расшифровке': 'Jump to the transcript', 'Расшифровка видео': 'Video transcript',
    'Нажмите на время, чтобы перейти к этому моменту в видео или в аудиозаписи.':
        'Select a timestamp to jump to that moment in the video or audio recording.',
    'В этой записи нет расшифрованных реплик.': 'There is no transcribed dialogue in this recording.',
    'Надписи в кадре': 'On-screen text', 'Скачать расшифровку · TXT': 'Download transcript · TXT',
    'Другие видеодневники': 'More video diaries', 'Предыдущее видео': 'Previous video',
    'Следующее видео': 'Next video', 'Все записи блога': 'All blog posts', 'Русский': 'Russian',
}


def _validate(d, file):
    if d['id'] != file.stem or not re.fullmatch(r'clip-\d{2}', d['id']):
        raise ValueError(f'Clip identifier and source file disagree: {file.name}')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', d['slug']):
        raise ValueError(f'Invalid blog slug in {file.name}')
    for k in ('title_ru', 'title_en', 'summary_ru', 'summary_en'):
        if not isinstance(d[k], str) or not d[k].strip():
            raise ValueError(f'Missing {k} in {file.name}')
    duration = float(d['duration'])
    if min(int(d['width']), int(d['height'])) <= 0 or not isfinite(duration) or duration <= 0:
        raise ValueError(f'Invalid clip geometry or duration: {file.name}')
    prev_start = -1
    for seg in d['segments']:
        start, end = float(seg['start']), float(seg['end'])
        if (not isfinite(start) or not isfinite(end) or not 0 <= start < end or
                start < prev_start or start >= duration or end > duration + 0.25 or
                not seg['text'].strip() or not seg['en'].strip()):
            raise ValueError(f'Invalid reviewed caption in {file.name} at {start}')
        prev_start = start
    for kind in ('on_screen', 'notes'):
        ru, en = d.get(kind+'_ru', []), d.get(kind+'_en', [])
        if not all(isinstance(v, list) and all(isinstance(t,str) and t.strip() for t in v)
                   for v in (ru,en)) or len(ru) != len(en):
            raise ValueError(f'Mismatched bilingual {kind} entries in {file.name}')
    return d


def entries():
    """Return reviewed recordings in the order of the days in the opening diary."""
    records = [_validate(json.loads(f.read_text('utf-8-sig')), f)
               for f in sorted(SOURCE.glob('clip-[0-9][0-9].json'))]
    if len(records) != len({d['slug'] for d in records}):
        raise ValueError('Two diary source records have the same blog slug')
    return sorted(records,key=lambda item:(item.get('day',100),item['id']))


def _tm(time):
    seconds = max(0, int(float(time)))
    return f'{seconds//60}:{seconds%60:02}'


def _vtt_time(time):
    millis = max(0, round(float(time)*1000))
    hours, millis = divmod(millis, 3600000)
    minutes, millis = divmod(millis, 60000)
    seconds, millis = divmod(millis, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02}.{millis:03}'


def _caption_text(text):
    return escape(' '.join(text.split()), quote=False)


def _vtt(d, lang):
    blocks=['WEBVTT']
    for s in d['segments']:
        key='text' if lang=='ru' else 'en'
        blocks.append(f"{_vtt_time(s['start'])} --> {_vtt_time(min(float(s['end']),float(d['duration'])))}\n{_caption_text(s[key])}")
    return '\n\n'.join(blocks)+'\n\n'


def _txt(d, lang):
    key='text' if lang=='ru' else 'en'
    lines=[d['title_'+lang], '', d['summary_'+lang], '']
    for seg in d['segments']:
        lines.append(f"[{_tm(seg['start'])}] {seg[key].strip()}")
    if not d['segments']:
        msg='В этой записи нет расшифрованных реплик.'
        lines.append(msg if lang=='ru' else BASE_PAIRS[msg])
    if d.get('on_screen_'+lang):
        lines.extend(('', 'Надписи в кадре' if lang=='ru' else 'On-screen text'))
        lines.extend(d['on_screen_'+lang])
    if d.get('notes_'+lang):
        lines.extend(('',*d['notes_'+lang]))
    return '\n'.join(lines).rstrip()+'\n'


def _poster_alt(d, lang):
    return ('Кадр из видео «'+d['title_ru']+'»' if lang=='ru'
            else 'Still from “'+d['title_en']+'”')


def _play_label(d, lang):
    return ('Открыть видео «'+d['title_ru']+'»' if lang=='ru'
            else 'Watch “'+d['title_en']+'”')


def _seek_label(s, lang):
    return ('Перейти к отметке ' if lang=='ru' else 'Jump to ') + _tm(s['start'])


def _runtime(d, lang):
    return ('Длительность · ' if lang=='ru' else 'Running time · ') + _tm(d['duration'])

def _day_label(d,lang):
    day=d.get('day')
    return ('День '+str(day)+' · Видеодневник' if lang=='ru' else 'Day '+str(day)+' · Video diary') if day else ('Видеодневник' if lang=='ru' else 'Video diary')


def translation_pairs():
    pairs=dict(BASE_PAIRS)
    for d in entries():
        pairs[d['title_ru']]=d['title_en']
        pairs[d['summary_ru']]=d['summary_en']
        for fn in (_poster_alt,_play_label,_runtime,_day_label):
            pairs[fn(d,'ru')]=fn(d,'en')
        for s in d['segments']:
            pairs[s['text']]=s['en']
            pairs[_seek_label(s,'ru')]=_seek_label(s,'en')
        for key in ('on_screen','notes'):
            pairs.update(zip(d.get(key+'_ru',[]),d.get(key+'_en',[]),strict=True))
    return pairs


def list_cards(prefix):
    """Return card markup for a journal-grid on the homepage or in the blog."""
    cards=[]
    for d in entries():
        route='blog/'+d['slug']+'/index.html'
        href=escape(prefix+route,quote=True)
        poster=escape(prefix+MEDIA+d['id']+'/poster.webp',quote=True)
        w,h=int(d['width']),int(d['height'])
        cards.append(f'''<article class="journal-card" data-home-page="{escape(route,quote=True)}">
  <a class="journal-card-link" href="{href}" aria-label="{escape(_play_label(d,'ru'),quote=True)}">
  <div class="journal-frame diary-thumbnail" style="aspect-ratio:{w}/{h}"><img loading="lazy" decoding="async" width="{w}" height="{h}" src="{poster}" alt="{escape(_poster_alt(d,'ru'),quote=True)}" style="object-fit:contain">
  <span class="diary-play" aria-hidden="true">▶</span><span class="diary-runtime">{_tm(d['duration'])}</span></div>
  <div class="journal-card-body"><p class="journal-label">{escape(_day_label(d,'ru'))}</p><h3>{escape(d['title_ru'])}</h3><p>{escape(d['summary_ru'])}</p></div></a></article>''')
    return ''.join(cards)

def series(prefix):
    cards=list_cards(prefix)
    if not cards:return ''
    return '<section class="journal-more diary-series" aria-labelledby="diary-series-title"><h2 id="diary-series-title">Дневник открытия студии</h2><div class="diary-series-grid">'+cards+'</div></section>'


def _article(d, prev, nxt):
    base='../../'+MEDIA+d['id']+'/'
    w,h=int(d['width']),int(d['height'])
    title=escape(d['title_ru']); summary=escape(d['summary_ru'])
    segs=d['segments']
    if segs:
        items=''.join(f'''<li><button type="button" class="transcript-seek" data-seek="{float(s['start']):.3f}" aria-label="{escape(_seek_label(s,'ru'),quote=True)}">{_tm(s['start'])}</button><span>{escape(s['text'])}</span></li>''' for s in segs)
        transcript=f'<p class="transcript-help">Нажмите на время, чтобы перейти к этому моменту в видео или в аудиозаписи.</p><ol>{items}</ol>'
    else:
        transcript='<p>В этой записи нет расшифрованных реплик.</p>'
    screen=d.get('on_screen_ru',[])
    overlays=('<details class="diary-overlay-text"><summary>Надписи в кадре</summary><ul>'
              +''.join('<li>'+escape(t)+'</li>' for t in screen)+'</ul></details>') if screen else ''
    notes=''.join('<p>'+escape(t)+'</p>' for t in d.get('notes_ru',[]))
    archive_note=('Скидка на заставке относилась к открытию студии.' if any('скидк' in t.lower() for t in screen)
                  else 'Это архивная запись мастерской.')
    adjacent=[]
    for other,label in ((prev,'Предыдущее видео'),(nxt,'Следующее видео')):
        if other:
            adjacent.append(f'''<div><p class="journal-label">{label}</p><h3><a href="../{escape(other['slug'],quote=True)}/index.html">{escape(other['title_ru'])}</a></h3></div>''')
    return f'''<article class="container journal diary"><nav class="journal-crumb" aria-label="Хлебные крошки"><a href="../../index.html">Главная</a>
 <span aria-hidden="true">/</span><a href="../index.html">Блог</a><span aria-hidden="true">/</span><span aria-current="page">Видеодневник</span></nav>
 <header class="journal-mast"><p class="eyebrow"><span class="dash"></span> ВИДЕОДНЕВНИК МАСТЕРСКОЙ</p><h1>{title}</h1><p class="journal-lede">{summary}</p></header>
 <div class="diary-player-layout"><div class="diary-player-frame"><video id="studio-diary" width="{w}" height="{h}" style="aspect-ratio:{w}/{h}" controls playsinline preload="metadata" poster="{base}poster.webp" aria-label="{title}">
 <source src="{base}clip.mp4" type="video/mp4"><track kind="captions" src="{base}captions.vtt" srclang="ru" label="Русский"><a href="{base}clip.mp4">Открыть видео отдельным файлом</a></video></div>
 <div class="diary-player-notes"><p class="journal-label">Из архива мастерской</p><h2>Об этой записи</h2><p>{escape(_runtime(d,'ru'))}</p>{notes}
 <p>{escape(archive_note)}</p><p><a href="../../catalog/index.html">Актуальные мастер-классы и цены</a></p>
 <section class="diary-audio" aria-labelledby="diary-audio-label"><h3 id="diary-audio-label">Послушать запись</h3>
 <audio id="studio-diary-audio" controls preload="metadata" aria-labelledby="diary-audio-label"><source src="{base}audio.m4a" type="audio/mp4"></audio>
 <a class="textlink" href="{base}audio.m4a" download>Скачать аудио · M4A</a></section><a class="textlink" href="#transcript">К расшифровке</a></div></div>
 <section id="transcript" class="diary-transcript"><h2>Расшифровка видео</h2>{transcript}{overlays}<p><a class="textlink" href="{base}transcript.txt" download>Скачать расшифровку · TXT</a></p></section>
 <aside class="journal-read-next"><h2>Другие видеодневники</h2><div class="journal-grid">{''.join(adjacent)}</div><a class="textlink" href="../index.html">Все записи блога</a></aside></article>'''


def build(out):
    out=Path(out)
    records=entries()
    for i,d in enumerate(records):
        media=out/'media'/'diaries'/d['id']
        media.mkdir(parents=True,exist_ok=True)
        for asset in ('clip.mp4','audio.m4a','poster.webp'):
            target=media/asset
            if not target.is_file():
                source=ROOT/'dist'/'media'/'diaries'/d['id']/asset
                if not source.is_file():
                    raise FileNotFoundError(f'Missing diary asset {target}')
                shutil.copy2(source,target)
        for lang,suffix in (('ru',''),('en','-en')):
            (media/('captions'+suffix+'.vtt')).write_text(_vtt(d,lang),encoding='utf-8',newline='\n')
            (media/('transcript'+suffix+'.txt')).write_text(_txt(d,lang),encoding='utf-8',newline='\n')
        dest=out/'blog'/d['slug'];dest.mkdir(parents=True,exist_ok=True)
        content=_article(d, records[i-1] if i>0 else None, records[i+1] if i+1<len(records) else None)
        (dest/'index.html').write_text(shell(d['title_ru'],content,depth=2,section='blog'),encoding='utf-8')
