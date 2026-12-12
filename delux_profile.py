"""Kamila's portrait and byline for the homepage and her own studio profile."""
NAME='Камила Рамазанова'
ROLE='Основательница Delux Art Studio'
TEACHING='Всё началось с моего первого опыта преподавания живописи.'
def card(prefix='',detail=False):
    tag='h1' if detail else 'p'
    src=prefix+'media/founder.webp'
    portrait=f'<img width="876" height="1280" src="{src}" alt="Камила Рамазанова" decoding="sync"'+(' fetchpriority="high">' if detail else ' loading="lazy">')
    if detail:portrait=f'<a href="{src}" data-lightbox aria-label="Открыть портрет Камилы в полном размере">{portrait}</a>'
    return f'''<div class="founder-profile-card" data-gallery><div class="profile-photo">{portrait}</div>
    <{tag} class="profile-name">{NAME}</{tag}><p class="profile-role">{ROLE}</p><span class="profile-rule" aria-hidden="true"></span></div>'''

def home():
    return f'''<section class="home-spread kamila-spread founder-profile" id="kamila" data-home-page="kamila/index.html" aria-labelledby="home-kamila-title">
    <div class="container profile-layout">
    <h2 class="profile-main-heading" id="home-kamila-title">ОБ ОСНОВАТЕЛЬНИЦЕ</h2>{card()}
    <div class="profile-story"><p>{TEACHING}</p>
    <a class="textlink" href="kamila/index.html">Моя история <span aria-hidden="true">↗</span></a></div></div></section>'''

def detail(crumbs):
    return f'''<div class="founder-profile profile-detail"><div class="container">{crumbs('Об основательнице')}</div>
    <div class="container profile-layout"><p class="profile-main-heading">ОБ ОСНОВАТЕЛЬНИЦЕ</p>{card('../',detail=True)}
    <section class="profile-story"><h2>Привет!</h2>
    <p>Я Камила, мне 18 лет, и с 16 лет я шла к своей главной мечте — открытию собственной арт-студии.</p>
    <p>{TEACHING} Когда я увидела счастливые лица учеников, которые искренне радовались своим результатам и благодарили за занятия, я поняла — это моё. Мне захотелось создать особенный творческий уголок, где каждый сможет расслабиться, отвлечься от суеты и получить море положительных эмоций.</p>
    <p>У меня два диплома об окончании художественных школ, а сейчас я получаю высшее образование по специальности «архитектор-дизайнер».</p>
    <p>Добро пожаловать в мою студию Deluxe Art — место, где рождается вдохновение! ✨</p>
    <div class="hero-actions"><a class="primary" href="../studio/index.html">Заглянуть в мастерскую</a><a class="textlink" href="../contacts/index.html">Связаться со мной</a></div></section></div></div>'''
