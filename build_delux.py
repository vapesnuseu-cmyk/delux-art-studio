"""Generate the Delux Art front end from the brand media and price boards."""
from pathlib import Path
import json
import shutil
import sys
from html import escape
from delux_common import shell
from delux_profile import home as founder_home
from delux_pages import photo as studio_photo, studio_album, build as build_pages
from delux_blog import build as build_blog
from delux_home import benefits, journal as home_journal, contact as home_contact
from delux_social import build as build_social
from delux_video import build as build_video
from delux_catalog import featured_candle, home_section, build as build_catalog

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'dist'
OUT.mkdir(parents=True,exist_ok=True)
media={m['id']:m for m in json.loads((ROOT/'delux_media.json').read_text('utf-8-sig'))}
def photo(i, caption, cls=''):
    return studio_photo(media,i,caption,cls,context='work')

hero=f'''<section class="atelier-cover"><div class="atelier-layout container">
<div class="atelier-copy"><p class="atelier-location">МОСКВА · КРУПСКОЙ, 5</p>
<h1>Искусство <i>своими руками</i></h1>
<div class="atelier-invitation"><p class="atelier-intro">Мастер-классы по живописи и созданию свечей в студии Камилы Рамазановой.</p>
<a class="atelier-cta" href="catalog/index.html#products">Выбрать занятие <span aria-hidden="true">→</span></a></div></div>
{featured_candle()}</div></section>'''
gallery=f'''<section id="gallery" class="workgallery atelier-gallery" data-home-page="gallery/index.html" aria-labelledby="gallery-title"><div class="container">
<div class="section-intro"><h2 id="gallery-title">Примеры работ</h2><a class="textlink" href="gallery/index.html#works">Смотреть все работы <span aria-hidden="true">↗</span></a></div>
<div class="home-work-samples gallery-wall" data-gallery>{photo(3,'Картина с жемчугом','gallery-canvas')}{photo(12,'Эпоксидная смола','gallery-resin')}{photo(16,'Флюид-арт','gallery-figure')}</div>
</div></section>'''
studio=f'''<div class="home-features">
<section class="home-spread studio-spread" id="studio" data-home-page="studio/index.html" aria-labelledby="home-studio-title"><div class="container spread-layout">
<div class="spread-copy"><h2 id="home-studio-title">О СТУДИИ</h2><p>Длинный стол для занятий, белая кирпичная стена и диван у камина. Так выглядит наша мастерская на улице Крупской.</p><a class="textlink" href="studio/index.html">Посмотреть мастерскую <span aria-hidden="true">↗</span></a></div>
<div id="album">{studio_album(media)}</div>
</div></section>
{founder_home()}</div>'''

faqs='''<section class="home-faq container" id="faq" aria-labelledby="faq-title"><details class="home-faq-fold">
<summary><h2 id="faq-title">Вопросы перед визитом</h2></summary><div class="questions">
<details><summary>Как выбрать дату занятия?<span aria-hidden="true">+</span></summary><p>Позвоните Камиле или напишите ей через <a href="contacts/index.html#social">страницу контактов</a>. Назовите мастер-класс, который вам интересен, и студия предложит свободные даты.</p></details>
<details><summary>Сколько длится мастер-класс?<span aria-hidden="true">+</span></summary><p>В прайсе указаны занятия от полутора до трёх часов. Длительность зависит от формата. Подробности есть на странице каждого мастер-класса.</p></details>
<details><summary>Можно ли прийти компанией?<span aria-hidden="true">+</span></summary><p>Да. На арт-вечеринку или девичник можно прийти компанией до 8 человек. На детский праздник — до 8 детей. Цены и длительность — в разделе <a href="catalog/art-events/index.html">«Арт-вечеринки»</a>.</p></details></div></details></section>'''

opening='<div class="home-opening">'+hero+'</div>'
catalog_intro=home_section().replace('<section data-catalog','<section data-home-page="catalog/index.html" data-catalog',1)
main=opening+catalog_intro+benefits()+gallery+studio+home_journal()+faqs+home_contact()
(OUT/'index.html').write_text(shell('Творческие мастер-классы в Москве',main),encoding='utf-8')
shutil.copyfile(ROOT/'delux_home.css',OUT/'home.css')
(OUT/'media').mkdir(exist_ok=True)
shutil.copyfile(ROOT/'media-source/atelier-daylight.webp',OUT/'media/atelier-daylight.webp')
for src,dst in [('delux_style.css','style.css'),('delux_ui.js','ui.js'),('delux_ui.css','ui.css'),('delux_glass.css','glass.css'),
                ('delux_editorial.css','editorial.css'),('delux_navigation.css','navigation.css'),
                ('delux_collection.css','collection.css'),('delux_categories.css','categories.css'),('delux_product.css','product.css')]:
    shutil.copyfile(ROOT/src,OUT/dst)
shutil.copyfile(ROOT/'studio-icon.svg',OUT/'mark.svg')
build_catalog(OUT)
build_pages(OUT,media)
build_blog(OUT)
build_social(OUT)
build_video(OUT)
from delux_diaries import build as build_diaries
from delux_search import write_search_files
build_diaries(OUT)
write_search_files(OUT)
