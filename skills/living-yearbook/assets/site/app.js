'use strict'
const $ = id => document.getElementById(id)
const book = JSON.parse($('data').textContent)
document.documentElement.dataset.theme = book.theme
const enabled = name => book.modules.includes(name)
const key = 'living-yearbook/' + book.id + '/' + book.year
const words = {
  en: {skip:'Skip to content',log:'Through the year', mine:'My journey', open:'Explore the year ↓', letter:'A letter for you',
    favorite:'My favorite', liked:'Like', tie:'A close call. Pick a favorite to break the tie.', reason:'Inspired by ', prints:'Contact sheet', album:'In pictures', archive:'Archive', search:'Search stories in both languages',
    more:'Show more', none:'No matches. Try another word.', private:'On this device', poster:'My poster', download:'Download PNG', hint:'You can also press and hold the image to save it.', erase:'Clear marks', confirm:'Clear your marks for this book?',
    back:'Back to the cover ↑', there:'I was there', saved:'Save', next:'Next month →', prev:'← Previous month',
    right:'More →', left:'← Back', close:'Close', empty:'Open a story and save a moment to begin.',
    blocked:'Storage is unavailable. Marks last until this page closes.', edition:'Field notes', timeline:'Stories'},
  zh: {skip:'跳到正文',log:'时光长廊', mine:'我的旅程', open:'翻开年鉴 ↓', letter:'给你的一封信',
    favorite:'年度挚爱', liked:'喜欢', tie:'两种倾向很接近，试着选一篇年度挚爱吧。', reason:'来自你的选择 · ', prints:'影像手记', album:'主题相册', archive:'档案馆', search:'搜索中英文标题或正文',
    more:'查看更多', none:'没找到这段回忆，试试其他关键词。', private:'仅在这台设备上', poster:'生成年度海报', download:'下载 PNG', hint:'也可以长按图片保存。', erase:'清空标记', confirm:'清空这本年鉴的在场、收藏、喜欢和年度挚爱？',
    back:'回到封面 ↑', there:'我在场', saved:'收藏', next:'下月 →', prev:'← 上月',
    right:'继续 →', left:'← 往前', close:'关闭', empty:'翻开一篇故事，收藏一个瞬间，开始你的旅程。',
    blocked:'当前无法使用本地存储，标记仅在本次打开期间有效。', edition:'年度手记', timeline:'故事'}
}
let locale = navigator.language.startsWith('zh') ? 'zh' : 'en'
let marks = Object.create(null), blocked = false
try {
  const previous = JSON.parse(localStorage.getItem(key) || '{}')
  for (const event of book.events) {
    const flags = previous?.[event.id]
    if (flags && typeof flags === 'object') marks[event.id] = {there:flags.there===true, saved:flags.saved===true,liked:flags.liked===true,favorite:flags.favorite===true}
  }
} catch { blocked = true }
const text = obj => obj[locale]
const word = id => words[locale][id]
const months = [...new Set(book.events.map(e => e.date.slice(5,7)))]
let current = 0
const rail = $('rail')
const dialog = document.querySelector('dialog')
const motion = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'
function element(tag, value = '') {
  const node = document.createElement(tag)
  node.textContent = value
  return node
}
function button(label, action, pressed) {
  const node = element('button', label)
  node.onclick = action
  if (pressed !== undefined) node.setAttribute('aria-pressed', String(pressed))
  return node
}
function picture(event) {
  if (!event.image) {
    const fallback = element('div', event.date.slice(5).replace('-', ' · '))
    fallback.className = 'type'
    return fallback
  }
  const img = element('img')
  img.width = event.width
  img.height = event.height
  img.src = event.image
  img.alt = text(event.alt)
  return img
}
function save() {
  try { localStorage.setItem(key, JSON.stringify(marks)) } catch { blocked = true }
  journey()
}
function detail(event) {
  const copy = element('div')
  const title = element('h2', text(event.title))
  title.id = 'story'
  copy.append(element('small', event.date), title, element('p', text(event.body)))
  if (enabled('journey')) for (const flag of ['there','saved','liked','favorite']) {
    const control = button(word(flag), () => {
      const state = marks[event.id] ??= {}
      const value = !state[flag]
      if (flag === 'favorite') Object.values(marks).forEach(m => m.favorite = false)
      state[flag] = value
      control.setAttribute('aria-pressed', String(state[flag]))
      save()
    }, !!marks[event.id]?.[flag])
    copy.append(control)
  }
  dialog.querySelector('article').replaceChildren(picture(event), copy)
  dialog.showModal()
  dialog.scrollTop = 0
}
function monthLabel(index) {
  const m = +months[index]
  return locale === 'zh' ? m + '月' : new Date(2000,m-1,1).toLocaleString('en',{month:'short'})
}
const season = m => m<3 || m===12 ? 'winter' : m<6 ? 'spring' : m<9 ? 'summer' : 'autumn'
function showMonth(index) {
  if (index < 0 || index >= months.length) return
  current = index
  $('log').dataset.season = season(+months[current])
  Array.from($('months').children).forEach((b,i) => b.setAttribute('aria-pressed', String(i===index)))
  const active = $('months').children[index]
  $('months').scrollLeft = active.offsetLeft - $('months').offsetLeft - 24
  rail.replaceChildren()
  for (const event of book.events.filter(e => e.date.slice(5,7) === months[index])) {
    const card = button('', () => detail(event))
    card.className = 'card'
    card.append(picture(event), element('small', event.date.slice(5).replace('-', ' / ')),
      document.createTextNode(text(event.title)))
    rail.append(card)
  }
  rail.scrollLeft = 0
  $('chapter').textContent = book.year + '  /  ' + monthLabel(current)
  arrows()
}
const atEnd = () => rail.scrollWidth - rail.scrollLeft - rail.clientWidth <= 3
function arrows() {
  $('back').disabled = current === 0 && rail.scrollLeft <= 3
  $('forward').disabled = current === months.length-1 && atEnd()
  $('forward').textContent = word(atEnd() && !$('forward').disabled ? 'next' : 'right')
  $('back').textContent = word(rail.scrollLeft <= 3 && current ? 'prev' : 'left')
}
function step(direction) {
  if (direction > 0 ? atEnd() : rail.scrollLeft <= 3) showMonth(current+direction)
  else rail.scrollBy({left: direction * rail.firstElementChild.offsetWidth, behavior:motion()})
}
$('back').onclick = () => step(-1)
$('forward').onclick = () => step(1)
rail.addEventListener('scroll',arrows,{passive:true})
window.addEventListener('resize',arrows)
let touch
rail.addEventListener('touchstart',e => {
  touch = atEnd() && e.touches.length===1 ? e.touches[0] : null
},{passive:true})
rail.addEventListener('touchcancel',() => { touch = null })
rail.addEventListener('touchend',e => {
  if (!touch) return
  const p = e.changedTouches[0]
  const dx = touch.clientX-p.clientX
  if (dx > 54 && dx > 1.6*Math.abs(touch.clientY-p.clientY) && atEnd()) showMonth(current+1)
  touch = null
},{passive:true})
let lastWheel = -Infinity, extra = 0, armed = false
rail.addEventListener('wheel',e => {
  if (e.ctrlKey || Math.abs(e.deltaX) <= Math.abs(e.deltaY)*1.5) return
  const now = performance.now()
  if (now-lastWheel > 180) { armed = atEnd(); extra = 0 }
  lastWheel = now
  if (e.deltaX < 0 || !atEnd()) { armed = false; return }
  if (e.cancelable) e.preventDefault()
  if (armed && (extra += e.deltaX*(e.deltaMode ? 16 : 1)) >= 64) {
    armed = false
    showMonth(current+1)
  }
},{passive:false})
function selection() {
  return book.events.filter(e => Object.values(marks[e.id] || {}).some(Boolean))
}
function journey() {
  const kept = selection()
  const attended = kept.filter(e => marks[e.id].there).length
  const saved = kept.filter(e => marks[e.id].saved).length
  const count = new Set(kept.map(e => e.date.slice(0,7))).size
  $('recap').textContent = !kept.length ? word('empty') : locale==='zh'
    ? '在场 '+attended+' 次 · 收藏 '+saved+' 篇 · 走过 '+count+' 个月'
    : attended+' attended · '+saved+' saved · '+count+' '+(count===1?'month':'months')
  $('notice').textContent = blocked ? word('blocked') : ''
  $('kept').replaceChildren(...kept.map(e => {
    const control = button('', () => detail(e))
    if (e.image) {
      const thumb = picture(e)
      thumb.loading = 'lazy'
      thumb.alt = ''
      control.append(thumb)
    }
    control.append(element('span', text(e.title)))
    return control
  }))
  const identity = $('identity')
  identity.replaceChildren()
  const match = matchPersona(book,marks)
  if (match?.tie) identity.textContent = word('tie')
  else if (match) {
    if (match.type.image) {
      const img = element('img')
      img.width = match.type.width
      img.height = match.type.height
      img.src = match.type.image
      img.alt = text(match.type.name)
      identity.append(img)
    }
    identity.append(element('h3',text(match.type.name)),element('p',text(match.type.description)),
      element('small',word('reason')+match.reasons.slice(0,2).map(r=>text(r.event.title)).join(' · ')))
  }
  $('ratio').hidden = $('poster').hidden = $('erase').hidden = !kept.length
}
$('erase').onclick = () => {
  if (confirm(word('confirm'))) { marks = Object.create(null); save() }
}
$('poster').onclick = async () => {
  const match = matchPersona(book, marks)
  const chosen = selection().sort((a,b) => Number(!!marks[b.id].favorite)-Number(!!marks[a.id].favorite)).slice(0,7)
  const cover = new Image()
  const image = match?.type?.image || chosen.find(e=>e.image)?.image
  if (image && !location.protocol.startsWith('file')) {
    cover.src = image
    await cover.decode().catch(()=>{})
  }
  if (dialog.open) return
  const canvas = element('canvas')
  canvas.width = 1080
  canvas.height = $('ratio').value==='9:16' ? 1920 : 1440
  const ctx = canvas.getContext('2d')
  const palette = {sprint:['#231b40','#ffed84'],cyanotype:['#082e78','#aedee2'],sleeve:['#291137','#d4bdff']}
  const [ink, accent] = palette[book.theme] || ['#282138','#ffc691']
  ctx.fillStyle = ink
  ctx.fillRect(0,0,1080,canvas.height)
  function line(value,y,size,color='#fff4de') {
    ctx.font = size+'px Georgia, serif'
    ctx.fillStyle = color
    while (size > 32 && ctx.measureText(value).width > 920) ctx.font = (--size)+'px Georgia, serif'
    if (ctx.measureText(value).width > 920) {
      const chars = Array.from(value).slice(0,120)
      while (chars.length && ctx.measureText(chars.join('')+'…').width > 920) chars.pop()
      value = chars.join('')+'…'
    }
    ctx.fillText(value,80,y)
  }
  line(text(book.title),150,75)
  line(book.year+'  /  '+(match?.type ? text(match.type.name) : word('mine')),245,54,accent)
  const spacing = Math.min(113,Math.floor((canvas.height - 810)/chosen.length))
  const height = canvas.height - 560 - chosen.length*spacing
  const offset = cover.naturalWidth ? height : Math.floor(height/2)
  if (cover?.naturalWidth && height > 120) {
    const crop = Math.min(cover.naturalHeight,cover.naturalWidth*height/920)
    const width = crop*920/height
    if (match?.type?.image || ['sleeve','sprint'].includes(book.theme)) {
      const side = Math.min(height,920)
      const scale = side / Math.max(cover.naturalWidth,cover.naturalHeight)
      const w = cover.naturalWidth * scale, h = cover.naturalHeight * scale
      ctx.drawImage(cover,540-w/2,315+(height-h)/2,w,h)
    } else ctx.drawImage(cover,(cover.naturalWidth-width)*.5,(cover.naturalHeight-crop)/2,
      width,crop,80,315,920,height)
  }
  chosen.forEach((e,i) => {
    line(e.date.slice(5),370+offset+i*spacing,28,accent)
    line(text(e.title),418+offset+i*spacing,spacing < 105 ? 40 : 46)
  })
  line($('recap').textContent,canvas.height-90,39)
  const link = element('a',word('download'))
  link.className = 'action'
  link.download = book.id+'-'+book.year+'.png'
  const preview = element('img')
  preview.className = 'poster'
  preview.alt = text(book.title)+' · '+$('recap').textContent
  preview.src = link.href = canvas.toDataURL()
  const copy = element('div')
  const title = element('h2', word('poster'))
  title.id = 'story'
  copy.append(title,link,element('p',word('hint')))
  dialog.querySelector('article').replaceChildren(preview, copy)
  dialog.showModal()
  dialog.scrollTop = 0
}
let limit = 12
function results() {
  const q = $('find').value.trim().toLocaleLowerCase()
  const hits = book.events.filter(e => [e.date, ...Object.values(e.title), ...Object.values(e.body)]
    .some(value => value.toLocaleLowerCase().includes(q)))
  const rows = hits.slice(0,limit).map(e => {
    const entry = button('', () => detail(e))
    entry.append(element('small', e.date),element('span',text(e.title)),element('span','↗'))
    return entry
  })
  $('matches').replaceChildren(...rows)
  if (!rows.length) $('matches').textContent = word('none')
  $('more').hidden = hits.length <= limit
}
$('find').oninput = () => { limit = 12; results() }
$('more').onclick = () => { limit += 12; results() }
function extras() {
  $('archive').hidden = !enabled('archive')
  if (enabled('archive')) results()
  const images = book.events.filter(e => e.image)
  $('album').hidden = !enabled('album') || !images.length
  if (!$('album').hidden) {
    $('gallery').replaceChildren(...images.map(e => {
      const card = button('', () => detail(e))
      const photo = picture(e)
      photo.loading = 'lazy'
      card.append(photo, element('span',text(e.title)))
      return card
    }))
  }
}
function render() {
  document.documentElement.lang = locale
  document.title = text(book.title)+' · '+book.year
  document.querySelectorAll('[data-key]').forEach(n => n.textContent = word(n.dataset.key))
  $('home').textContent = '✦ '+book.year
  $('lang').textContent = locale==='en'?'中文':'EN'
  const edition = {sleeve:['唱片手记','Liner notes'],cyanotype:['蓝晒手记','Cyanotypes'],sprint:['赛季回顾','Season recap']}
  $('edition').textContent = edition[book.theme]?.[locale==='zh'?0:1] || word('edition')
  document.querySelector('h1').textContent = text(book.title)
  document.querySelector('details').hidden = !enabled('letter')
  $('letter').textContent = book.letter ? text(book.letter) : ''
  $('mine').hidden = document.querySelector('a[href="#mine"]').hidden = !enabled('journey')
  if (book.guide) {
    const img = picture(book.guide)
    img.className = 'guide'
    $('home').prepend(img)
  }
  extras()
  if (enabled("wall")) mountWall()
  const hero = picture(book.events[0])
  if (hero.tagName === 'IMG') hero.fetchPriority = 'high'
  $('hero').replaceChildren(hero)
  const collection = book.events.filter(e => e.image)
  const turn = $('turn')
  const actions = {sleeve:['换一张唱片','Change record'],cyanotype:['翻看下一张','Next print'],sprint:['下一棒','Pass the baton']}
  const caption = actions[book.theme]
  turn.hidden = !caption || collection.length < 2 || !book.events[0].image
  if (!turn.hidden) {
    let index = 0
    const label = () => turn.textContent = caption[locale==='zh'?0:1]+'   '+(index+1)+' / '+collection.length
    label()
    turn.onclick = () => {
      index = (index+1) % collection.length
      const photo = picture(collection[index])
      photo.className = 'new-print'
      $('hero').replaceChildren(photo)
      label()
    }
  }
  $('close').setAttribute('aria-label',word('close'))
  $('numbers').replaceChildren(...book.numbers.map(item => {
    const block = element('div')
    block.className = 'stat'
    const number = element('strong', item.value)
    number.style.fontSize = Math.min(1, 2.25/String(item.value).length)+'em'
    block.style.fontSize = 'min(32vw, 480px)'
    block.append(number,element('p',text(item.caption)))
    if (motion() === 'smooth' && 'IntersectionObserver' in window) {
      const once = new IntersectionObserver(entries => {
        if (!entries[0].isIntersecting) return
        once.disconnect()
        number.classList.add('arrive')
      })
      once.observe(block)
    }
    return block
  }))
  $('months').replaceChildren(...months.map((m,i) => button(monthLabel(i),() => showMonth(i))))
  rail.setAttribute('aria-label',word('timeline'))
  const position = rail.scrollLeft
  showMonth(current)
  rail.scrollLeft = position
  journey()
}
$('lang').onclick = () => { locale = locale==='en'?'zh':'en'; render() }
render()
