"""Compact homepage introductions to the blog and studio contact page."""
from delux_pages import ADDRESS, YANDEX_BUILDING_URL, studio_map
from delux_video import SLUG, TITLE


def benefits():
    items = (
        ('Подходит даже новичкам.', '<path d="M5 20c1.8-3.8 1.8-8.5 7-12m-5.8 8C1.5 10 5 4 20 3c0 11-6.2 15-12.5 12.5"/>'),
        ('Все материалы включены.', '<path d="M4 13h16l-2 7H6zm2.5 0L5 6l3-1 2.2 8M12 13l2.8-10 3 .9-2.5 9.1"/>'),
        ('Помощь мастера на каждом этапе.', '<path d="M2.5 15.5 6 13h5.3a1.7 1.7 0 0 1 0 3.4H8.5m4.2-.3 5.3-3a2 2 0 0 1 2.1 3.2l-5.6 4H7l-4.5-2M14 4l.9 2.7L18 8l-3.1 1.1L14 12l-1.1-2.9L10 8l2.9-1.3z"/>'),
        ('Готовую работу забираете домой.', '<path d="M4.5 8.5h15l1 12h-17zm4.5 1V6a3 3 0 0 1 6 0v3.5"/>'),
        ('Можно прийти с подругой или любимым человеком.', '<path d="M12 20s-8.8-5.4-8.8-11.2a4.7 4.7 0 0 1 8.8-2 4.7 4.7 0 0 1 8.8 2C20.8 14.6 12 20 12 20Z"/>'),
    )
    rows = ''.join(f'<li><svg aria-hidden="true" focusable="false" width="24" height="24" viewBox="0 0 24 24">{icon}</svg><span>{label}</span></li>'
                   for label, icon in items)
    return f'''<section class="workshop-benefits" aria-labelledby="benefits-title"><div class="container">
      <h2 id="benefits-title">Почему выбирают нас?</h2><ul>{rows}</ul></div></section>'''


def journal():
    return f'''<section id="blog" class="home-journal container" data-home-page="blog/index.html" aria-labelledby="home-journal-title">
      <div class="home-journal-heading"><h2 id="home-journal-title">Из блога студии</h2><a class="textlink" href="blog/index.html">Весь блог <span aria-hidden="true">↗</span></a></div>
      <a class="home-diary-link" href="blog/{SLUG}/index.html"><span class="home-diary-image"><img src="media/blog-video/poster.webp" alt="" width="576" height="1024" loading="lazy" decoding="async"><span class="home-diary-play" aria-hidden="true"></span></span>
      <span class="home-diary-title"><small>Видеодневник · 1:52</small><strong>{TITLE}</strong></span><span class="home-diary-arrow" aria-hidden="true">↗</span></a>
      </section>'''


def contact():
    return f'''<section id="contacts" class="home-contact" data-home-page="contacts/index.html" aria-labelledby="contact-title">
      <div class="container home-contact-inner"><div><h2 id="contact-title">Контакты</h2><address>{ADDRESS}</address>
      <a class="textlink" href="{YANDEX_BUILDING_URL}" target="_blank" rel="noopener noreferrer">Открыть в Яндекс Картах</a>
      <div class="home-contact-actions"><a href="tel:+79994779993">+7 999 477-99-93</a>
      <a class="textlink" href="contacts/index.html#booking">Запись в студию</a></div></div>
      {studio_map()}</div></section>'''
