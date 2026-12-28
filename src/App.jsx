import { RAD } from "./radius.js";
import { Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom'
import { useEffect, useState, useRef, lazy, Suspense } from 'react'
import { onAuthStateChanged } from 'firebase/auth'
import { Capacitor } from '@capacitor/core'
import { App as CapacitorApp } from '@capacitor/app'
import { auth } from './firebase/config'
import { getUserProfile, markFirstLoginIfNew } from './firebase/db'
import { requestNotificationPermission, onForegroundMessage, getFirebaseSwReg } from './firebase/push'
import { useAppUpdate } from './hooks/useAppUpdate'
import { useToast } from './hooks/useToast'
import { consumeBackHandler } from './hooks/useBackButton'
import { APP_VERSION } from './version.js'
import { preloadTrainer } from './utils/trainerPreload'
import { touchVisit } from './utils/visits'

// Сторінки вантажаться окремими чанками — перший запуск легший (див. vite:preloadError у main.jsx)
const Auth = lazy(() => import('./pages/Auth'))
const Cabinet = lazy(() => import('./pages/Cabinet'))
const Landing = lazy(() => import('./pages/Landing'))
const Trainer = lazy(() => import('./pages/Trainer'))

// ─── PWA INSTALL PROMPT (пропонуємо зберегти застосунок лише при
// першому вході — раз показали (banner з'явився), більше не пропонуємо,
// незалежно від того, встановив користувач чи закрив). Android/Chrome —
// нативний beforeinstallprompt; iOS Safari його не підтримує, тож для
// iPhone показуємо власну підказку "Поділитися → На початковий екран".
// У нативному Capacitor-застосунку (вже встановлений) банер не потрібен.
// Окремо від кнопки в футері лендингу (Landing.jsx) — той самий event,
// два незалежні споживачі, показується лише той, що зараз на екрані.
const IOS_UA_RE = /iphone|ipad|ipod/i
function useInstallPrompt() {
  const [deferredPrompt, setDeferredPrompt] = useState(null)
  const [installed, setInstalled] = useState(() =>
    window.matchMedia?.('(display-mode: standalone)').matches || window.navigator.standalone === true
  )
  useEffect(() => {
    const onBeforeInstall = (e) => { e.preventDefault(); setDeferredPrompt(e) }
    const onInstalled = () => { setInstalled(true); setDeferredPrompt(null) }
    window.addEventListener('beforeinstallprompt', onBeforeInstall)
    window.addEventListener('appinstalled', onInstalled)
    return () => {
      window.removeEventListener('beforeinstallprompt', onBeforeInstall)
      window.removeEventListener('appinstalled', onInstalled)
    }
  }, [])
  return { deferredPrompt, installed }
}

// Банер показано в цій сесії вкладки (sessionStorage). Позначка в localStorage ставиться одразу при показі,
// тож без цього прапорця перемонтування (спінер під час входу) або перезавантаження при першому встановленні
// service worker (vite.config.js, controllerchange) ховали банер до того, як учень його побачив.
const BANNER_SESSION_KEY = 'pwa_banner_session'
const bannerShownThisSession = () => { try { return sessionStorage.getItem(BANNER_SESSION_KEY) === '1' } catch { return false } }
const markBannerSession = on => { try { on ? sessionStorage.setItem(BANNER_SESSION_KEY, '1') : sessionStorage.removeItem(BANNER_SESSION_KEY) } catch { /* сховище недоступне */ } }
function InstallBanner() {
  const { deferredPrompt, installed } = useInstallPrompt()
  const ios = IOS_UA_RE.test(window.navigator.userAgent)
  const [dismissed, setDismissedState] = useState(() => !bannerShownThisSession() && localStorage.getItem('pwa_install_offered') === '1')
  const setDismissed = v => { if (v) markBannerSession(false); setDismissedState(v) }
  const eligible = !Capacitor.isNativePlatform() && !installed && !dismissed && (deferredPrompt || ios)

  useEffect(() => {
    if (eligible) { markBannerSession(true); localStorage.setItem('pwa_install_offered', '1') }
  }, [eligible])

  // Поки банер видно — кабінет отримує додатковий нижній відступ (Cabinet.css),
  // щоб банер не перекривав низ списку і кнопки внизу екрана
  useEffect(() => {
    document.body.classList.toggle('install-banner-on', !!eligible)
    return () => document.body.classList.remove('install-banner-on')
  }, [eligible])

  if (!eligible) return null

  const handleInstall = async () => {
    if (deferredPrompt) { deferredPrompt.prompt(); await deferredPrompt.userChoice }
    setDismissed(true)
  }

  return (
    <div style={{
      position:'fixed', left:12, right:12, bottom:'calc(env(safe-area-inset-bottom,0px) + 76px)', zIndex:200,
      background:'var(--surface)', border:'1px solid var(--border)', borderRadius:RAD.md, padding:'12px 14px',
      boxShadow:'0 10px 30px rgba(0,0,0,0.4)',
      display:'flex', alignItems:'center', gap:10,
    }}>
      <div style={{fontSize:24, flexShrink:0}}>📲</div>
      <div style={{flex:1, minWidth:0}}>
        <div style={{fontSize:13, fontWeight:800, color:'var(--text)'}}>Встановіть застосунок</div>
        <div style={{fontSize:11, color:'var(--dim)', marginTop:2}}>
          {ios && !deferredPrompt ? 'Поділитися → «На початковий екран»' : 'Швидкий доступ з головного екрана, без браузера'}
        </div>
      </div>
      {deferredPrompt && (
        <button onClick={handleInstall} style={{
          padding:'8px 14px', borderRadius:RAD.sm, border:'none', cursor:'pointer',
          fontSize:12, fontWeight:800, color:'#fff', flexShrink:0,
          background:'linear-gradient(145deg,var(--acc-hi),var(--accent))',
        }}>Встановити</button>
      )}
      <button onClick={()=>setDismissed(true)} aria-label="Закрити" style={{
        width:26, height:26, borderRadius:RAD.sm, border:'none', cursor:'pointer', flexShrink:0,
        background:'rgba(255,255,255,0.06)', color:'var(--dim)', fontSize:14,
      }}>✕</button>
    </div>
  )
}

// Неавторизований заходить на захищений маршрут: пам'ятаємо, куди хотів потрапити (глибоке посилання, пуш),
// щоб після входу Auth.jsx повернув його туди, а не просто в /cabinet.
function SaveRedirect({ to }) {
  const location = useLocation()
  localStorage.setItem('redirectAfterLogin', location.pathname + location.search)
  return <Navigate to={to} replace />
}

export default function App() {
  const navigate = useNavigate()
  const { showToast, ToastEl } = useToast()
  const [user, setUser] = useState(null)
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)
  const [profileLoading, setProfileLoading] = useState(false) // увійшли, анкета ще завантажується
  const { needRefresh, updateServiceWorker, isUpdating } = useAppUpdate()

  // Тренажер — у кеш заздалегідь, щоб відкривався одразу (див. utils/trainerPreload.js)
  useEffect(() => (user?.uid ? preloadTrainer() : undefined), [user?.uid])

  // Тост про збій запиту до БД (див. dbFail у errorReporter.js) — не частіше разу на 5 с
  const dbErrAtRef = useRef(0)
  useEffect(() => {
    const onErr = (e) => {
      if (Date.now() - dbErrAtRef.current < 5000) return
      dbErrAtRef.current = Date.now()
      showToast(e.detail || 'Не вдалося зв\'язатися з сервером. Перевірте інтернет.')
    }
    window.addEventListener('app-db-error', onErr)
    return () => window.removeEventListener('app-db-error', onErr)
  }, [showToast])

  useEffect(() => {
    const unsub = onAuthStateChanged(auth, async (u) => {
      setUser(u)
      if (u) {
        setProfileLoading(true)
        // Без звʼязку пробуємо далі: порожній профіль показав би анкету новачка вже зареєстрованому учню
        let p
        for (;;) {
          try { p = await getUserProfile(u.uid); break }
          catch { await new Promise(r => setTimeout(r, 3000)) }
          if (auth.currentUser?.uid !== u.uid) return
        }
        setProfile(p)
        setProfileLoading(false)
        requestNotificationPermission(u.uid).catch(() => {})
        markFirstLoginIfNew(u.uid).catch(() => {})
      } else {
        setProfile(null)
        setProfileLoading(false)
      }
      setLoading(false)
    })
    return unsub
  }, [])

  // Облік заходів для «глазка» адмінки — після того, як стало відомо, учень це чи гість
  useEffect(() => {
    if (loading) return undefined
    const uid = user?.uid || null
    touchVisit(uid)
    const onVis = () => { if (document.visibilityState === 'visible') touchVisit(uid) }
    document.addEventListener('visibilitychange', onVis)
    return () => document.removeEventListener('visibilitychange', onVis)
  }, [loading, user?.uid])

  // Тап по пушу, коли застосунок уже відкритий: воркер пушів не може сам змінити адресу — надсилає посилання сюди
  useEffect(() => {
    if (!('serviceWorker' in navigator)) return
    const onMsg = (e) => {
      if (e.data?.type !== 'push-nav') return
      try { const u = new URL(e.data.url, window.location.origin); navigate(u.pathname + u.search) } catch { /* зіпсоване посилання */ }
    }
    navigator.serviceWorker.addEventListener('message', onMsg)
    return () => navigator.serviceWorker.removeEventListener('message', onMsg)
  }, [navigate])

  useEffect(() => {
    if (!user) return
    return onForegroundMessage((payload) => {
      // Data-only push — див. firebase-messaging-sw.js чому без "notification"
      const title = payload.data?.title || 'ID4Drive'
      const body = payload.data?.body || ''
      const url = payload.data?.url || '/'
      if (Notification.permission !== 'granted') return
      if ('serviceWorker' in navigator) {
        getFirebaseSwReg().then(reg => {
          if (!reg) return
          reg.showNotification(title, {
            body,
            icon: '/icon-192.png',
            badge: '/icon-192.png',
            // Унікальний tag — інакше друге повідомлення поспіль тихо замінює перше.
            tag: payload.data?.tag || ('id4drive-notif-' + Date.now()),
            requireInteraction: true,
            data: { url },
          })
        }).catch(() => {
          new Notification(title, { body, icon: '/icon-192.png' })
        })
      } else {
        new Notification(title, { body, icon: '/icon-192.png' })
      }
    })
  }, [user])

  // Апаратна кнопка "назад" (Android): спершу закриває відкриту модалку/шторку,
  // потім робить крок назад по історії застосунку, і лише як останній варіант
  // згортає застосунок (а не закриває його повністю)
  useEffect(() => {
    if (!Capacitor.isNativePlatform()) return
    let handle
    CapacitorApp.addListener('backButton', ({ canGoBack }) => {
      if (consumeBackHandler()) return
      if (canGoBack) {
        navigate(-1)
      } else {
        CapacitorApp.minimizeApp().catch(() => CapacitorApp.exitApp())
      }
    }).then(h => { handle = h })
    return () => { handle?.remove() }
  }, [navigate])

  const reloadProfile = async () => {
    if (!auth.currentUser) return
    const p = await getUserProfile(auth.currentUser.uid)
    setProfile(p)
  }
  // Після реєстрації сервер переносить картку, яку вів інструктор (знижка, VIP), за кілька секунд — перечитуємо
  const onProfileSaved = async () => {
    await reloadProfile()
    ;[4000, 12000].forEach(ms => setTimeout(() => reloadProfile().catch(() => {}), ms))
  }


  if (loading) {
    return (
      <div style={{
        display:'flex', alignItems:'center', justifyContent:'center',
        minHeight:'100vh', background:'var(--bg)',
        paddingTop:'env(safe-area-inset-top, 0px)', paddingBottom:'env(safe-area-inset-bottom, 0px)'
      }}>
        <div className="spinner" />
      </div>
    )
  }

  return (
    <>
    <Suspense fallback={<div style={{display:'flex',alignItems:'center',justifyContent:'center',minHeight:'100vh',background:'var(--bg)'}}><div className="spinner" /></div>}>
    <Routes>
      {/* Лендінг — тільки для не авторизованих */}
      <Route path="/" element={
        user && profile
          ? <Navigate to="/cabinet" replace />
          : <Landing user={user} profile={profile} />
      } />

      {/* Публічний розклад без реєстрації прибрано — спершу реєстрація/вхід */}
      <Route path="/schedule" element={
        user && profile
          ? <Navigate to="/cabinet" replace />
          : <Navigate to="/auth" replace />
      } />

      {/* Авторизація */}
      <Route path="/auth" element={
        user && profile
          ? <Navigate to="/cabinet" replace />
          : <Auth user={user} profile={profile} profileLoading={profileLoading} onProfileSaved={onProfileSaved} />
      } />

      {/* 3D-тренажер маршрутів — для всіх (результати зберігаються лише для авторизованих) */}
      {/* /3d — адреса тренажера; /trainer на сервері — це тека самого тренажера, тож пряме посилання туди переадресовується сюди (firebase.json) */}
      <Route path="/3d" element={<Trainer user={user} />} />
      <Route path="/trainer" element={<Navigate to="/3d" replace />} />

      {/* Лендінг для авторизованих — перегляд без виходу */}
      <Route path="/home" element={<Landing user={user} profile={profile} />} />

      {/* Кабінет */}
      <Route path="/cabinet/*" element={
        user && profile
          ? <Cabinet user={user} profile={profile} onProfileUpdate={reloadProfile} />
          : <SaveRedirect to="/" />
      } />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
    </Suspense>
    {needRefresh && (
      <div className={`update-banner${isUpdating ? ' update-banner--loading' : ''}`} onClick={updateServiceWorker}>
        {isUpdating
          ? <><span className="update-spinner" /> Оновлення...</>
          : <>Доступне оновлення {APP_VERSION} — натисніть щоб оновити</>
        }
      </div>
    )}
    {ToastEl}
    <InstallBanner/>
    </>
  )
}
