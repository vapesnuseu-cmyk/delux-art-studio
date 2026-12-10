"""Editorial homepage sections for the studio's pages and room photo album."""
from html import escape
from delux_blog import STORIES,href,story_view
from delux_channels import links
from delux_pages import ROOMS,ADDRESS,photo
from delux_video import feature, SLUG
from delux_diaries import series

def jumpnav():
    parts=[('formats','Мастер-классы'),('gallery','Работы'),('album','Альбом мастерской'),('studio','О студии'),
           ('kamila','Об основательнице'),('blog','Блог'),('contacts','Контакты'),('brandbook','Брендбук')]
    return '<nav class="container home-jumps" aria-label="Разделы главной страницы">'+''.join(f'<a href="#{slug}">{label}</a>' for slug,label in parts)+'</nav>'

def album(media):
    images=''.join(photo(media,i,label,context='room') for i,label in ROOMS)
    return f'''<section id="album" class="album-section home-room-album"><div class="container sub-section"><p class="eyebrow"><span class="dash"></span> ЗА КАДРОМ</p>
    <div class="section-intro"><h2>Альбом <i>мастерской</i></h2><p>Зал, свет и небольшие детали, которые создают настроение в студии.</p></div>
    <div class="archive-grid room-archive" data-gallery>{images}</div><a class="textlink section-link" href="gallery/index.html#album">Открыть альбом в галерее</a></div></section>'''

def journal():
    articles=''.join(f'''<article class="journal-card" data-home-page="blog/{href(s)}">
      <a class="journal-card-link" href="blog/{href(s)}"><div class="journal-frame">{story_view(s,'').img()}</div>
      <div class="journal-card-body"><p class="journal-label">{escape(s.section)}</p><h3>{escape(s.title)}</h3><p>{escape(s.summary)}</p></div></a></article>''' for s in STORIES)
    return f'''<section id="blog" class="container home-section home-journal" data-home-page="blog/index.html"><p class="eyebrow"><span class="dash"></span> БЛОГ</p>
      <div class="section-intro"><h2>Из <i>мастерской</i></h2><a class="textlink" href="blog/index.html">Весь блог</a></div>
      <div data-home-page="blog/{SLUG}/index.html">{feature(root='',inside_blog=False)}</div>
      {series('')}<div class="journal-grid">{articles}</div>
      <article class="home-source-guide" data-home-page="blog/istochniki/index.html"><div><p class="eyebrow">ССЫЛКИ СТУДИИ</p><h3>Студия в соцсетях</h3>
      <p>Профиль мастерской, подборка Reels и ссылки, по которым можно связаться со студией.</p></div><a class="textlink" href="blog/istochniki/index.html">Открыть подборку</a></article></section>'''

def contact():
    return f'''<section id="contacts" class="home-contact home-section" data-home-page="contacts/index.html"><div class="container">
      <p class="eyebrow"><span class="dash"></span> КОНТАКТЫ</p><div class="section-intro"><h2>До встречи <i>в студии</i></h2>
      <a class="textlink" href="contacts/index.html">Контакты и карта</a></div><div class="home-contact-details"><address>{ADDRESS}</address>
      <a href="tel:+79994779993">+7 999 477-99-93</a></div>{links()}</div></section>'''

def book():
    return '''<section id="brandbook" class="container home-section home-brandbook" data-home-page="brandbook/index.html">
      <div><p class="eyebrow"><span class="dash"></span> БРЕНДБУК</p><h2>Фирменный <i>стиль</i></h2>
      <p>Логотипы, палитра и типографика Delux Art Studio собраны в руководстве из пятнадцати страниц.</p></div>
      <div class="home-book-links"><a class="textlink" href="brandbook/index.html">Открыть брендбук</a>
      <a class="textlink" href="brandbook/Delux-Art-Studio-SVG-Kit.zip" download>Скачать SVG-комплект</a></div></section>'''
