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
from delux_home import jumpnav, album as home_album, journal as home_journal, contact as home_contact, book as home_book
from delux_home_catalog import overview as home_prices, CSS as HOME_PRICES_CSS
from delux_social import build as build_social
from delux_video import build as build_video
from delux_catalog import home_section, build as build_catalog

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'dist'
OUT.mkdir(parents=True,exist_ok=True)
media={m['id']:m for m in json.loads((ROOT/'delux_media.json').read_text('utf-8-sig'))}
def photo(i, caption, cls=''):
    return studio_photo(media,i,caption,cls,context='work')

hero='''<div class="hero-wrap"><section class="hero container"><div class="hero-copy"><p class="eyebrow"><span class="dash"></span> АРТ-СТУДИЯ В МОСКВЕ</p><h1>Творческие<br><i>мастер-классы</i></h1><p class="hero-lede">Пишите картины, создавайте свечи и собирайтесь на арт-вечеринки в Delux Art Studio.</p><div class="hero-actions"><a class="primary" href="#formats">Выбрать мастер-класс</a><a class="textlink" href="studio/index.html">О студии</a></div></div>
<figure class="hero-art"><div class="hero-crop"><img class="studio-hero-photo" src="media/05.webp" fetchpriority="high" alt="Общий деревянный стол и красные стулья в Delux Art Studio"><img class="brand-postcard" src="media/24.webp" alt="Фирменная карточка студии Делюкс Арт"></div><figcaption><span>В МАСТЕРСКОЙ</span><span>МОСКВА</span></figcaption></figure></section></div>
<div class="artstrip"><div class="container stripinner"><a href="catalog/interior/index.html">Интерьерная живопись</a><b aria-hidden="true">✧</b><a href="catalog/candles/index.html">Ароматические свечи</a><b aria-hidden="true">✧</b><a href="catalog/art-events/index.html">Арт-вечеринки</a></div></div>'''

gallery=f'''<section id="gallery" class="workgallery" data-home-page="gallery/index.html"><div class="container"><p class="eyebrow"><span class="dash"></span> ГАЛЕРЕЯ</p><div class="section-intro"><h2>Создано <i>руками</i></h2><p>Фактурный холст, мягкий воск и акрил. Рассмотрите детали работ из подборки студии.</p></div><div class="workgrid" data-gallery>
{photo('25-05','','gallery-main')}{photo(12,'')}{photo(13,'Десертная свеча')}{photo('23-04','')}{photo(16,'')}</div><a class="textlink section-link" href="gallery/index.html#works">Смотреть все работы</a></div></section>'''
studio=f'''<div class="home-features">
<section class="home-spread studio-spread" id="studio" data-home-page="studio/index.html" aria-labelledby="home-studio-title"><div class="container spread-layout">
{studio_album(media,eager=True)}
<div class="spread-copy"><p class="eyebrow"><span class="dash"></span> МАСТЕРСКАЯ</p><h2 id="home-studio-title">О СТУДИИ</h2><p>За этим столом мы пишем картины и делаем свечи. Полистайте фотографии, чтобы увидеть мастерскую при дневном свете и вечером, когда зажигаются огни у камина.</p><a class="textlink" href="studio/index.html">Посмотреть мастерскую <span aria-hidden="true">↗</span></a></div>
</div></section>
{founder_home()}</div>'''

faqs=''' <section class="faq container" id="faq"><div><p class="eyebrow"><span class="dash"></span> ПЕРЕД ВИЗИТОМ</p><h2>Частые<br><i>вопросы</i></h2></div><div class="questions">
<details><summary>Как выбрать дату занятия?<span>+</span></summary><p>Позвоните по номеру <a href="tel:+79994779993">+7 999 477-99-93</a> или напишите студии в Instagram и укажите интересующий мастер-класс. Студия подскажет свободные даты.</p></details>
<details><summary>Сколько длится мастер-класс?<span>+</span></summary><p>В прайсе указаны занятия от полутора до трёх часов. Длительность зависит от формата. Подробности есть на странице каждого мастер-класса.</p></details>
<details><summary>Можно ли прийти компанией?<span>+</span></summary><p>Да. Для компаний есть арт-вечеринки, девичники и детские праздники. Условия и размер группы указаны в разделе <a href="catalog/art-events/index.html">«Арт-вечеринки»</a>.</p></details></div></section>'''

opening='<div class="home-opening">'+hero+'</div>'
catalog_intro=home_section().replace('<section data-catalog','<section data-home-page="catalog/index.html" data-catalog',1)
main=opening+catalog_intro+jumpnav()+home_prices()+gallery+home_album(media)+studio+home_journal()+faqs+home_contact()+home_book()
(OUT/'index.html').write_text(shell('Творческие мастер-классы в Москве',main),encoding='utf-8')
(OUT/'home.css').write_text((ROOT/'delux_home.css').read_text('utf-8')+'\n'+HOME_PRICES_CSS,encoding='utf-8')
for src,dst in [('delux_style.css','style.css'),('delux_ui.js','ui.js'),('delux_ui.css','ui.css'),('delux_glass.css','glass.css')]:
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
