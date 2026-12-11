"""Compact homepage introductions to the blog and studio contact page."""
from delux_pages import ADDRESS
from delux_video import SLUG, TITLE


def journal():
    return f'''<section id="blog" class="home-journal container" data-home-page="blog/index.html" aria-labelledby="home-journal-title">
      <div class="home-journal-heading"><h2 id="home-journal-title">Из блога студии</h2><a class="textlink" href="blog/index.html">Весь блог <span aria-hidden="true">↗</span></a></div>
      <a class="home-diary-link" href="blog/{SLUG}/index.html"><span class="home-diary-image"><img src="media/blog-video/poster.webp" alt="" width="576" height="1024" loading="lazy" decoding="async"><span class="home-diary-play" aria-hidden="true"></span></span>
      <span class="home-diary-title"><small>Видеодневник · 1:52</small><strong>{TITLE}</strong></span><span class="home-diary-arrow" aria-hidden="true">↗</span></a>
      </section>'''


def contact():
    return f'''<section id="contacts" class="home-contact" data-home-page="contacts/index.html" aria-labelledby="contact-title">
      <div class="container home-contact-inner"><div class="home-contact-address"><h2 id="contact-title">Контакты</h2><address>{ADDRESS}</address></div>
      <div class="home-contact-actions"><a href="tel:+79994779993">+7 999 477-99-93</a>
      <a class="textlink" href="contacts/index.html#map">Контакты и карта <span aria-hidden="true">↗</span></a></div></div></section>'''
