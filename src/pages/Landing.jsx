import { useState, useEffect, useRef } from 'react'
import { dbFail } from '../errorReporter.js'
import { Link, useNavigate } from 'react-router-dom'
import { useTheme } from '../hooks/useTheme'
import { APP_VERSION } from '../version.js'
import { getAdminServices, getUpcomingFreeSlots, subscribeApprovedReviews } from '../firebase/db'
import { parseYMD, getDayName, getMonthShort, formatDateYMD } from '../utils/date'
import PushBanner from './cabinet/PushBanner'
import './Landing.css'

const REVIEWS_URL = 'https://europe-west1-id4drive-booking-44182.cloudfunctions.net/getGoogleReviews'

// Та сама палітра, що й у виборі кольору послуги в адмінці (colorId) —
// бабл ціни на лендингу тонується в колір, обраний для послуги там.
const SERVICE_COLORS = {
  green: '#7ed957', yellow: '#f7c948', blue: '#5b9bff', purple: '#c084fc',
  red: '#ff5a3c', teal: '#2dd4bf', pink: '#f472b6', orange: '#fb923c',
  indigo: '#818cf8', lime: '#a3e635',
}
const colorOfService = (colorId) => SERVICE_COLORS[colorId] || SERVICE_COLORS.green

// Підпис дня для тизера найближчих вільних місць — "Сьогодні"/"Завтра"/скорочена назва дня.
function slotDayLabel(dateStr) {
  const today = new Date()
  const tomorrow = new Date(today); tomorrow.setDate(tomorrow.getDate() + 1)
  if (dateStr === formatDateYMD(today)) return 'Сьогодні'
  if (dateStr === formatDateYMD(tomorrow)) return 'Завтра'
  return getDayName(parseYMD(dateStr).getDay())
}

// Коротка дата для тизера найближчих вільних місць — "13 вер".
function slotDateShort(dateStr) {
  const d = parseYMD(dateStr)
  return `${d.getDate()} ${getMonthShort(d.getMonth())}`
}

const STATIC_REVIEWS = [
  { name: 'Пшик Вероніка', initials: 'ПВ', color: 'linear-gradient(165deg,#c084fc,#7c3aed)', date: '21 січня 2026', text: 'Дякую дуже Олександру за професіоналізм, холодний розум, спокій та супер класне навчання! Навчалась з нуля, здала практику з другого разу. Завдячую вам! ☺️' },
  { name: 'Ірина', initials: 'ІР', color: 'linear-gradient(165deg,#ff7a5c,#ff5a3c)', date: '9 квітня 2026', text: 'Олександр, дуже Вам дякую за кожен урок! За кожне пояснення! За спокійну атмосферу! Доходило не зразу, але завдяки вашим зусиллям — я здала!' },
  { name: 'Ірина Леснік', initials: 'ІЛ', color: 'linear-gradient(165deg,#2dd4bf,#0d9488)', date: '6 лютого 2026', text: 'Олександре, щиро дякую вам за урок водіння! Дуже приємно навчатися з таким спокійним, уважним і підтримуючим інструктором. Завдяки вам з\'являється впевненість за кермом і бажання рухатися далі. Дякую за терпіння, пояснення й позитивну атмосферу — це дуже цінно' },
  { name: 'Марчук Вікторія', initials: 'МВ', color: 'linear-gradient(165deg,#fb923c,#ea580c)', date: '3 лютого 2026', text: 'Чудовий інструктор. Все чітко та зрозуміло пояснює. Дуже ввічливий' },
  { name: 'Лящинська Світлана', initials: 'ЛС', color: 'linear-gradient(165deg,#5b9bff,#2563eb)', date: '10 лютого 2026', text: 'Благодаря Вам, сегодня у меня на 0,001% лучше получилось, и я стала чуть меньше бояться' },
]

const AVATAR_COLORS = [
  'linear-gradient(165deg,#ff7a5c,#ff5a3c)',
  'linear-gradient(165deg,#fb923c,#ea580c)',
  'linear-gradient(165deg,#5b9bff,#2563eb)',
  'linear-gradient(165deg,#c084fc,#7c3aed)',
  'linear-gradient(165deg,#2dd4bf,#0d9488)',
]

function initials(name) {
  return (name || '').split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
}

function starsStr(rating) {
  return '★'.repeat(rating) + '☆'.repeat(5 - rating)
}

function reviewDateShort(ts) {
  const d = new Date(ts)
  return `${d.getDate()} ${getMonthShort(d.getMonth())} ${d.getFullYear()}`
}

// Блоки лендингу "збираються" з дрібної мозаїчної плитки при прокрутці:
// поверх контенту лежить сітка маленьких плиток кольору фону, які по черзі
// (діагональною хвилею) ховаються, відкриваючи вже повністю відрендерений
// контент під собою. IntersectionObserver вмикає це один раз.
const REVEAL_COLS = 10
const REVEAL_ROWS = 6
const REVEAL_TILES = Array.from({ length: REVEAL_COLS * REVEAL_ROWS }, (_, i) => ({
  key: i,
  delay: (Math.floor(i / REVEAL_COLS) + (i % REVEAL_COLS)) * 28,
}))

function Reveal({ children }) {
  const ref = useRef(null)
  const [inView, setInView] = useState(false)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setInView(true); io.disconnect() }
    }, { threshold: 0.15, rootMargin: '0px 0px -60px 0px' })
    io.observe(el)
    return () => io.disconnect()
  }, [])
  return (
    <div ref={ref} className="reveal">
      {children}
      <div className={`reveal-tiles${inView ? ' reveal-in' : ''}`} aria-hidden="true">
        {REVEAL_TILES.map(t => (
          <div key={t.key} className="reveal-tile" style={{ transitionDelay: `${t.delay}ms` }} />
        ))}
      </div>
    </div>
  )
}

// 14 фото автошколи поділені на 3 НЕПЕРЕТИННІ набори — по одному на слот.
// Це гарантує, що те саме фото фізично не може з'явитись у двох картках
// одночасно (набори не перетинаються), а не просто малоймовірно.
const HERO_PHOTO_ORDER_A = [6, 9, 2, 4, 7]
const HERO_PHOTO_ORDER_B = [13, 5, 3, 14, 11]
const HERO_PHOTO_ORDER_C = [8, 1, 10, 12]
const HERO_PHOTO_SECONDS = 3.4 // тривалість показу одного фото в слоті

function PhotoCollageSlot({ order, phase, className }) {
  const duration = order.length * HERO_PHOTO_SECONDS
  // Вікно "показано" має дорівнювати рівно 1/N слоту (гарантована суцільна
  // естафета без пропусків і без напливу одне на одне) — тому клас із
  // ключовими кадрами обирається саме під кількість фото в цьому слоті.
  const animName = `hp-blur-dissolve-${order.length}`
  return (
    <div className={`hp-slot ${className}`}>
      {order.map((num, i) => (
        <div
          key={num}
          className="hp-layer"
          style={{
            backgroundImage: `url(/hero/hero-${String(num).padStart(2, '0')}.jpg)`,
            animationName: animName,
            animationDuration: `${duration}s`,
            animationDelay: `${-(i * HERO_PHOTO_SECONDS) + phase}s`,
          }}
        />
      ))}
    </div>
  )
}

// Місце зустрічі з картою. На ПК (від 1200 px) стоїть у шапці праворуч, на вужчих екранах — перед контактами.
function MeetingMap({ className }) {
  return (
    <section className={`lsection ${className}`}>
      <div className="lsection-title">Як доїхати</div>
      <h2>Місце зустрічі</h2>
      <div className="map-card">
        <iframe
          className="map-iframe"
          src="https://www.google.com/maps?q=Верховинна+44,+Київ&output=embed"
          loading="lazy"
          referrerPolicy="no-referrer-when-downgrade"
          title="Карта"
        ></iframe>
        <div className="map-overlay">
          <div className="map-overlay-row">
            <div className="map-pin">📍</div>
            <div>
              <div className="contact-label">Адреса</div>
              <div className="contact-val">Київ, вул. Верховинна, 44</div>
            </div>
          </div>
          <a href="https://www.google.com/maps/dir/?api=1&destination=Верховинна+44,+Київ" target="_blank" rel="noreferrer" className="map-route-btn">🧭 Прокласти маршрут</a>
        </div>
      </div>
    </section>
  )
}

const WIDE = '(min-width: 1200px)'
function useWide() {
  const [wide, setWide] = useState(() => window.matchMedia(WIDE).matches)
  useEffect(() => {
    const mq = window.matchMedia(WIDE)
    const on = () => setWide(mq.matches)
    mq.addEventListener?.('change', on)
    return () => mq.removeEventListener?.('change', on)
  }, [])
  return wide
}

export default function Landing({ user, profile }) {
  const wide = useWide()
  useTheme()
  const nav = useNavigate()
  const [reviews, setReviews] = useState([])
  const [appReviews, setAppReviews] = useState([])
  const [termsOpen, setTermsOpen] = useState(false)
  const [services, setServices] = useState([])
  const [upcomingSlots, setUpcomingSlots] = useState([])
  const [installPrompt, setInstallPrompt] = useState(null)
  const [installed, setInstalled] = useState(false)

  // Кнопка "Встановити додаток" — з'являється лише коли браузер реально
  // може встановити PWA (Android/десктоп Chrome тощо); на iOS Safari
  // beforeinstallprompt не спрацьовує, тому там кнопки не буде.
  useEffect(() => {
    setInstalled(window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true)

    const handleBeforeInstall = (e) => {
      e.preventDefault()
      setInstallPrompt(e)
    }
    const handleInstalled = () => {
      setInstallPrompt(null)
      setInstalled(true)
    }
    window.addEventListener('beforeinstallprompt', handleBeforeInstall)
    window.addEventListener('appinstalled', handleInstalled)
    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstall)
      window.removeEventListener('appinstalled', handleInstalled)
    }
  }, [])

  const handleInstallClick = async () => {
    if (!installPrompt) return
    installPrompt.prompt()
    await installPrompt.userChoice
    setInstallPrompt(null)
  }

  useEffect(() => {
    fetch(REVIEWS_URL)
      .then(r => r.json())
      .then(data => { if (Array.isArray(data) && data.length) setReviews(data.filter(r => r.author_name !== 'Ольга Войцещук').slice(0, 5)) })
      .catch(() => {})
  }, [])

  useEffect(() => subscribeApprovedReviews(setAppReviews), [])

  // Послуги (ціни) публічні — правила БД дозволяють читати й гостям
  useEffect(() => {
    getAdminServices().then(setServices).catch(dbFail('landing:services'))
  }, [])

  useEffect(() => {
    getUpcomingFreeSlots(12).then(setUpcomingSlots).catch(dbFail('landing:slots'))
  }, [])

  // Ціна за годину для кожного напрямку — перша активна 1-годинна послуга цього типу.
  const schoolService = services.find(s => s.type === 'school' && Number(s.duration) === 60)
  const privateService = services.find(s => s.type === 'private' && Number(s.duration) === 60)
  // Ціна на сьогодні (з урахуванням запланованої зміни). 2 години — дві по годині: саме так рахується запис
  const priceNow = svc => (svc.nextPrice != null && svc.nextPriceFrom && new Date().toLocaleDateString('sv-SE') >= svc.nextPriceFrom) ? svc.nextPrice : svc.price
  const has2h = type => services.some(s => s.type === type && Number(s.duration) === 120)

  const goAuth = () => nav(user && profile ? '/cabinet' : '/auth')
  const goRegister = () => nav(user && profile ? '/cabinet' : '/auth')
  const goBookSlot = (date, time) => {
    const to = `/cabinet?date=${date}&time=${time}`
    if (user && profile) { nav(to); return }
    localStorage.setItem('redirectAfterLogin', to) // після входу повертаємо саме до вибраного часу
    nav('/auth')
  }

  const nearestSlot = upcomingSlots[0]

  // Примусове оновлення — скидає service worker і кеш перед перезавантаженням,
  // щоб гарантовано підтягнути нову версію (тап на лого в топбарі лендингу).
  const forceUpdate = async () => {
    try {
      const regs = await navigator.serviceWorker?.getRegistrations?.() || []
      // Push SW (/firebase-push/) лишаємо — інакше зникає підписка на сповіщення
      await Promise.all(regs.filter(r => !(r.scope || '').includes('firebase-push')).map(r => r.unregister()))
      if (window.caches) {
        const keys = await caches.keys()
        await Promise.all(keys.map(k => caches.delete(k)))
      }
    } finally {
      window.location.reload()
    }
  }

  return (
    <div className="landing-page">

      {/* TOP BAR */}
      <header className="landing-topbar">
        <div className="container landing-topbar-row">
          <a
            href="https://zhaivoronok.com.ua"
            target="_blank"
            rel="noopener noreferrer"
            className="btn-school"
          >
            АВТОШКОЛА
          </a>
          <div className="logo" onClick={forceUpdate} style={{cursor:'pointer'}}>
            <div className="logo-icon"><img src="/icon-192.png" alt="ID4Drive"/></div>
            ID4Drive
          </div>
          <button className="btn-login" onClick={goRegister}>
            {user ? 'Кабінет' : 'Увійти'}
          </button>
        </div>
      </header>

      <div className="container">
        {/* HERO + MAP */}
        <div className="hero-row">
          <section className="hero">
            <div className="hero-media">
              <div className="photo-collage">
                <PhotoCollageSlot order={HERO_PHOTO_ORDER_A} phase={0}  className="hp-slot-a" />
                <PhotoCollageSlot order={HERO_PHOTO_ORDER_B} phase={-4} className="hp-slot-b" />
                <PhotoCollageSlot order={HERO_PHOTO_ORDER_C} phase={-8} className="hp-slot-c" />
              </div>
            </div>
            <div className="hero-body">
              <h1>Уроки водіння</h1>
              <p>Онлайн-запис на уроки водіння в Києві.<br/>Автошкола та приватні уроки.</p>
              <button className="hero-cta" onClick={goAuth}>📅 Записатись на урок</button>

              <div className="hero-stats">
                <div className="stat-card">
                  <div className="stat-num">20+</div>
                  <div className="stat-lbl">років досвіду</div>
                </div>
                <div className="stat-card">
                  <div className="stat-num">2000+</div>
                  <div className="stat-lbl">учнів</div>
                </div>
              </div>
              {/* 3D-тренажер — одразу під «20 років досвіду», на всю ширину */}
              {/* кнопка-картинка 3D-тренажера: фото з написом, ефект натискання */}
              <button className="hero-trainer-card" onClick={() => nav('/trainer')} aria-label="3D-маршрути — тренажер">
                <img
                  src="/trainer-hero.webp"
                  srcSet="/trainer-hero.webp 900w, /trainer-hero@2x.webp 1376w"
                  sizes="(max-width: 640px) 100vw, 600px"
                  width="900" height="502"
                  loading="lazy" decoding="async"
                  alt=""
                />
                <span className="hero-trainer-label">🚦 3D-маршрути</span>
              </button>
            </div>
          </section>
          {wide && <MeetingMap className="hero-map-section" />}
        </div>

        {/* SERVICES + PRICES — одразу після героблоку */}
        <Reveal>
        <section className="lsection">
          <div className="lsection-title">Послуги і ціни</div>
          <h2>Скільки коштує урок</h2>
          <div className="services">
            <div className="service-card" onClick={goRegister}>
              <div className="service-icon ico-school">🎓</div>
              <div className="service-info">
                <div className="service-title">Автошкола</div>
                <div className="service-desc">Повний курс, 40 годин, документи</div>
              </div>
              {schoolService ? (
                <div className="service-price" style={{ '--c': colorOfService(schoolService.colorId) }}>
                  <div className="service-price-num">{priceNow(schoolService)} ₴</div>
                  <div className="service-price-lbl">за годину</div>
                  {has2h('school') && <div className="service-price-lbl">2 год — <b>{2 * priceNow(schoolService)} ₴</b></div>}
                </div>
              ) : <div className="service-arrow">→</div>}
            </div>
            <div className="service-card" onClick={goRegister}>
              <div className="service-icon ico-private">🚙</div>
              <div className="service-info">
                <div className="service-title">Приватні уроки</div>
                <div className="service-desc">Індивідуально, гнучкий графік, 1 або 2 години</div>
              </div>
              {privateService ? (
                <div className="service-price" style={{ '--c': colorOfService(privateService.colorId) }}>
                  <div className="service-price-num">{priceNow(privateService)} ₴</div>
                  <div className="service-price-lbl">за годину</div>
                  {has2h('private') && <div className="service-price-lbl">2 год — <b>{2 * priceNow(privateService)} ₴</b></div>}
                </div>
              ) : <div className="service-arrow">→</div>}
            </div>
          </div>
        </section>
        </Reveal>

        {/* NEAREST SLOTS */}
        {nearestSlot && (
          <Reveal>
          <section className="lsection">
            <div className="lsection-title">Розклад</div>
            <h2>Найближчі вільні місця</h2>

            <div className="next-slot-card">
              <div className="next-slot-lbl">Найближче вікно</div>
              <div className="next-slot-big">{slotDayLabel(nearestSlot.date)}, {slotDateShort(nearestSlot.date)} · {nearestSlot.time}</div>
              <div className="next-slot-sub">
                {upcomingSlots.length > 1
                  ? `Ще ${upcomingSlots.length - 1} вільних варіантів цього тижня`
                  : 'Встигни записатись, поки є місце'}
              </div>
              <button className="next-slot-cta" onClick={() => goBookSlot(nearestSlot.date, nearestSlot.time)}>📅 Записатись на урок</button>
            </div>

            {upcomingSlots.length > 1 && (
              <>
                <div className="slot-chips-lbl">Або обери інший час</div>
                <div className="slot-chips">
                  {upcomingSlots.map((s, i) => (
                    <button
                      key={`${s.date}_${s.time}`}
                      className={`slot-chip${i === 0 ? ' active' : ''}`}
                      onClick={() => goBookSlot(s.date, s.time)}
                    >
                      <div className="slot-chip-day">{slotDayLabel(s.date)}</div>
                      <div className="slot-chip-date">{slotDateShort(s.date)}</div>
                      <div className="slot-chip-time">{s.time}</div>
                    </button>
                  ))}
                </div>
              </>
            )}
          </section>
          </Reveal>
        )}

        {/* Дозвіл сповіщень — після розкладу, щоб не відволікати від запису (iOS — лише з натискання) */}
        <div className="landing-push">
          <PushBanner user={user} />
        </div>

        {/* FEATURES */}
        <Reveal>
        <section className="lsection">
          <div className="lsection-title">Переваги</div>
          <div className="features">
            <div className="feature-card">
              <div className="feature-icon fi-1">📱</div>
              <div className="feature-title">Онлайн-запис</div>
              <div className="feature-desc">Бронюй уроки в зручний час за 1 хв</div>
            </div>
            <div className="feature-card">
              <div className="feature-icon fi-2">🔄</div>
              <div className="feature-title">Гнучкий перенос</div>
              <div className="feature-desc">Переноси урок прямо в додатку</div>
            </div>
            <div className="feature-card">
              <div className="feature-icon fi-3">🔔</div>
              <div className="feature-title">Сповіщення</div>
              <div className="feature-desc">Як тільки слот звільняється — ти дізнаєшся першим</div>
            </div>
            <div className="feature-card">
              <div className="feature-icon fi-4">⏰</div>
              <div className="feature-title">Лист очікування</div>
              <div className="feature-desc">Автозапис на вільне місце</div>
            </div>
            <div className="feature-card">
              <div className="feature-icon fi-5">🚗</div>
              <div className="feature-title">Якісна підготовка</div>
              <div className="feature-desc">Рух дорогами Києва, паркування, розвороти, складні перехрестя</div>
            </div>
            <div className="feature-card">
              <div className="feature-icon fi-6">📋</div>
              <div className="feature-title">Підготовка до іспиту</div>
              <div className="feature-desc">Проїзд маршрутів сервісних центрів, нюанси складання іспиту</div>
            </div>
          </div>
        </section>
        </Reveal>

        {/* INSTRUCTOR */}
        <Reveal>
        <section className="lsection">
          <div className="lsection-title">Інструктор</div>
          <h2>Олександр</h2>
          <div className="instructor-card">
            <img src="/instructor.jpg" className="instructor-avatar" alt="Олександр" />
            <div className="instructor-info">
              <div className="instructor-name">Олександр</div>
              <div className="instructor-role">Інструктор з водіння</div>
              <div className="instructor-meta">
                <span>📍 Київ, Верховинна 44</span>
                <span>🚗 Стаж 20+ років</span>
                <span>✅ Сертифікований</span>
              </div>
            </div>
          </div>
        </section>
        </Reveal>

        {/* REVIEWS */}
        <Reveal>
        <section className="lsection">
          <div className="lsection-title">Відгуки</div>
          <h2>Що кажуть учні</h2>
        </section>
        <div className="reviews-scroll">
          {appReviews.map((r, i) => (
            <div className="review-card" key={`a${r.id}`}>
              <div className="review-stars" style={{color: r.rating >= 4 ? '#f7c948' : '#ff5a3c'}}>
                {starsStr(r.rating)}
              </div>
              {r.text && <div className="review-text">"{r.text}"</div>}
              <div className="review-author">
                <div className="review-avatar" style={{background: AVATAR_COLORS[i % AVATAR_COLORS.length]}}>{initials(r.studentName)}</div>
                <div><div className="review-name">{r.studentName}</div><div className="review-date">{reviewDateShort(r.createdAt)}</div></div>
              </div>
            </div>
          ))}
          {STATIC_REVIEWS.map((r, i) => (
            <div className="review-card" key={`s${i}`}>
              <div className="review-stars">★★★★★</div>
              <div className="review-text">"{r.text}"</div>
              <div className="review-author">
                <div className="review-avatar" style={{background: r.color}}>{r.initials}</div>
                <div><div className="review-name">{r.name}</div><div className="review-date">{r.date}</div></div>
              </div>
            </div>
          ))}
          {reviews.map((r, i) => (
            <div className="review-card" key={`g${i}`}>
              <div className="review-stars" style={{color: r.rating >= 4 ? '#f7c948' : '#ff5a3c'}}>
                {starsStr(r.rating)}
              </div>
              <div className="review-text">"{r.text}"</div>
              <div className="review-author">
                {r.profile_photo_url
                  ? <img src={r.profile_photo_url} className="review-avatar" style={{objectFit:'cover', background:'none'}} alt={r.author_name} />
                  : <div className="review-avatar" style={{background: AVATAR_COLORS[i % AVATAR_COLORS.length]}}>{initials(r.author_name)}</div>
                }
                <div>
                  <div className="review-name">{r.author_name}</div>
                  <div className="review-date">{r.relative_time_description}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
        </Reveal>

        {/* MAP — нижче, перед контактами (на ПК — у шапці праворуч) */}
        {!wide && <Reveal><MeetingMap className="map-section" /></Reveal>}

        {/* CONTACTS */}
        <Reveal>
        <section className="lsection">
          <div className="lsection-title">Контакти</div>
          <h2>Звʼязатись зі мною</h2>
          <div className="contacts">
            <div className="contact-icon-row">
              <a href="tel:+380989225442" className="contact-icon-btn contact-icon-btn--call" aria-label="Зателефонувати">
                <svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.62 10.79a15.05 15.05 0 006.59 6.59l2.2-2.2a1 1 0 011.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 011 1V20a1 1 0 01-1 1C10.61 21 3 13.39 3 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.45.57 3.57a1 1 0 01-.24 1.01l-2.21 2.21z"/></svg>
              </a>
              <a href="https://t.me/id4drive" target="_blank" rel="noreferrer" className="contact-icon-btn contact-icon-btn--tg" aria-label="Telegram">
                <svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8l-1.7 8c-.12.57-.46.71-.93.44l-2.58-1.9-1.24 1.19c-.14.14-.25.25-.51.25l.18-2.62 4.72-4.26c.2-.18-.05-.28-.32-.1L7.6 14.47l-2.54-.79c-.55-.17-.56-.55.12-.82l9.93-3.83c.46-.17.86.11.53.77z"/></svg>
              </a>
              <a href="viber://chat?number=%2B380989225442" target="_blank" rel="noopener noreferrer" className="contact-icon-btn contact-icon-btn--viber" aria-label="Viber">
                <svg viewBox="0 0 24 24" fill="currentColor"><path d="M11.4 1.5C7.5 1.7 4 4.4 3.2 8.2c-.4 2-.3 3.9.4 5.7.5 1.3 1.4 2.5 2.4 3.5l.3 3.3c.1.6.8.8 1.2.4l2.4-2.1c.6.1 1.2.2 1.8.2 4.3 0 7.9-3.2 8.3-7.4.5-4.8-3-9.6-8.6-10.3zm4.5 13.2c-.4.4-1 .7-1.6.8-.3.1-.7.1-1 0-.9-.2-1.7-.6-2.5-1.1-1.5-1-2.8-2.3-3.6-3.9-.4-.8-.7-1.6-.7-2.5 0-.6.2-1.2.6-1.6.3-.4.8-.6 1.3-.6.2 0 .4 0 .5.1.2.1.3.2.4.4l1.3 1.8c.1.2.2.4.2.6 0 .2-.1.4-.3.6l-.4.4c-.1.1-.2.2-.2.3s0 .2.1.3c.4.7 1 1.3 1.6 1.8.3.2.5.2.7 0l.4-.4c.2-.2.4-.3.6-.3.2 0 .4.1.6.2l1.8 1.2c.2.1.3.3.4.5.1.4-.1.8-.2 1.4z"/></svg>
              </a>
              <a href="https://wa.me/380989225442" target="_blank" rel="noreferrer" className="contact-icon-btn contact-icon-btn--wa" aria-label="WhatsApp">
                <svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.47 14.38c-.28-.14-1.64-.81-1.9-.9-.25-.1-.44-.14-.62.14-.18.28-.72.9-.88 1.09-.16.19-.32.21-.6.07-.28-.14-1.18-.44-2.25-1.39-.83-.74-1.39-1.66-1.56-1.94-.16-.28-.02-.43.12-.57.13-.12.28-.32.42-.48.14-.16.18-.28.28-.46.09-.18.05-.34-.02-.48-.07-.14-.62-1.5-.85-2.05-.22-.54-.45-.47-.62-.47-.16 0-.35-.02-.53-.02s-.48.07-.73.34c-.25.28-.96.94-.96 2.3 0 1.35.98 2.66 1.12 2.84.14.18 1.93 2.94 4.67 4.13.65.28 1.16.45 1.56.57.65.21 1.25.18 1.72.11.52-.08 1.64-.67 1.87-1.32.23-.65.23-1.2.16-1.32-.07-.12-.25-.19-.53-.33z"/><path d="M12.04 2C6.48 2 2 6.48 2 12.04c0 1.85.5 3.58 1.37 5.06L2 22l5.08-1.33A10.02 10.02 0 0012.04 22C17.6 22 22 17.52 22 12.04 22 6.48 17.6 2 12.04 2zm0 18.16c-1.7 0-3.28-.46-4.64-1.26l-.33-.2-3.42.9.91-3.34-.22-.34a8.15 8.15 0 01-1.28-4.38c0-4.5 3.66-8.16 8.16-8.16 4.5 0 8.16 3.66 8.16 8.16 0 4.5-3.66 8.16-8.16 8.16z"/></svg>
              </a>
            </div>
          </div>
        </section>
        </Reveal>

        {/* TERMS */}
        <Reveal>
        <section className="lsection">
          <button className="terms-btn" onClick={() => setTermsOpen(o => !o)}>
            <div className="terms-ico">📄</div>
            <div className="terms-btn-label">Умови відвідування уроків</div>
            <div className={`terms-chevron${termsOpen ? ' open' : ''}`}>›</div>
          </button>
          {termsOpen && (
            <div className="terms-content">
              <div className="terms-item">
                <div className="terms-num">1</div>
                <div>
                  <div className="terms-heading">Скасування та перенесення</div>
                  <div className="terms-text">Скасування або перенесення заняття можливі не пізніше ніж за 24 години до початку. У разі неявки учня без попередження — заняття підлягає компенсації в повному обсязі. Оплата здійснюється по завершенню заняття готівкою або переказом на картку.</div>
                </div>
              </div>
              <div className="terms-item">
                <div className="terms-num">2</div>
                <div>
                  <div className="terms-heading">Запізнення</div>
                  <div className="terms-text">У разі запізнення учня час заняття не продовжується.</div>
                </div>
              </div>
              <div className="terms-item">
                <div className="terms-num">3</div>
                <div>
                  <div className="terms-heading">Стан учня</div>
                  <div className="terms-text">До заняття не допускаються учні в стані алкогольного або наркотичного сп'яніння.</div>
                </div>
              </div>
              <div className="terms-item">
                <div className="terms-num">4</div>
                <div>
                  <div className="terms-heading">Документи</div>
                  <div className="terms-text">Учень зобов'язаний мати при собі документ, що посвідчує особу, а також водійське посвідчення (за наявності).</div>
                </div>
              </div>
              <div className="terms-item">
                <div className="terms-num">5</div>
                <div>
                  <div className="terms-heading">Відповідальність та безпека</div>
                  <div className="terms-text">Учень зобов'язаний дотримуватися вказівок інструктора, не перевищувати дозволену швидкість та правила дорожнього руху. Інструктор має право припинити заняття у разі створення загрози безпеці.</div>
                </div>
              </div>
              <div className="terms-item">
                <div className="terms-num">6</div>
                <div>
                  <div className="terms-heading">Погодні та дорожні умови</div>
                  <div className="terms-text">У разі несприятливих погодних умов або форс-мажорних обставин заняття може бути перенесене за домовленістю сторін.</div>
                </div>
              </div>
              <div className="terms-item">
                <div className="terms-num">7</div>
                <div>
                  <div className="terms-heading">Згода з умовами</div>
                  <div className="terms-text">Запис на заняття означає повну згоду з даними умовами.</div>
                </div>
              </div>
            </div>
          )}
        </section>
        </Reveal>

        {/* FOOTER */}
        <div className="footer">
          <button className="footer-cta" onClick={goAuth}>📅 Записатись на урок</button>
          {installPrompt && !installed && (
            <button className="footer-install-btn" onClick={handleInstallClick}>📲 Встановити додаток</button>
          )}
          <div><a href="/privacy.html" style={{ color: 'inherit' }}>Політика конфіденційності</a></div>
          <div style={{marginTop:8,fontSize:13,fontWeight:600,letterSpacing:0.5,opacity:0.6}}>{APP_VERSION}</div>
        </div>

      </div>
    </div>
  )
}
