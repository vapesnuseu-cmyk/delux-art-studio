"""Generate the Delux Art front end from the brand media and price boards."""
from pathlib import Path
import json
import shutil
import sys
from html import escape
from delux_common import shell
from delux_catalog import home_section, build as build_catalog

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'dist'
OUT.mkdir(parents=True,exist_ok=True)
media={m['id']:m for m in json.loads((ROOT/'delux_media.json').read_text('utf-8-sig'))}
def photo(i, caption, cls=''):
    m=media[i]
    return f'<figure class="{cls}"><a href="{m["src"]}" data-lightbox><img loading="lazy" decoding="async" src="{m["src"]}" alt="{escape(m["alt"])}"></a><figcaption>{escape(caption)}</figcaption></figure>'

hero='''<div class="hero-wrap"><section class="hero container"><div class="hero-copy"><p class="eyebrow"><span class="dash"></span> АРТ-СТУДИЯ В МОСКВЕ</p><h1>Творческие<br><i>мастер-классы</i></h1><p class="hero-lede">Пишите картины, создавайте свечи и собирайтесь на арт-вечеринки в Delux Art Studio.</p><div class="hero-actions"><a class="primary" href="#formats">Выбрать мастер-класс</a><a class="textlink" href="#studio">О студии</a></div></div>
<figure class="hero-art"><div class="hero-crop"><img class="studio-hero-photo" src="media/05.webp" fetchpriority="high" alt="Общий деревянный стол и красные стулья в Delux Art Studio"><img class="brand-postcard" src="media/24.webp" alt="Фирменная карточка студии Делюкс Арт"></div><figcaption><span>В МАСТЕРСКОЙ</span><span>МОСКВА</span></figcaption></figure></section></div>
<div class="artstrip"><div class="container stripinner"><a href="catalog/interior/index.html">Интерьерная живопись</a><b aria-hidden="true">✧</b><a href="catalog/candles/index.html">Ароматические свечи</a><b aria-hidden="true">✧</b><a href="catalog/art-events/index.html">Арт-вечеринки</a></div></div>'''

gallery=f'''<section id="gallery" class="workgallery"><div class="container"><p class="eyebrow"><span class="dash"></span> ГАЛЕРЕЯ</p><div class="section-intro"><h2>Создано <i>руками</i></h2><p>Фактурный холст, мягкий воск и акрил. Рассмотрите детали работ из подборки студии.</p></div><div class="workgrid" data-gallery>
{photo(25,'Зимние сюжеты','gallery-main')}{photo(12,'Цвет и фактура')}{photo(13,'Десертная свеча')}{photo(3,'Ночное небо')}{photo(16,'Фигура в цвете')}</div></div></section>'''
studio=f'''<section id="studio" class="studio container"><div class="studio-photos" data-gallery>{photo(7,'В мастерской','studio-main')}{photo(9,'Вечерний свет','studio-detail')}</div><div class="studio-text"><p class="eyebrow"><span class="dash"></span> О СТУДИИ</p><h2>За одним<br><i>столом</i></h2><p>В «Делюкс Арт» можно написать картину, сделать свечу или устроить творческий вечер для своей компании.</p><p>Для свидания есть отдельный формат со свечами и вином. Для друзей и семейных праздников можно выбрать занятие в закрытой студии.</p><figure class="founder-signature" data-gallery><a class="founder-photo" href="media/founder.webp" data-lightbox aria-label="Открыть портрет Камилы Рамазановой"><img src="media/founder.webp" width="876" height="1280" loading="lazy" decoding="async" alt="Камила Рамазанова, основательница Delux Art Studio"></a><figcaption><strong>Камила Рамазанова</strong><span>Основательница и владелица Delux Art Studio</span></figcaption></figure><p class="founder-bio">Привет, я Камила! Мне 18 лет, и я изучаю дизайн и архитектуру в университете. С детства люблю рисовать и делать что-то своими руками. Я открыла Delux Art Studio в Москве. Приходите ко мне в мастерскую — будем творить вместе!</p><a class="textlink" href="catalog/art-events/index.html">Форматы для компании</a></div></section>'''
album='<details class="studio-album container"><summary>Фотографии студии и мастерской</summary><div class="album-grid" data-gallery>'+''.join(photo(i,t) for i,t in [(1,'Свет свечей'),(2,'Декор студии'),(5,'Рабочий стол'),(8,'Зимние детали'),(10,'Уголок мастерской'),(11,'Подсветка в студии'),(14,'Вход в мастерскую'),(6,'Свечи на полке'),(15,'Десертные свечи'),(18,'Фирменная карточка студии')])+'</div></details>'
faqs=''' <section class="faq container" id="faq"><div><p class="eyebrow"><span class="dash"></span> ПЕРЕД ВИЗИТОМ</p><h2>Частые<br><i>вопросы</i></h2></div><div class="questions">
<details><summary>Как выбрать дату занятия?<span>+</span></summary><p>Позвоните по номеру <a href="tel:+79994779993">+7 999 477-99-93</a> или напишите студии в Instagram и укажите интересующий мастер-класс. Студия подскажет свободные даты.</p></details>
<details><summary>Сколько длится мастер-класс?<span>+</span></summary><p>В прайсе указаны занятия от полутора до трёх часов. Длительность зависит от формата. Подробности есть на странице каждого мастер-класса.</p></details>
<details><summary>Можно ли прийти компанией?<span>+</span></summary><p>Да. Для компаний есть арт-вечеринки, девичники и детские праздники. Условия и размер группы указаны в разделе <a href="catalog/art-events/index.html">«Арт-вечеринки»</a>.</p></details></div></section>'''

(OUT/'index.html').write_text(shell('Творческие мастер-классы в Москве',hero+home_section()+gallery+studio+album+faqs),encoding='utf-8')
for src,dst in [('delux_style.css','style.css'),('delux_ui.js','ui.js'),('delux_ui.css','ui.css')]:
    shutil.copyfile(ROOT/src,OUT/dst)
shutil.copyfile(ROOT/'studio-icon.svg',OUT/'mark.svg')
build_catalog(OUT)
