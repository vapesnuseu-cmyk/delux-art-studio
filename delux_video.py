"""Publish the supplied studio diary with its reviewed Russian transcript."""
from html import escape
from pathlib import Path
import json
import shutil
from delux_common import shell

SLUG='dnevnik-podgotovki-studii'
TITLE='Как мы готовили студию к открытию'
SUMMARY='Белая кирпичная стена, коробки с материалами и первые детали декора. Один из дней подготовки мастерской из видеодневника Delux Art Studio.'
ROOT=Path(__file__).resolve().parent

def tm(sec):
    s=max(0,int(float(sec)))
    return f'{s//60}:{s%60:02}'

def feature(root='../',inside_blog=True):
    route=('' if inside_blog else 'blog/')+SLUG+'/index.html'
    return f'''<article class="diary-feature"><a class="diary-cover" href="{route}" aria-label="Открыть видеодневник подготовки мастерской">
      <img src="{root}media/blog-video/poster.webp" width="576" height="1024" alt="Кадр из видеодневника. В мастерской распаковывают сушёные апельсиновые дольки для свечей." decoding="async">
      <span class="diary-play" aria-hidden="true">▶</span><span class="diary-runtime">1:52</span></a>
      <div class="diary-feature-copy"><p class="journal-label">Видео · Дневник открытия</p><h2><a href="{route}">{TITLE}</a></h2>
      <p>{SUMMARY}</p><a class="textlink" href="{route}">Смотреть видео и читать расшифровку</a></div></article>'''

def article(data):
    segs=data['segments']
    if any(float(s['end'])<float(s['start']) for s in segs):raise ValueError('Invalid transcript interval')
    items=''.join(f'''<li><button type="button" class="transcript-seek" data-seek="{float(s['start']):.2f}" aria-label="Перейти к отметке {tm(s['start'])}">{tm(s['start'])}</button><span>{escape(s['text'])}</span></li>''' for s in segs)
    screen=data.get('on_screen_text',[])
    if isinstance(screen,str):screen=[screen]
    screen_items=''.join('<li>'+escape(s if isinstance(s,str) else str(s.get('text','')) )+'</li>' for s in screen if s)
    screen_html=f'<details class="diary-overlay-text"><summary>Дополнительные надписи в кадре</summary><ul>{screen_items}</ul></details>' if screen_items else ''
    return f'''<article class="container journal diary"><nav class="journal-crumb" aria-label="Хлебные крошки"><a href="../../index.html">Главная</a>
      <span aria-hidden="true">/</span><a href="../index.html">Блог</a><span aria-hidden="true">/</span><span aria-current="page">Видеодневник</span></nav>
      <header class="journal-mast"><p class="eyebrow"><span class="dash"></span> ДНЕВНИК ОТКРЫТИЯ</p><h1>{TITLE}</h1><p class="journal-lede">{SUMMARY}</p></header>
      <div class="diary-player-layout"><div class="diary-player-frame">
        <video id="studio-diary" width="576" height="1024" controls playsinline preload="metadata" poster="../../media/blog-video/poster.webp" aria-label="Подготовка мастерской Delux Art Studio">
        <source src="../../media/blog-video/clip.mp4" type="video/mp4"><track kind="captions" src="../../media/blog-video/captions.vtt" srclang="ru" label="Русский">
        Видео можно <a href="../../media/blog-video/clip.mp4">открыть отдельным файлом</a>.</video></div>
      <div class="diary-player-notes"><p class="journal-label">Из архива мастерской</p><h2>До первого занятия</h2>
      <p>До экзамена остался день. С утра Камила учит билеты, а в мастерской отмывает пол и распаковывает посылки. В коробках — корица и сушёные апельсины для свечей, полочки и жемчуг для интерьерных картин.</p>
      <p>На заставке стоит «8/12 день», а в рассказе звучит «девятый день». В расшифровке сохранены слова из записи. Упомянутая в ролике скидка относится к периоду открытия.</p><p>Посмотрите, как меняется пространство, а затем загляните в <a href="../../gallery/index.html#album">фотоальбом студии</a>.</p>
      <section class="diary-audio" aria-labelledby="diary-audio-label"><h3 id="diary-audio-label">Послушать запись</h3>
      <audio id="studio-diary-audio" controls preload="metadata" aria-labelledby="diary-audio-label"><source src="../../media/blog-video/audio.m4a" type="audio/mp4"></audio>
      <a class="textlink" href="../../media/blog-video/audio.m4a" download="delux-art-studio-diary.m4a">Скачать аудио · M4A</a></section>
      <a class="textlink" href="#transcript">К расшифровке</a></div></div>
      <section id="transcript" class="diary-transcript"><p class="journal-label">Русская речь · 1 мин 52 сек</p><h2>Расшифровка видео</h2>
      <p class="transcript-help">Нажмите на время, чтобы перейти к нужной фразе. Если вы слушаете аудио, отметка перемотает аудиозапись.</p><ol>{items}</ol>{screen_html}<p><a class="textlink" href="../../media/blog-video/transcript.txt" download>Скачать расшифровку · TXT</a></p></section>
      <aside class="journal-read-next"><p class="journal-label">О мастерской</p><h2><a href="../../studio/index.html">Студия сегодня</a></h2><a class="textlink" href="../istochniki/index.html">Студия в соцсетях</a></aside></article>'''

CSS='''
.diary-feature{display:grid;grid-template-columns:minmax(0,clamp(220px,23vw,290px)) minmax(0,1fr);gap:clamp(22px,5vw,70px);align-items:center;margin-bottom:clamp(36px,5vw,68px);padding:clamp(12px,2.4vw,36px);border:1px solid #e6d9ce;border-radius:26px;background:linear-gradient(136deg,#f8f2e9,#efe1d2 60%,#fcf7ed);box-shadow:var(--glass-shadow)}
.diary-cover{position:relative;display:block;width:100%;aspect-ratio:9/16;background:#4e3e32;box-shadow:0 6px 20px -8px #49363770}.diary-cover img{display:block;width:100%;height:auto;aspect-ratio:9/16;object-fit:contain}
.diary-play,.diary-runtime{display:grid;place-items:center;position:absolute;color:#fff;background:rgba(38,28,21,.58);border:1px solid #fff9;border-radius:999px;backdrop-filter:blur(10px)}
.diary-play{left:16px;bottom:15px;width:46px;height:46px;padding-left:3px}.diary-runtime{right:15px;bottom:20px;padding:4px 11px;font-size:14px}
.diary-feature-copy{padding:10px 12px}.diary-feature-copy h2{font:500 clamp(38px,4.6vw,68px)/1.01 var(--serif);letter-spacing:-.043em;margin:8px 0 15px}.diary-feature-copy>p:not(.journal-label),.diary-player-notes p:not(.journal-label){max-width:535px;color:var(--muted);font-size:17px;line-height:1.65;margin:0 0 18px}
.diary-player-layout{display:grid;grid-template-columns:minmax(250px,440px) minmax(0,1fr);align-items:center;gap:clamp(25px,7vw,100px);padding:clamp(12px,3vw,44px);border:1px solid var(--line);border-radius:26px;background:linear-gradient(135deg,#f6eee2,#efe2d3 65%,#fdf6ed)}
.diary-player-frame{width:min(100%,356px);justify-self:center;background:#282021;box-shadow:0 13px 32px -17px #442c2f80}
.diary-player-frame video{display:block;width:100%;height:auto;aspect-ratio:9/16;object-fit:contain}.diary-player-notes h2,.diary-transcript h2{font:500 clamp(36px,4.3vw,62px)/1.03 var(--serif);margin:8px 0 16px}.diary-player-notes p a{text-decoration:underline;text-underline-offset:3px}
.diary-audio{border-top:1px solid var(--line);margin:20px 0;padding:16px 0 0}.diary-audio h3{margin:0 0 9px;font:500 27px/1.12 var(--serif)}.diary-audio audio{display:block;width:min(100%,360px);margin:0 0 10px}.diary-audio .textlink{font-size:14px}
.diary-transcript{max-width:780px;margin:clamp(40px,7vw,90px) auto 0}.diary-transcript ol{list-style:none;padding:0;margin:20px 0}.diary-transcript li{border-top:1px solid var(--line);padding:12px 0;display:grid;grid-template-columns:58px 1fr;gap:16px;align-items:start;font-size:17px;line-height:1.6}.transcript-seek{cursor:pointer;border:1px solid #bba899;border-radius:14px;padding:3px 7px;background:rgba(255,251,244,.8);color:#674d40;font-variant-numeric:tabular-nums;font-size:15px}.transcript-help,.diary-overlay-text{color:var(--muted)}.diary-overlay-text summary{cursor:pointer}.diary-overlay-text li{display:list-item;padding:4px 0;border:0}
@media(max-width:680px){.diary-feature,.diary-player-layout{grid-template-columns:minmax(0,1fr);gap:17px}.diary-cover{width:min(100%,clamp(175px,52vw,235px));justify-self:center}.diary-player-layout{padding:14px}.diary-player-frame{width:min(100%,310px)}.diary-player-notes{padding:9px}.diary-transcript li{gap:9px}}
@media(max-height:600px) and (min-width:681px){.diary-player-frame{width:min(100%,max(185px,42svh))}}
'''

def build(out):
    out=Path(out)
    data=json.loads((ROOT/'media-source/video-transcript.json').read_text('utf-8-sig'))
    shutil.copyfile(ROOT/'media-source/diary-poster.webp',out/'media/blog-video/poster.webp')
    for f in ('clip.mp4','audio.m4a','poster.webp','captions.vtt'):
        if not (out/'media/blog-video'/f).is_file():raise FileNotFoundError(f)
    shutil.copyfile(ROOT/'media-source/video-transcript.txt',out/'media/blog-video/transcript.txt')
    dest=out/'blog'/SLUG;dest.mkdir(parents=True,exist_ok=True)
    (dest/'index.html').write_text(shell(TITLE,article(data),depth=2,section='blog'),encoding='utf-8')
