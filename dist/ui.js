// Display controls for the Делюкс Арт studio preview. All state stays in this page.
(() => {
  function init() {
    const root = document.documentElement
    root.classList.add('delux-js')
    const languageSwitch = document.querySelector('[data-language-switch]')
    if (languageSwitch) {
      const keepSection = () => { languageSwitch.hash = location.hash }
      keepSection()
      window.addEventListener('hashchange', keepSection)
    }
    const studioAlbums = new WeakMap()
    for (const album of document.querySelectorAll('[data-studio-album]')) {
      const entries = Array.from(album.querySelectorAll('[data-album-list] a'))
      const link = album.querySelector('.studio-album-image')
      const img = link?.querySelector('img')
      const controls = album.querySelector('.studio-album-controls')
      if (entries.length < 2 || !img || !controls) continue
      let position = 0
      function show(n) {
        position = (n + entries.length) % entries.length
        const entry = entries[position]
        const caption = entry.textContent.trim()
        link.href = entry.href
        link.setAttribute('aria-label', 'Рассмотреть фото «' + caption + '»')
        img.alt = entry.dataset.description || caption
        img.src = entry.href
        album.querySelector('[data-album-caption]').textContent = caption
        album.querySelector('[data-album-count]').textContent = (position + 1) + ' / ' + entries.length
      }
      controls.hidden = false
      album.querySelector('[data-album-prev]').addEventListener('click', () => show(position - 1))
      album.querySelector('[data-album-next]').addEventListener('click', () => show(position + 1))
      album.addEventListener('keydown', event => {
        if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return
        const destination = {ArrowLeft: position - 1, ArrowRight: position + 1, Home: 0, End: entries.length - 1}[event.key]
        if (typeof destination !== 'number') return
        event.preventDefault()
        show(destination)
      })
      studioAlbums.set(album, {entries, show, position: () => position})
    }
    const header = document.querySelector('.masthead')
    function updateHeader() {
      if (header) header.toggleAttribute('data-scrolled',window.scrollY > 24)
    }
    updateHeader()
    window.addEventListener('scroll',updateHeader,{passive:true})
    const film = document.getElementById('studio-diary')
    if (film) {
      const sound = document.getElementById('studio-diary-audio')
      let activePlayer = film
      for (const player of [film,sound].filter(Boolean)) {
        player.addEventListener('play', () => {
          activePlayer = player
          const other = player === film ? sound : film
          other?.pause()
        })
      }
      document.querySelectorAll('button[data-seek]').forEach(control => {
        control.addEventListener('click', () => {
          const position = Number(control.dataset.seek)
          if (!Number.isFinite(position)) return
          const player = activePlayer
          const jump = () => { player.currentTime = position }
          if (player.readyState >= 1) jump()
          else { player.addEventListener('loadedmetadata',jump,{once:true}); player.load() }
          player.scrollIntoView({block:'center'})
          player.focus({preventScroll:true})
        })
      })
    }
    const menuButton = document.querySelector('[data-menu]')
    const nav = document.getElementById('main-nav')
    const small = matchMedia('(max-width: 1099px)')
    let menuOpen = false
    function menuPosition() {
      if (!nav || !menuButton || !menuOpen) return
      const bar = menuButton.closest('header') || menuButton
      const bottom = Math.max(0, Math.round(bar.getBoundingClientRect().bottom))
      nav.style.setProperty('--delux-menu-top', bottom + 'px')
    }
    function menu(show, focus = false) {
      if (!menuButton || !nav) return
      menuOpen = small.matches && show
      menuButton.setAttribute('aria-controls', nav.id)
      menuButton.setAttribute('aria-expanded', String(menuOpen))
      menuButton.setAttribute('aria-label', menuOpen ? 'Закрыть меню' : 'Открыть меню')
      nav.toggleAttribute('data-menu-open', menuOpen)
      menuPosition()
      if (focus) menuButton.focus({preventScroll:true})
    }
    if (nav && menuButton) {
      menu(false)
      menuButton.addEventListener('click', event => {
        menu(!menuOpen)
        if (menuOpen && event.detail === 0) nav.querySelector('a[href]')?.focus({preventScroll:true})
      })
      menuButton.addEventListener('keydown', event => {
        if (menuOpen && event.key === 'Tab' && !event.shiftKey) {
          event.preventDefault()
          nav.querySelector('a[href]')?.focus({preventScroll:true})
        }
      })
      nav.addEventListener('click', e => { if (e.target.closest('a')) menu(false) })
      document.addEventListener('focusin', e => {
        if (menuOpen && !menuButton.contains(e.target) && !nav.contains(e.target)) menu(false)
      })
      document.addEventListener('click', e => {
        if (menuOpen && !menuButton.contains(e.target) && !nav.contains(e.target)) menu(false)
      })
      document.addEventListener('keydown', e => {
        if (menuOpen && e.key === 'Escape') { e.preventDefault(); menu(false, true) }
      })
      small.addEventListener('change', () => menu(false))
      window.addEventListener('resize', menuPosition, {passive:true})
      window.addEventListener('scroll', menuPosition, {passive:true})
    }
    for (const catalog of document.querySelectorAll('[data-catalog]')) {
      const inside = selector => [...catalog.querySelectorAll(selector)].filter(el => el.closest('[data-catalog]') === catalog)
      const buttons = inside('[data-filter]')
      const cards = inside('[data-category]')
      if (!buttons.length) continue
      const status = document.createElement('span')
      status.className = 'delux-sr-only'
      status.setAttribute('role','status')
      catalog.append(status)
      function filter(value, announce) {
        let count = 0
        for (const item of cards) {
          const tags = item.dataset.category.split(/[\s,]+/)
          item.hidden = value !== 'all' && !tags.includes(value)
          if (!item.hidden) count++
        }
        for (const b of buttons) {
          b.setAttribute('aria-pressed', String(b.dataset.filter === value))
          b.classList.toggle('is-active', b.dataset.filter === value)
        }
        if (announce) status.textContent = 'Количество показанных форматов — ' + count
      }
      filter(buttons.find(b=>b.getAttribute('aria-pressed')==='true')?.dataset.filter || 'all',false)
      buttons.forEach(b => b.addEventListener('click', e => { e.preventDefault(); filter(b.dataset.filter,true) }))
      buttons.forEach((b, index) => b.addEventListener('keydown', e => {
        if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return
        const next = {ArrowRight: (index + 1) % buttons.length, ArrowLeft: (index + buttons.length - 1) % buttons.length,
                      Home: 0, End: buttons.length - 1}[e.key]
        if (next === undefined) return
        e.preventDefault()
        buttons[next].focus()
        filter(buttons[next].dataset.filter,true)
      }))
    }

    const dialog = document.createElement('dialog')
    dialog.className = 'delux-dialog'
    dialog.setAttribute('aria-labelledby','delux-dialog-title')
    document.body.append(dialog)
    let opener, items = [], index = 0
    const closeButton = () => '<button class="delux-close" type="button" data-dialog-close aria-label="Закрыть окно">×</button>'
    function open(trigger, first = '[data-dialog-close]') {
      opener = trigger
      menu(false)
      if (!dialog.open) dialog.showModal()
      root.classList.add('delux-dialog-visible')
      dialog.querySelector(first)?.focus({preventScroll:true})
    }
    const offerings = {
      'Интерьерная живопись':['Интерьерная M','Интерьерная L','Интерьерная PRO'],
      'Ароматические свечи':['Свечи M','Десертные свечи S','Десертные свечи M'],
      'Живопись акрилом':['Акрил M','Акрил L'],
      'Правополушарное рисование':['Правополушарие M','Правополушарие L','Правополушарие PRO'],
      'Арт-вечеринки':['Арт-вечеринка','Свидание','Девичник','Детский праздник']
    }
    function inquiry(trigger) {
      items = []
      dialog.className = 'delux-dialog delux-inquiry delux-booking'
      dialog.innerHTML = closeButton() + `
        <p class="delux-dialog-label">Delux Art Studio</p>
        <h2 id="delux-dialog-title">Запись на мастер-класс</h2>
        <p class="booking-preview" id="booking-note">Предварительный просмотр формы. Данные не отправляются и не сохраняются. Для записи <a href="tel:+79994779993">позвоните в студию</a>.</p>
        <form method="dialog" autocomplete="off" aria-describedby="booking-note">
          <label>Имя<input id="booking-person" type="text" maxlength="100" placeholder="Как к вам обращаться?"></label>
          <label>Телефон<input type="tel" inputmode="tel" maxlength="30" placeholder="+7 999 000-00-00"></label>
          <label class="booking-wide">Мастер-класс<select id="booking-workshop"><option value="">Выберите мастер-класс</option></select></label>
          <label class="booking-wide">Желаемая дата <small>необязательно</small><input type="date"></label>
          <button type="button" class="booking-send booking-wide" disabled>Отправить заявку</button>
        </form>
        <div class="booking-contacts"><p>Для записи свяжитесь с основательницей студии Камилой Рамазановой.</p>
          <a href="tel:+79994779993">+7 999 477-99-93</a>
          <a href="https://www.instagram.com/delux_art_studio/" target="_blank" rel="noopener noreferrer">@delux_art_studio</a></div>`
      const selected = trigger.dataset.inquiry?.trim() || document.querySelector('.dc-detail .dc-detail-copy h1')?.textContent.trim()
      const select = dialog.querySelector('#booking-workshop')
      for (const [category, products] of Object.entries(offerings)) {
        const group = document.createElement('optgroup')
        group.label = category
        if (selected === category) {
          group.append(new Option(category + ' · формат не выбран', category, false, true))
        }
        for (const product of products) group.append(new Option(product, product, false, product === selected))
        select.append(group)
      }
      if (selected && [...select.options].some(option => option.value === selected)) select.value = selected
      dialog.querySelector('form').addEventListener('submit', event => event.preventDefault())
      open(trigger)
    }
    function updatePhoto(step = 0) {
      if (!items.length) return
      index = (index + step + items.length) % items.length
      const a = items[index]
      const caption = a.dataset.description || a.querySelector('img')?.alt || a.getAttribute('aria-label') || 'Работа студии'
      const img = dialog.querySelector('.delux-viewer-img')
      img.src = a.href
      img.alt = caption
      dialog.querySelector('.delux-viewer-caption').textContent = caption
      dialog.querySelector('.delux-viewer-count').textContent = (index + 1) + ' / ' + items.length
    }
    function lightbox(trigger) {
      const gallery = trigger.closest('[data-gallery]') || document
      const album = studioAlbums.get(gallery)
      items = album ? album.entries : [...gallery.querySelectorAll('a[data-lightbox][href]')].filter(a => !a.closest('[hidden]'))
      index = album ? album.position() : items.indexOf(trigger)
      if (index < 0) return
      dialog.className = 'delux-dialog delux-viewer'
      dialog.innerHTML = '<div class="delux-viewer-head"><span class="delux-dialog-label" id="delux-dialog-title">Галерея студии</span>' + closeButton() +
        '</div><img class="delux-viewer-img" alt=""><div class="delux-viewer-foot">' +
        '<div aria-live="polite" aria-atomic="true"><p class="delux-viewer-caption"></p><small class="delux-viewer-count"></small></div>' +
        '<div class="delux-viewer-controls"><button type="button" data-prev aria-label="Предыдущее фото">‹</button><button type="button" data-next aria-label="Следующее фото">›</button></div></div>'
      if (items.length < 2) dialog.querySelector('.delux-viewer-controls').hidden = true
      updatePhoto()
      open(trigger)
    }
    document.addEventListener('click', e => {
      const trigger = e.target.closest('a[data-lightbox],[data-inquiry]')
      if (!trigger || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return
      e.preventDefault()
      if (trigger.matches('a[data-lightbox]')) lightbox(trigger)
      else inquiry(trigger)
    })
    dialog.addEventListener('click', e => {
      if (e.target.closest('[data-dialog-close]')) dialog.close()
      else if (e.target.closest('[data-prev]')) updatePhoto(-1)
      else if (e.target.closest('[data-next]')) updatePhoto(1)
      else if (e.target === dialog) {
        const r = dialog.getBoundingClientRect()
        if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close()
      }
    })
    dialog.addEventListener('keydown', e => {
      if (items.length && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) {
        e.preventDefault()
        updatePhoto(e.key === 'ArrowLeft' ? -1 : 1)
      }
    })
    dialog.addEventListener('close', () => {
      if (items.length && opener) {
        const album = studioAlbums.get(opener.closest('[data-studio-album]'))
        if (album && album.entries === items && album.position() !== index) album.show(index)
      }
      root.classList.remove('delux-dialog-visible')
      opener?.focus({preventScroll:true})
      items = []
      dialog.replaceChildren()
    })
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',init,{once:true})
  else init()
})()
