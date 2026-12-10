"""Build standalone SVG pages for the Delux Art Studio identity manual."""
import html, re, json, shutil
from pathlib import Path
from PIL import ImageFont
from functools import lru_cache

SOURCE=Path(__file__).resolve().parents[1]
RELEASE=SOURCE.name=='brandbook-source' and (SOURCE.parent/'dist'/'brandbook').is_dir()
ROOT=SOURCE.parent/'dist'/'brandbook' if RELEASE else SOURCE
SITE=SOURCE.parent if RELEASE else ROOT.parent/'deluxart'
PAGES=ROOT/'pages'
W,H=840,934
INK='#39291F'; MID='#715C49'; GOLD='#936B44'; LINE='#D6C6B0'; PAPER='#F8F2E8'; WHITE='#FFFAF2'; DARK='#3E2D22'; LIGHT='#F6EAD8'
css='text{font-family:Arial,sans-serif}.display{font-family:Georgia,serif}.italic{font-style:italic}.label{letter-spacing:2px}.number{font-variant-numeric:tabular-nums}'
q=lambda x:html.escape(str(x),quote=True)
def t(x,y,s,size=21,color=INK,cls='',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" class="{cls}" font-weight="{weight}" text-anchor="{anchor}">{q(s)}</text>'
def r(x,y,w,h,fill,rad=0,stroke=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>'
def l(x,y,xx,yy,c=LINE):
    return f'<path d="M{x} {y}L{xx} {yy}" fill="none" stroke="{c}"/>'
@lru_cache(maxsize=60)
def font(size,bold=False): return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)
def para(x,y,s,width,size=20,color=MID,leading=None,bold=False):
    lines=[];row=''
    for word in s.split():
        if row and font(size,bold).getlength(row+' '+word)>width: lines.append(row);row=word
        else: row=(row+' '+word).strip()
    if row: lines.append(row)
    return ''.join(t(x,y+i*(leading or int(size*1.42)),a,size,color,weight=600 if bold else 400) for i,a in enumerate(lines))
def lab(x,y,s,dark=False):
    return t(x,y,s,13,'#DAC1A0' if dark else GOLD,'label',600)
seq=0
def art(path,x,y,w,h,fit='slice',rad=12):
    global seq
    seq+=1;prefix='v'+str(seq)+'_'
    raw=Path(path).read_text('utf-8-sig')
    a=re.search(r'<svg\b([^>]*)>',raw);vb=re.search(r'viewBox="([^"]+)"',a[1])
    if not vb:
        width=re.search(r'width="(\d+)',a[1])[1];height=re.search(r'height="(\d+)',a[1])[1];box='0 0 '+width+' '+height
    else:box=vb[1]
    inner=raw[a.end():raw.rfind('</svg>')]
    ids=set(re.findall(r'\bid="([^"]+)"',inner))
    for k in sorted(ids,key=len,reverse=True):
        inner=inner.replace('id="'+k+'"','id="'+prefix+k+'"').replace('url(#'+k+')','url(#'+prefix+k+')').replace('href="#'+k+'"','href="#'+prefix+k+'"')
    clip=prefix+'clip'
    return f'<defs><clipPath id="{clip}">{r(x,y,w,h,"white",rad)}</clipPath></defs><g clip-path="url(#{clip})"><svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{box}" preserveAspectRatio="xMidYMid {fit}">{inner}</svg></g>'
def media(i,*args,**kwargs): return art(ROOT/'assets/media'/((f'{i:02}' if isinstance(i,int) else i)+'.svg'),*args,**kwargs)
def template(name,*args): return art(ROOT/'templates'/(name+'.svg'),*args,fit='meet',rad=0)
def brand(name,*args):return art(ROOT/'assets/logos'/('delux-art-'+name+'.svg'),*args,fit='meet',rad=0)
def header(chapter,title,sub='',dark=False):
    c=LIGHT if dark else INK
    return lab(52,110,chapter.upper(),dark)+t(52,180,title,53,c,'display')+ (para(52,228,sub,726,20,'#E4D0B8' if dark else MID) if sub else '')
def note(x,y,label,body,width,dark=False):
    return lab(x,y,label,dark)+para(x,y+33,body,width,18,'#E4D0B8' if dark else MID)
pages=[]
def add(slug,title,body,dark=False,cover=False):
    n=len(pages)+1;fg=LIGHT if dark else INK;line='#80674F' if dark else LINE
    base=r(0,0,W,H,DARK if dark else PAPER)
    if not cover:
        base+=t(52,45,'DELUX ART STUDIO',14,fg,'label',600)+t(788,45,'РУКОВОДСТВО ПО СТИЛЮ',12,fg,'label',anchor='end')+l(52,62,788,62,line)
    base+=body+l(52,877,788,877,line)+t(52,904,'МОСКВА   /   ИЗДАНИЕ 01',12,fg,'label')+t(788,904,f'{n:02} / 15',14,fg,'number',anchor='end')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>{q(title)} — Delux Art Studio</title><style>{css}</style>{base}</svg>'
    f=f'{n:02}-{slug}.svg';(PAGES/f).write_text(svg,encoding='utf-8');pages.append((f,title))
def make():
    PAGES.mkdir(parents=True,exist_ok=True)
    for name in ['delux-art-full.svg','delux-art-transparent.svg']:
        f=SITE/'logos'/name
        if f.is_file():shutil.copyfile(f,ROOT/'assets/logos'/name)
    # Cover has a gilt line and an inset key visual, as on the supplied price sheets.
    b=lab(52,62,'МОСКВА   ·   АРТ-СТУДИЯ',True)+t(52,145,'Delux Art Studio',70,LIGHT,'display')+t(54,199,'Руководство по стилю',35,'#DFC4A1','display italic')
    b+=r(52,240,736,556,'#503B2C',19,'#9F7D55')+l(100,299,100,737,'#96734F')+l(740,299,740,737,'#96734F')+media(24,150,248,540,540,fit='meet',rad=12)+t(54,841,'Фирменный знак, мастерская и коллекция мастер-классов',20,LIGHT)
    add('cover','Delux Art Studio',b,True,True)
    b=header('Студия / Позиция','Искусство за общим столом','У студии три узнаваемых сюжета. Гость видит, где он будет работать, что сможет создать и к кому обратиться за записью.')
    b+=media('founder',52,300,285,381,rad=20)+media(5,360,300,428,192,rad=20)+note(360,537,'СЛОВО КАМИЛЕ','Привет, я Камила! Мне 18 лет, и я изучаю дизайн и архитектуру в университете. С детства люблю рисовать и делать что-то своими руками. Я открыла Delux Art Studio в Москве. Приходите ко мне в мастерскую — будем творить вместе!',410)+t(52,718,'Камила Рамазанова',25,INK,'display')
    b+=l(52,752,788,752)+note(52,784,'КАК ЧИТАТЬ КНИГУ','Знак и цвет 03–06   ·   Текст и фотографии 07–09   ·   Носители 10–12   ·   Продукты и контакты 13–15',730)
    add('studio','Студия и основательница',b)
    b=header('Идентика / Мастер-знак','Скульптура в золотом круге','У полного знака есть фон. У вырезанной версии прозрачны углы и просветы вокруг силуэта. Обе версии сохраняют исходную надпись «Делюкс Арт».')
    b+=r(52,304,456,450,WHITE,20,LINE)+brand('transparent-display',66,319,427,421)
    for y,k,desc in [(347,'КОНТУР','Золотое кольцо удерживает композицию и остаётся видимым целиком.'),(500,'ПРЕДМЕТЫ','Кисти и палитра связывают скульптурный образ с занятиями в студии.'),(651,'ПОДПИСЬ','На плашке сохранены три строки. Не набирать их поверх готового знака.')]:
        b+=l(536,y-18,788,y-18)+note(536,y,k,desc,246)
    b+=para(52,817,'Исходный знак художественный. Векторная версия передаёт блики и тональные переходы цветными контурами.',716,18)
    add('master-mark','Фирменный знак',b)
    b=header('Идентика / Применение','Дайте знаку место','На карточке с фирменной иллюстрацией оставьте поля. На небольших носителях используйте текстовое имя студии, если подпись в иллюстрации трудно прочитать.')
    b+=r(52,300,355,233,WHITE,22,LINE)+r(433,300,355,233,DARK,22)+media(24,131,318,197,197,fit='meet',rad=0)+brand('transparent-display',507,312,211,211)
    b+=note(52,574,'ПОЛНЫЙ ЗНАК','Сохраняйте квадрат и кольцо. Оставляйте свободное поле от 8% ширины знака.',344)+note(433,574,'БЕЗ ФОНА','На однотонной поверхности проверьте контур кольца и светлые края плашки.',344)
    b+=l(52,682,788,682)+brand('web-icon',52,715,64,64)+lab(137,726,'ПРОБА · 64 PX')+para(137,758,'Вкладка сайта использует миниатюру знака. Мелкий текст здесь не читается.',235,17)+l(399,711,399,841)+t(426,748,'Delux Art Studio',29,INK,'display')+para(426,787,'Для узкой шапки и визитки используйте текстовое имя. Перед печатью проверьте пробу в реальном размере.',355,17)
    add('logo-placement','Применение знака',b)
    b=header('Идентика / Цвет','Бумага, металл и тушь','Палитра собрана по тёплой бумаге прайсов, золоту фирменной иллюстрации и тёмным буквам. Коды ниже закрепляют цвета для цифровых макетов.')
    sw=[('Сливочная бумага',PAPER,'Основной фон'),('Светлая слоновая кость',WHITE,'Карточки и контрастные поля'),('Матовое золото',GOLD,'Тонкие линии и акценты'),('Тёплый орех',MID,'Вспомогательный текст'),('Тёмная умбра',INK,'Заголовки и основные кнопки')]
    for i,(name,col,use) in enumerate(sw):
        y=310+i*91;b+=r(52,y,117,65,col,12,LINE)+t(194,y+29,name,22,INK,'display')+t(194,y+54,col,15,MID,'number')+t(509,y+39,use,18,MID)+l(52,y+77,788,y+77)
    b+=lab(52,795,'ВЕРСИЯ ДЛЯ САЙТА')+para(52,826,'Для текста #33292B на фоне #FBF8F3 контраст равен 13,3∶1. Акцент кнопок — сливово-бронзовый #493136.',726,17)
    add('palette','Цветовая палитра',b)
    b=header('Идентика / Графический язык','Рамка и воздух','У прайсов студии есть три общих элемента — светлое поле, тонкая рамка и дуга у края листа. Повторяйте их так, чтобы главной оставалась работа.')
    b+=r(52,310,385,432,WHITE,21,LINE)+r(68,326,353,400,'none',14,'#BCA481')+'<path d="M70 603 Q211 614 219 725 H70Z" fill="#EDDFC9"/>'
    b+=lab(90,402,'DELUX ART STUDIO')+t(90,489,'Свечи',54,INK,'display')+t(90,530,'и ароматы',36,GOLD,'display italic')+l(90,567,368,567)+t(90,603,'Десертные свечи S',21,INK)+t(359,647,'1 600',28,INK,'display',anchor='end')
    b+=note(473,350,'РАМКА','Одна линия толщиной 1–2 пикселя отделяет карточку от фона. Сохраняйте поля между линией и текстом.',307)+note(473,524,'СКРУГЛЕНИЕ','Для цифровых карточек используйте плавные углы. Удерживайте один радиус на соседних элементах.',307)+note(473,682,'АКЦЕНТ','На одном листе достаточно одной крупной дуги или одного золотого штриха.',307)
    add('graphic-language','Фирменные элементы',b)
    b=header('Идентика / Типографика','Голос мастерской','В заголовках используйте контрастную антикву. Цены, длительность и условия участия набирайте ровным шрифтом без засечек.')
    b+=r(52,303,736,231,WHITE,20,LINE)+lab(77,348,'ЗАГОЛОВОК · АНТИКВА')+t(76,422,'Интерьерная живопись',48,INK,'display')+t(77,477,'Работа с фактурой',32,GOLD,'display italic')+t(77,511,'Сайт — Cormorant Garamond. В этой книге — Georgia.',17,MID)
    b+=l(52,568,788,568)+note(52,607,'ПОДПИСИ И ЦЕНЫ','Arial / системный гротеск. Сначала укажите точное имя из прайса, затем цену, длительность и материал.',345)+note(433,607,'ТОН ОБЩЕНИЯ','Обращайтесь к гостю прямо. Пишите «Выберите дату» и «Позвоните в студию». Не обещайте свободные места без подтверждения.',342)
    b+=r(52,761,736,70,'#EDE2D0',12)+t(72,805,'Десертные свечи S',23,INK,'display')+t(757,803,'1 600   ·   1,5 часа',21,INK,anchor='end')
    add('typography','Типографика и текст',b)
    b=header('Арт-дирекция / Пространство','Настоящая мастерская','Для первого знакомства покажите общий стол. Крупные планы свечей, декора и подсветки дополняют интерьер, когда посетитель уже понял устройство пространства.',True)
    b+=media(5,52,304,447,373)+media(7,516,304,272,179)+media(9,516,498,272,179)
    b+=note(52,730,'ШИРОКИЙ ПЛАН','Оставьте в кадре поверхность стола и часть рабочих мест. Не приписывайте портрету основательницы интерьер мастерской.',343,True)+note(433,730,'СВЕТ И ДЕТАЛЬ','Сохраняйте праздничный декор и реальный цвет света. В книге фотографии представлены векторными этюдами.',343,True)
    add('studio-photography','Фотографии студии',b,True)
    b=header('Арт-дирекция / Работы','Покажите материал','Для холста важен рельеф, для свечи — форма воска и украшения. Используйте фотографию работы рядом с названием соответствующего формата.')
    for x,num,title,copy in [(52,25,'Фактура','Свет сбоку проявляет высоту декоративных деталей.'),(306,13,'Воск','Вид сверху открывает фактуру и украшения свечи.'),(560,3,'Живопись','Включайте в кадр всю работу или характерную деталь.')]:
        b+=media(num,x,310,228,320)+t(x,680,title,30,INK,'display')+para(x,724,copy,213,18)
    b+=l(52,802,788,802)+para(52,834,'Не называйте работу участника, автора или расписание, если этого нет в исходных материалах.',720,17)
    add('work-photography','Предметная съёмка',b)
    b=header('Носители / Социальные сети','Карточка мастер-класса','В публикации оставьте одно действие. К названию добавьте цену и длительность из действующего прайса.')
    b+=r(52,298,410,514,'#E7D9C6',18)+template('social-post',68,314,378,482)+note(509,345,'ФОРМАТ','Вертикальная публикация 1080 × 1350. Сохраняйте поля для заголовка и подписи.',268)+note(509,516,'ПРИМЕР','Для свечей показывайте воск, форму ёмкости и декор. Заголовок должен совпадать с именем в каталоге.',268)+note(509,700,'ИСХОДНИК','social-post.svg содержит редактируемые надписи и векторные элементы.',268)
    add('social','Публикации',b)
    b=header('Носители / Сайт','Сначала видна студия','На главной странице интерьер встречается с каталогом. Кнопка ведёт к выбору продукта или к демонстрационной форме записи.')
    b+=r(52,306,736,334,WHITE,22,LINE)+t(78,348,'DELUX ART STUDIO',17,INK,'label')+t(755,348,'Москва',17,MID,anchor='end')+l(77,367,762,367)+t(79,448,'Творческие',38,INK,'display')+t(79,496,'мастер-классы',38,GOLD,'display italic')+r(80,542,195,46,DARK,23)+t(178,572,'Выбрать формат',17,WHITE,anchor='middle')+media(5,456,392,300,216)
    b+=note(52,702,'НАВИГАЦИЯ','Главная → формат → конкретный продукт. На телефоне карточки и поля формы располагаются в одну колонку.',344)+note(432,702,'ЗАПИСЬ','До подключения сервиса форма ничего не отправляет. Показывайте телефон студии и профиль Instagram для реальной связи.',344)
    add('website','Сайт и интерфейс',b)
    b=header('Носители / Печать','Прайс и визитная карточка','Печатный прайс помогает выбрать формат. На визитке достаточно имени, роли, города и способа связи.')
    b+=r(52,298,342,488,'#EBDECC',19)+template('studio-price-card',66,312,314,460)+r(421,298,367,236,'#EBDECC',19)+template('founder-business-card',435,312,339,208)
    b+=note(421,583,'ВИЗИТНАЯ КАРТОЧКА','90 × 50 мм по линии реза. Телефон набирается одной группой и остаётся заметнее служебных подписей.',350)+note(421,735,'ПРАЙС','A5, масштаб печати 100%. Перед тиражом проверьте цены у основательницы студии.',352)
    add('print','Печатные носители',b)
    groups=[('catalog-painting','Живопись и рисунок',[('Интерьерная M','2 000','2 часа'),('Интерьерная L','2 500 / 2 600','3 часа'),('Интерьерная PRO','9 000','Индивидуально, будни'),('Акрил M','2 000','2 часа'),('Акрил L','2 500','3 часа'),('Правополушарие M','2 000','1,5 часа'),('Правополушарие L','2 500','2 часа'),('Правополушарие PRO','9 000','Индивидуально, будни')]),('catalog-candles-events','Свечи и арт-вечеринки',[('Свечи M','2 000','1,5 часа'),('Десертные свечи S','1 600','1,5 часа'),('Десертные свечи M','2 300','2 часа'),('Арт-вечеринка','3 000','От 6 человек, 3 часа'),('Свидание','8 500','Для пары'),('Девичник','2 800','От 8 человек, 2 часа'),('Детский праздник','2 700','До 6 детей, 2 часа')])]
    for idx,(slug,title,rows) in enumerate(groups):
        b=header('Каталог / Продукты',title,'Названия и суммы взяты с карточек студии. Валюта и единица расчёта на исходных листах не указаны.')
        b+=lab(52,318,'ПРОДУКТ')+lab(408,318,'ЦЕНА')+lab(581,318,'УСЛОВИЯ')
        for i,(name,price,details) in enumerate(rows):
            y=350+i*53;b+=l(52,y-15,788,y-15)+t(52,y+15,name,21,INK,'display')+t(408,y+15,price,19,INK,'number')+t(581,y+14,details,16,MID)
        b+=r(52,793,736,64,'#ECDFCB',12)+para(69,820,'Интерьерная L указана как 2 500 на одном листе и 2 600 на другом. Уточните стоимость у студии перед оформлением.' if idx==0 else 'Даты, итоговую стоимость и доступность уточняйте у студии по телефону +7 999 477-99-93.',699,17,INK,23)
        add(slug,title,b)
    b=header('Справочник / Исходники','Библиотека студии','Для нового макета сначала выберите мастер-знак, затем иллюстрацию или фото и актуальную карточку продукта.',True)
    for y,name,desc in [(315,'assets/logos/','Полный знак, версия без фона, текстовое имя и компактная иконка для вкладки сайта.'),(425,'assets/media/','26 векторных версий материалов студии и портрет основательницы.'),(535,'templates/','Публикация, прайс и визитная карточка с редактируемым текстом.'),(645,'pages/','15 самостоятельных страниц SVG. Каждую можно открыть без интернета.')]:
        b+=l(52,y-24,788,y-24,'#866D53')+t(52,y+18,name,26,LIGHT,'display')+para(343,y+7,desc,440,18,'#E0CBB1')
    b+=r(52,746,736,92,'#513C2C',16)+t(72,783,'Камила Рамазанова · Delux Art Studio',23,LIGHT,'display')+t(72,817,'+7 999 477-99-93     ·     @delux_art_studio     ·     Москва',19,'#E6CFB2')
    add('asset-library','Библиотека исходников',b,True)
    (ROOT/'contents.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':make()
