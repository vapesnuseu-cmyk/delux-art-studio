"""Generate the Delux Art front end from the brand media and price boards."""
from pathlib import Path
import json
import shutil
import sys
from html import escape
from delux_common import shell
from delux_pages import INTRO, photo as studio_photo, build as build_pages
from delux_blog import home_teaser, build as build_blog
from delux_social import build as build_social
from delux_video import build as build_video
from delux_catalog import home_section, build as build_catalog

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'dist'
OUT.mkdir(parents=True,exist_ok=True)
media={m['id']:m for m in json.loads((ROOT/'delux_media.json').read_text('utf-8-sig'))}
def photo(i, caption, cls=''):
    return studio_photo(media,i,caption,cls)

hero='''<div class="hero-wrap"><section class="hero container"><div class="hero-copy"><p class="eyebrow"><span class="dash"></span> АРТ-СТУДИЯ В МОСКВЕ</p><h1>Творческие<br><i>мастер-классы</i></h1><p class="hero-lede">Пишите картины, создавайте свечи и собирайтесь на арт-вечеринки в Delux Art Studio.</p><div class="hero-actions"><a class="primary" href="#formats">Выбрать мастер-класс</a><a class="textlink" href="studio/index.html">О студии</a></div></div>
<figure class="hero-art"><div class="hero-crop"><img class="studio-hero-photo" src="media/05.webp" fetchpriority="high" alt="Общий деревянный стол и красные стулья в Delux Art Studio"><img class="brand-postcard" src="media/24.webp" alt="Фирменная карточка студии Делюкс Арт"></div><figcaption><span>В МАСТЕРСКОЙ</span><span>МОСКВА</span></figcaption></figure></section></div>
<div class="artstrip"><div class="container stripinner"><a href="catalog/interior/index.html">Интерьерная живопись</a><b aria-hidden="true">✧</b><a href="catalog/candles/index.html">Ароматические свечи</a><b aria-hidden="true">✧</b><a href="catalog/art-events/index.html">Арт-вечеринки</a></div></div>'''

gallery=f'''<section id="gallery" class="workgallery"><div class="container"><p class="eyebrow"><span class="dash"></span> ГАЛЕРЕЯ</p><div class="section-intro"><h2>Создано <i>руками</i></h2><p>Фактурный холст, мягкий воск и акрил. Рассмотрите детали работ из подборки студии.</p></div><div class="workgrid" data-gallery>
{photo(25,'Зимние сюжеты','gallery-main')}{photo(12,'Цвет и фактура')}{photo(13,'Десертная свеча')}{photo(3,'Ночное небо')}{photo(16,'Фигура в цвете')}</div><a class="textlink section-link" href="gallery/index.html">Смотреть всю галерею</a></div></section>'''
studio='''<div class="home-features">
<section class="home-spread studio-spread" id="studio" aria-labelledby="home-studio-title"><div class="container spread-layout">
<figure class="spread-photo"><img src="media/07.webp" width="1350" height="1800" loading="lazy" decoding="sync" alt="Длинный стол и диван у белой кирпичной стены в мастерской"><figcaption>Delux Art Studio · Москва</figcaption></figure>
<div class="spread-copy"><p class="eyebrow"><span class="dash"></span> МАСТЕРСКАЯ</p><h2 id="home-studio-title">О СТУДИИ</h2><p>Загляните в зал, где пишут картины, делают свечи и собираются за общим столом.</p><a class="textlink" href="studio/index.html">Посмотреть мастерскую <span aria-hidden="true">↗</span></a></div>
</div></section>
<section class="home-spread kamila-spread" id="kamila" aria-labelledby="home-kamila-title"><div class="container spread-layout">
<figure class="spread-photo"><img src="media/founder.webp" width="876" height="1280" loading="lazy" decoding="sync" alt="Камила Рамазанова, основательница Delux Art Studio"><figcaption>Камила Рамазанова</figcaption></figure>
<div class="spread-copy"><p class="eyebrow"><span class="dash"></span> КАМИЛА РАМАЗАНОВА</p><h2 id="home-kamila-title">ОБ ОСНОВАТЕЛЬНИЦЕ</h2><p>Привет, я Камила! Мне 18 лет, я учусь на дизайнера-архитектора. С детства люблю рисовать, а теперь у меня есть мастерская, куда я могу пригласить вас.</p><a class="textlink" href="kamila/index.html">Познакомиться со мной <span aria-hidden="true">↗</span></a></div>
</div></section></div>'''

faqs=''' <section class="faq container" id="faq"><div><p class="eyebrow"><span class="dash"></span> ПЕРЕД ВИЗИТОМ</p><h2>Частые<br><i>вопросы</i></h2></div><div class="questions">
<details><summary>Как выбрать дату занятия?<span>+</span></summary><p>Позвоните по номеру <a href="tel:+79994779993">+7 999 477-99-93</a> или напишите студии в Instagram и укажите интересующий мастер-класс. Студия подскажет свободные даты.</p></details>
<details><summary>Сколько длится мастер-класс?<span>+</span></summary><p>В прайсе указаны занятия от полутора до трёх часов. Длительность зависит от формата. Подробности есть на странице каждого мастер-класса.</p></details>
<details><summary>Можно ли прийти компанией?<span>+</span></summary><p>Да. Для компаний есть арт-вечеринки, девичники и детские праздники. Условия и размер группы указаны в разделе <a href="catalog/art-events/index.html">«Арт-вечеринки»</a>.</p></details></div></section>'''

opening='<div class="home-opening">'+hero+'</div>'
(OUT/'index.html').write_text(shell('Творческие мастер-классы в Москве',opening+home_section()+gallery+studio+home_teaser()+faqs),encoding='utf-8')
for src,dst in [('delux_style.css','style.css'),('delux_ui.js','ui.js'),('delux_ui.css','ui.css'),('delux_glass.css','glass.css')]:
    shutil.copyfile(ROOT/src,OUT/dst)
shutil.copyfile(ROOT/'studio-icon.svg',OUT/'mark.svg')
build_catalog(OUT)
build_pages(OUT,media)
build_blog(OUT)
build_social(OUT)
build_video(OUT)
