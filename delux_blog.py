"""The studio's editorial pages. Sources are the supplied workshop and price cards."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
from delux_common import shell
from delux_video import feature as diary_feature, CSS as DIARY_CSS, TITLE as DIARY_TITLE, SLUG as DIARY_SLUG

@dataclass(frozen=True)
class Story:
    slug: str
    title: str
    section: str
    summary: str
    img: int
    alt: str
    caption: str
    catalog: str
    cta: str
    body: tuple

STORIES = (
    Story('desertnye-svechi', 'Из чего складывается десертная свеча', 'Свечная мастерская',
          'Ягодный декор, прозрачная баночка и две версии одного занятия. Разбираемся, чем отличаются форматы S и M.',
          13, 'Красная десертная свеча в прозрачной баночке на полке в студии',
          'Десертная свеча из подборки Delux Art Studio.', 'candles', 'Посмотреть мастер-классы по свечам',
          (('Начните с одной детали', 'На фотографии из мастерской первым заметен красный ягодный декор. Через стекло видно и саму свечу. Если вам нравится такой образ, перед занятием присмотритесь к двум вещам — цвету основы и украшению, которое хочется оставить главным.'),
           ('Если хочется простого оформления', 'Для «Десертных свечей S» в прайсе предусмотрена одна ароматическая свеча в баночке с минимумом украшений. Занятие длится полтора часа. Этот вариант удобно выбрать, если вам уже нравится лаконичный декор.'),
           ('Если хочется больше декора', 'В формате «Десертные свечи M» вы тоже работаете над одной свечой, но можете выбрать любые украшения. На занятие отведено два часа. Нужен конкретный цвет или элемент? Покажите студии свой пример заранее, чтобы уточнить, какие материалы будут доступны.'))),
    Story('pervyi-holst', 'Как выбрать холст для первого занятия', 'Живопись',
          'У двух картин может быть одинаковый размер, но разная основа. Что означают картон и подрамник в студийном прайсе.',
          3, 'Тёмно-синяя картина с луной и белыми точками на мольберте',
          'Работа на мольберте в студии. Фотография служит примером сюжета.', 'acrylic', 'Посмотреть занятия акрилом',
          (('Один размер, две основы', 'В обоих форматах «Акрил» указан холст 30 × 40. В версии M он закреплён на картоне, в версии L натянут на подрамник. У первого жёсткая плоская основа, у второго за полотном спрятана деревянная рама.'),
           ('Подумайте о сюжете', 'Если у вас уже есть задумка для картины, в описании «Акрил L» указан любой сюжет. Можно сохранить одну фотографию, по которой легко объяснить композицию или цветовую гамму. Для «Акрил M» карточка студии указывает более сложный сюжет. Какой именно можно выбрать, уточните при записи.'),
           ('Оставьте время на работу', '«Акрил M» занимает два часа, «Акрил L» — три. Если выбираете занятие между другими планами, проверьте продолжительность вместе с размером холста. В каталоге они приведены отдельно для каждого формата.'))),
    Story('vecher-v-studii', 'Как собрать компанию в мастерской', 'Арт-вечеринки',
          'Для свидания, дня рождения и встречи друзей в студии предусмотрены разные форматы. Начните с количества гостей.',
          7, 'Общий стол, диван и праздничный декор в мастерской',
          'Общий стол Delux Art Studio перед встречей гостей.', 'art-events', 'Выбрать формат для компании',
          (('На двоих', 'Для пары у студии есть формат «Свидание» — индивидуальный мастер-класс со свечами и вином. Согласуйте с мастерской удобный день и время, прежде чем планировать остальную часть вечера.'),
           ('С друзьями', 'Для арт-вечеринки нужна компания от шести человек. Занятие рассчитано на три часа, и мастерскую закрывают для вашей группы. Для девичника в прайсе указаны группа от восьми человек и два часа в закрытой студии.'),
           ('Для детского праздника', 'В детской группе может быть до шести участников, занятие занимает два часа. При обращении удобно сразу назвать дату, число детей и их возраст. Так студии будет проще обсудить с вами программу встречи.'))),
)

def href(story): return story.slug + '/index.html'

def image(story, root, eager=False):
    load='fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="{root}media/{story.img:02}.webp" alt="{escape(story.alt)}" width="1350" height="1800" {load}>'

def crumb(root, current=None):
    return f'<nav class="journal-crumb" aria-label="Хлебные крошки"><a href="{root}index.html">Главная</a><span aria-hidden="true">/</span>'+(f'<a href="../index.html">Блог</a><span aria-hidden="true">/</span><span>{escape(current)}</span>' if current else '<span aria-current="page">Блог</span>')+'</nav>'

def index():
    cards=''.join(f'''<article class="journal-card"><a class="journal-card-link" href="{href(s)}">
      <div class="journal-frame">{image(s,'../')}</div><div class="journal-card-body"><p class="journal-label">{s.section}</p>
      <h3>{s.title}</h3><p>{s.summary}</p></div></a></article>''' for s in STORIES)
    return f'''<div class="journal container">{crumb('../')}
      <header class="journal-mast"><p class="eyebrow"><span class="dash"></span> DELUX ART STUDIO</p><h1>Блог <i>мастерской</i></h1>
      <p class="journal-lede">О материалах, работах и встречах за общим столом.</p></header>
      {diary_feature()}
      <section class="journal-more" aria-labelledby="more-stories"><h2 id="more-stories">Ещё в блоге</h2><div class="journal-grid">{cards}</div></section>
      <aside class="journal-read-next"><p class="journal-label">Профиль мастерской</p><h2><a href="istochniki/index.html">Студия в соцсетях</a></h2>
      <p>Профиль Delux Art Studio, подборка роликов и контакты мастерской.</p><a class="textlink" href="istochniki/index.html">Открыть подборку</a></aside></div>'''

def article(story):
    paragraphs=''.join(f'<section><h2>{escape(title)}</h2><p>{escape(body)}</p></section>' for title,body in story.body)
    other=STORIES[(STORIES.index(story)+1)%len(STORIES)]
    return f'''<article class="journal journal-article container">{crumb('../../',story.section)}
      <header class="journal-mast"><p class="eyebrow"><span class="dash"></span> {story.section.upper()}</p>
      <h1>{story.title}</h1><p class="journal-lede">{story.summary}</p></header>
      <div class="journal-layout"><figure class="journal-figure"><div class="journal-frame">{image(story,'../../',True)}</div>
      <figcaption>{escape(story.caption)}</figcaption></figure><div class="journal-prose">{paragraphs}
      <a class="textlink" href="../../catalog/{story.catalog}/index.html">{story.cta}</a></div></div>
      <aside class="journal-read-next"><p class="journal-label">Дальше в блоге</p><h2><a href="../{href(other)}">{other.title}</a></h2>
      <a class="textlink" href="../index.html">Все статьи</a></aside></article>'''

def home_teaser():
    return f'''<section class="journal-teaser container" aria-labelledby="home-journal"><div>
      <p class="eyebrow"><span class="dash"></span> ВИДЕО ИЗ БЛОГА</p><h2 id="home-journal">{DIARY_TITLE}</h2>
      <p>Белая кирпичная стена, уборка и распаковка материалов. Загляните за кулисы мастерской до её открытия.</p><div class="journal-teaser-links"><a class="textlink" href="blog/{DIARY_SLUG}/index.html">Смотреть видеодневник</a>
      <a href="blog/index.html">Весь блог</a></div></div><a class="journal-frame" href="blog/{DIARY_SLUG}/index.html" aria-label="{DIARY_TITLE}"><img src="media/blog-video/poster.webp" alt="Кадр из видеодневника мастерской" loading="lazy" decoding="async"></a></section>'''

CSS='''
.journal{padding-bottom:clamp(54px,7vw,100px)}.journal-crumb{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:14px;color:var(--muted);padding-top:25px}.journal-crumb a:hover,.journal-read-next a:hover{text-decoration:underline;text-underline-offset:4px}
.journal-mast{padding:clamp(36px,5vw,74px) 0 clamp(28px,4vw,55px)}.journal-mast h1{font:500 clamp(54px,6.6vw,99px)/.99 var(--serif);letter-spacing:-.047em;margin:12px 0 16px}.journal-mast h1 i{color:var(--gold)}.journal-lede{font-size:clamp(17px,1.35vw,21px);line-height:1.55;max-width:680px;color:var(--muted)}
.journal-feature{display:grid;grid-template-columns:1.08fr 1fr;align-items:center;gap:clamp(23px,5vw,77px);padding:clamp(12px,2.4vw,36px);border:1px solid var(--line);border-radius:26px;background:#f3eade}.journal-frame{display:block;position:relative;overflow:hidden;border-radius:20px;background:#dacbbc}.journal-frame img{display:block;position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .35s ease}.journal-card-link:hover img,.journal-feature-visual:hover img,.journal-teaser>a:hover img{transform:scale(1.025)}.journal-feature-visual{aspect-ratio:1.43}.journal-feature-visual img,.journal-teaser .journal-frame img{object-position:center 55%}
.journal-feature-copy{padding:10px 20px 10px 0;max-width:490px}.journal-label{font:600 13px/1.45 "Segoe UI",Arial,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--gold);margin:0 0 12px}.journal-feature h2,.journal-teaser h2{font:500 clamp(39px,4.2vw,64px)/1.01 var(--serif);letter-spacing:-.035em;margin:0 0 18px}.journal-feature-copy>p:not(.journal-label),.journal-teaser p:not(.eyebrow){font-size:17px;line-height:1.65;color:var(--muted);margin:0 0 15px}
.journal-more,.journal-read-next{margin-top:clamp(48px,7vw,88px)}.journal-more>h2{font-size:clamp(38px,4.2vw,60px);margin-bottom:20px}.journal-grid{display:grid;grid-template-columns:1fr 1fr;gap:clamp(18px,3vw,40px)}.journal-card-link{display:block}.journal-card .journal-frame{aspect-ratio:1.83}.journal-card-body{padding:18px 4px 0}.journal-card h3{font:500 clamp(30px,2.8vw,42px)/1.05 var(--serif);margin:4px 0 9px;letter-spacing:-.025em}.journal-card-body>p:last-child{color:var(--muted);max-width:545px}
.journal-article .journal-mast{max-width:900px}.journal-article .journal-mast h1{font-size:clamp(46px,6vw,79px)}.journal-layout{display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:clamp(26px,6vw,88px);align-items:start}.journal-figure .journal-frame{aspect-ratio:.86}.journal-figure figcaption{font-size:14px;line-height:1.5;color:var(--muted);margin:10px 2px}.journal-prose section+section{margin-top:27px}.journal-prose h2{font:500 clamp(30px,3vw,44px)/1.08 var(--serif);letter-spacing:-.03em;margin:0 0 10px}.journal-prose p{font-size:17px;line-height:1.72;color:var(--muted)}.journal-prose .textlink{margin-top:24px}.journal-read-next{padding-top:24px;border-top:1px solid var(--line)}.journal-read-next h2{font-size:clamp(30px,3.8vw,53px);margin:7px 0 15px}
.journal-teaser{display:grid;grid-template-columns:1fr minmax(170px,.62fr);align-items:center;gap:36px;border-top:1px solid var(--line);padding-block:clamp(40px,6vw,80px)}.journal-teaser h2{margin-top:16px}.journal-teaser .journal-frame{aspect-ratio:1.78}.journal-teaser-links{display:flex;gap:24px;align-items:center;flex-wrap:wrap}.journal-teaser-links>a:last-child{font-size:15px;text-decoration:underline;text-underline-offset:4px}
@media(max-width:720px){.journal-feature,.journal-grid,.journal-layout{grid-template-columns:minmax(0,1fr)}.journal-feature-copy{padding:5px 7px 10px}.journal-feature{gap:16px}.journal-figure .journal-frame{aspect-ratio:1.65}.journal-more{margin-top:45px}.journal-grid{gap:30px}.journal-label{margin-bottom:8px}.journal-teaser{grid-template-columns:minmax(0,1fr);gap:20px}.journal-teaser .journal-frame{aspect-ratio:2.15}}
@media(prefers-reduced-motion:reduce){.journal-frame img{transition:none}}
'''

def build(out):
    out=Path(out);dest=out/'blog';dest.mkdir(parents=True,exist_ok=True)
    (out/'blog.css').write_text(CSS+DIARY_CSS+'\n@media(min-width:1000px){.journal-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}',encoding='utf-8')
    (dest/'index.html').write_text(shell('Блог мастерской',index(),depth=1,section='blog'),encoding='utf-8')
    for story in STORIES:
        target=dest/story.slug;target.mkdir(exist_ok=True)
        (target/'index.html').write_text(shell(story.title,article(story),depth=2,section='blog'),encoding='utf-8')
