import { useState, useEffect } from 'react'
import { RAD } from '../../radius.js'
import { MetalIcon } from '../../MetalIcon'
import { pushSupportState, requestNotificationPermission } from '../../firebase/push'

// Банер «Увімкнути сповіщення» у кабінеті.
// iOS дозволяє запит дозволу лише з натискання кнопки (автозапит після входу ігнорує),
// а у звичайному Safari Web Push немає взагалі — лише з іконки на початковому екрані.
const SNOOZE_KEY = 'id4_push_banner_snooze'
const SNOOZE_MS = 7 * 24 * 60 * 60 * 1000

function snoozed() {
  try { return Date.now() < Number(localStorage.getItem(SNOOZE_KEY) || 0) } catch { return false }
}

export default function PushBanner({ user }) {
  const [state, setState] = useState(() => pushSupportState())
  const [hidden, setHidden] = useState(snoozed)
  const [busy, setBusy] = useState(false)

  // Android/ПК: дозвіл може бути вирішено автозапитом після входу — ховаємо банер одразу
  useEffect(() => {
    let st
    navigator.permissions?.query?.({ name: 'notifications' })
      .then(s => { st = s; s.onchange = () => setState(pushSupportState()) })
      .catch(() => {})
    return () => { if (st) st.onchange = null }
  }, [])

  if (!user || hidden) return null
  if (state !== 'default' && state !== 'ios-browser') return null

  const later = (e) => {
    e.stopPropagation()
    try { localStorage.setItem(SNOOZE_KEY, String(Date.now() + SNOOZE_MS)) } catch {}
    setHidden(true)
  }

  const enable = () => {
    if (state !== 'default' || busy) return
    setBusy(true)
    // Без await перед викликом — запит дозволу має піти в тому ж натисканні (вимога iOS)
    requestNotificationPermission(user.uid, { interactive: true })
      .catch(() => null)
      .finally(() => { setBusy(false); setState(pushSupportState()) })
  }

  const ios = state === 'ios-browser'
  return (
    <div onClick={enable} data-testid="push-banner"
      style={{
        margin:'6px 12px 0', padding:'10px 14px', borderRadius:RAD.md, cursor: ios ? 'default' : 'pointer',
        background:'linear-gradient(135deg,rgba(234,179,8,0.18),rgba(234,179,8,0.06))',
        border:'1.5px solid rgba(234,179,8,0.45)',
        display:'flex', alignItems:'center', gap:10,
      }}>
      <MetalIcon name="bell" size={26}/>
      <div style={{flex:1}}>
        <div style={{fontSize:13, fontWeight:800, color:'var(--text)'}}>
          {ios ? 'Сповіщення на iPhone' : 'Увімкніть сповіщення'}
        </div>
        <div style={{fontSize:11, color:'var(--dim)', marginTop:2}}>
          {ios
            ? 'Натисніть «Поділитися» → «На початковий екран» і відкрийте ID4Drive з іконки'
            : 'Нагадування про уроки й вільні слоти'}
        </div>
      </div>
      {!ios && (
        <div data-testid="push-enable" style={{fontSize:11, fontWeight:700, color:'var(--gold, #eab308)'}}>
          {busy ? '…' : 'Увімкнути →'}
        </div>
      )}
      <button onClick={later} aria-label="Пізніше"
        style={{background:'none', border:'none', color:'var(--dim)', fontSize:16, padding:'0 2px', cursor:'pointer'}}>×</button>
    </div>
  )
}
