import { RAD } from "../../radius.js";
import { tooCloseToBookings, intervalMessage } from "../../utils/bookingInterval.js";
import { useState, useEffect, useMemo, useRef } from 'react'
import { dbFail } from '../../errorReporter.js'
import { MetalIcon } from '../../MetalIcon'
import ReviewModal from './ReviewModal'
import { createPortal } from 'react-dom'
import { useToast } from '../../hooks/useToast'
import { useBackClose } from '../../hooks/useBackButton'
import { confirmAttendance, cancelBooking, getBooking, createBooking, markSlotsUnavailable, releaseSlotRange, closeOffersInRange, claimSlot, unclaimSlot, saveStudentNote, rateBooking, saveRatingComment, subscribeSlotsForDate, getAdminSettings, getAdminServices, subscribeMonthAvailability, waitConnected, NO_CONNECTION, requestLessonPayment, subscribeLessonPackages, refundMyPackage, sendStudentMessage } from '../../firebase/db'
import { parseYMD, getMonthShort, getMonthGrid, getMonthName, formatDateYMD, isPast, isSameDay, formatDateLabel , kyivMs } from '../../utils/date'
import { fixedTotal, ownDurMin, hourlyPrice } from '../../utils/slotPrice'
import { stickyCheck, timeToMin } from '../../utils/sticky'
import { isBlockedByLunchOn, lunchForDate } from '../../utils/lunch'
import { googleCalendarLink, downloadICS, onGoogleCalendarClick } from '../../utils/calendar'
import { useWeekWeather } from '../../utils/weather'
import { WeatherIcon } from '../../utils/weatherIcon'
import './BookingsTab.css'
import './BookTab.css'

// Кінець уроку (мс): початок + тривалість
function lessonEndMs(b) {
  if (!b?.date || !b?.time) return Infinity
  const [h, m] = b.time.split(':').map(Number)
  const d = parseYMD(b.date)
  d.setTime(kyivMs(formatDateYMD(d), h, m || 0))
  return d.getTime() + (b.durationHours || 1) * 3600000
}

// Скільки лишилось до уроку (для бейджа ⏱)
function lessonCountdown(b) {
  if (!b?.date || !b?.time) return null
  const [h, m] = b.time.split(':').map(Number)
  const d = parseYMD(b.date)
  d.setTime(kyivMs(formatDateYMD(d), h, m || 0))
  const diff = d.getTime() - Date.now()
  if (diff <= 0) return null
  const days = Math.floor(diff / 86400000)
  const hrs = Math.floor((diff % 86400000) / 3600000)
  const mins = Math.floor((diff % 3600000) / 60000)
  if (days > 0) return `${days} д ${hrs} год`
  if (hrs > 0) return `${hrs} год ${mins} хв`
  return `${mins} хв`
}

function hoursUntilLesson(booking) {
  if (!booking?.date || !booking?.time) return Infinity
  const [h, m] = booking.time.split(':').map(Number)
  const d = parseYMD(booking.date)
  d.setTime(kyivMs(formatDateYMD(d), h, m || 0))
  return (d.getTime() - Date.now()) / 3600000
}

// «Запізнююсь» — учень одним натиском пише інструктору в чат (пуш інструктору шле onStudentMessage).
const LATE_MINUTES = [5, 10, 15, 20]

// Відгук у Google: картку ховаємо назавжди після переходу і на 30 днів після «Не зараз»
const GREVIEW_KEY = uid => `googleReview:${uid}`
function googleReviewHidden(uid) {
  try {
    const v = JSON.parse(localStorage.getItem(GREVIEW_KEY(uid)) || 'null')
    if (!v) return false
    if (v.done) return true
    return typeof v.snoozeUntil === 'number' && Date.now() < v.snoozeUntil
  } catch { return false }
}
function setGoogleReviewState(uid, v) {
  try { localStorage.setItem(GREVIEW_KEY(uid), JSON.stringify(v)) } catch { /* приватний режим */ }
}

// ─── RESCHEDULE MODAL ────────────────────────────────────────────
function RescheduleModal({ booking, user, profile, otherBookings, onClose, onDone }) {
  useBackClose(true, onClose)
  const { showToast: showModalToast, ToastEl: ModalToastEl } = useToast()
  const isVipStudent = profile?.isVip === true
  const [today] = useState(() => { const d = new Date(); d.setHours(0,0,0,0); return d })
  const [viewMonth, setViewMonth] = useState(() => new Date(today.getFullYear(), today.getMonth(), 1))
  const [selectedDate, setSelectedDate] = useState(null)
  const [slots, setSlots] = useState({})
  const [selectedTime, setSelectedTime] = useState(null)
  // Майстер: 1 — день, 2 — час, 3 — підсумок «було → стане» і підтвердження
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [adminSettings, setAdminSettings] = useState({ lunchEnabled: true, lunchStart: 12, lunchEnd: 13, studentCanReschedule: true, minChangeHours: 24 })
  const [monthAvail, setMonthAvail] = useState({})
  const [services, setServices] = useState([])

  const durationHours = booking.durationHours || 1
  // Урок, який записав інструктор, без збереженої ціни — знижка з картки учня (як functions/pricing.js)
  const discountHour = Number(booking.discountAmt) || (booking.createdBy === 'admin' && booking.price == null ? Math.max(0, profile?.discount || 0) : 0)

  useEffect(() => {
    getAdminSettings().then(s => setAdminSettings(s)).catch(dbFail('bookings:settings'))
    getAdminServices().then(list => setServices(list)).catch(dbFail('bookings:services'))
  }, [])

  useEffect(() => {
    setMonthAvail({})
    const unsub = subscribeMonthAvailability(viewMonth.getFullYear(), viewMonth.getMonth(), avail => setMonthAvail(avail),
      { isVip: profile?.isVip === true, isPrivate: profile?.studentType === 'private', cutoffHours: Number(adminSettings.bookCutoffHours) || 0 })
    return unsub
  }, [viewMonth, profile?.isVip, profile?.studentType, adminSettings.bookCutoffHours])

  useEffect(() => {
    if (!selectedDate) { setSlots({}); setSelectedTime(null); return }
    setLoading(true)
    const unsub = subscribeSlotsForDate(formatDateYMD(selectedDate), data => {
      setSlots(data || {})
      setLoading(false)
    })
    return unsub
  }, [selectedDate])

  // Обід саме обраного дня (обід на дату → розклад дня → загальний), як у записі й адмінці
  function isBlockedByLunch(time) {
    return isBlockedByLunchOn(adminSettings, selectedDate ? formatDateYMD(selectedDate) : null, time, durationHours)
  }

  function wouldOverlap(time) {
    const [h, m] = time.split(':').map(Number)
    const startMin = h * 60 + m
    const endMin = startMin + durationHours * 60
    // Урок на кілька годин: кожна наступна година має бути серед слотів дня (або час уже розтягнуто майстром)
    if (ownDurMin(slots, startMin) < durationHours * 60) for (let t = startMin + 60; t < endMin; t += 60) {
      if (!slots[`slot${String(Math.floor(t / 60)).padStart(2, '0')}${String(t % 60).padStart(2, '0')}`]) return true
    }
    return Object.values(slots).some(s => {
      if (s.available !== false) return false
      const [sh, sm] = (s.time || '').split(':').map(Number)
      const sMin = sh * 60 + sm
      return sMin >= startMin && sMin < endMin
    })
  }

  function isCutoffBlocked(time) {
    const hrs = adminSettings.bookCutoffHours || 0
    if (!selectedDate) return false
    const [ch, cm] = (time || '0:0').split(':').map(Number)
    const slotDt = new Date(selectedDate)
    slotDt.setTime(kyivMs(formatDateYMD(slotDt), ch, cm || 0))
    return Date.now() + hrs * 60 * 60 * 1000 > slotDt.getTime()
  }

  const slotsList = useMemo(() => { const sticky = stickyCheck(slots, adminSettings, lunchForDate(adminSettings, selectedDate ? formatDateYMD(selectedDate) : null)); return Object.values(slots)
    // Реальні слоти, зокрема :30; у зайнятих — лише початок запису, як на вкладці «Запис»
    .filter(s => s.time && (s.available !== false || s.bookingStart !== false))
    .filter(s => !s.vipOnly || isVipStudent)
    .filter(s => !s.privateOnly || profile?.studentType === 'private')
    .sort((a, b) => (a.time || '').localeCompare(b.time || ''))
    .map(s => ({
      ...s,
      lunchBlocked: !s.lunchOverride && isBlockedByLunch(s.time),
      overlapBlocked: s.available !== false && wouldOverlap(s.time),
      cutoffBlocked: s.available !== false && isCutoffBlocked(s.time),
    }))
    .filter(s => !s.lunchBlocked && !s.cutoffBlocked)
    // «Липкий час» — як у записі; довший за урок слот із фіксованою ціною не пропонуємо: вона за весь слот
    .filter(s => { const at = timeToMin(s.time), own = ownDurMin(slots, at); return s.available === false || (sticky(at, durationHours * 60) && !(s.fixedPrice && own > durationHours * 60)) }) }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  , [slots, adminSettings, durationHours, isVipStudent, profile?.studentType, selectedDate])

  // Горизонт запису — той самий, що й у вкладці «Запис»
  const maxDate = new Date(today)
  maxDate.setDate(maxDate.getDate() + (booking.serviceType === 'school' ? (adminSettings.schoolCalendarOpenDays ?? 14) : (adminSettings.calendarOpenDays ?? 30)))

  const days = useMemo(() => getMonthGrid(viewMonth.getFullYear(), viewMonth.getMonth()), [viewMonth])

  // Ціна й надбавка для нового часу. vipBlocked — наступна година запису є VIP-слотом (для не-VIP).
  function calcNewPrice(newDate, time) {
    const [nh, nm] = time.split(':').map(Number)
    const newStartMin = nh * 60 + (nm || 0)
    let newSurcharge = 0, vipBlocked = false
    for (let i = 0; i < durationHours; i++) {
      const slotMin = newStartMin + i * 60
      const key = `slot${String(Math.floor(slotMin / 60)).padStart(2, '0')}${String(slotMin % 60).padStart(2, '0')}`
      newSurcharge += slots[key]?.surcharge || 0
      if (i > 0 && !isVipStudent && slots[key]?.vipOnly) vipBlocked = true
    }
    // Фіксована ціна нового слота або погоджена вручну ціна уроку замінює все (як у functions/pricing.js)
    const customPrice = profile?.customPrice > 0 ? Number(profile.customPrice) : null
    const svc = services.find(s => s.id === booking.serviceId)
    const hourPrice = sur => customPrice != null ? customPrice + sur
      : svc ? Math.max(0, hourlyPrice(svc, newDate) + sur - discountHour)
        : ((booking.price || 0) - (booking.surcharge || 0)) / durationHours + sur
    const manualPrice = fixedTotal(slots, newStartMin, durationHours, hourPrice) || booking.manualPrice || null
    if (manualPrice != null) return { newPrice: manualPrice, newSurcharge: 0, manualPrice, vipBlocked }
    // Індивідуальна ціна учня — за годину, без знижки
    if (customPrice != null) return { newPrice: Math.round(customPrice * durationHours) + newSurcharge, newSurcharge, noDiscount: true, vipBlocked }
    // Ціна: якщо є послуга — перераховуємо за її ціною на НОВУ дату (враховує
    // заплановану зміну ціни, напр. з 1 серпня); інакше — стара ціна + різниця надбавки.
    // Знижка діє на годину — при 2-годинному записі подвоюється тощо.
    const discountAmt = discountHour * durationHours
    const oldSurcharge = booking.surcharge || 0
    let newPrice = booking.price
    if (svc) {
      // тариф — за годину, тож множимо на тривалість (раніше 2-годинний запис після перенесення коштував як 1 год)
      newPrice = Math.max(0, Math.round(hourlyPrice(svc, newDate) * durationHours) + newSurcharge - discountAmt)
    } else if (booking.price != null) {
      // Фіксована знижка вже врахована в booking.price раніше — тут лише
      // додаємо/віднімаємо різницю надбавки, без повторного застосування знижки.
      newPrice = Math.max(0, booking.price + (newSurcharge - oldSurcharge))
    } else if (newSurcharge > 0) {
      newPrice = Math.max(0, newSurcharge - discountAmt)
    }
    return { newPrice, newSurcharge, vipBlocked }
  }

  const handleConfirm = async () => {
    if (!selectedDate || !selectedTime) return
    // Захист від повторного відкриття модалки після того, як вікно переносу
    // вже закрилось (кнопка в списку не встигла перерендеритись disabled) —
    // та саме обмеження, що й на кнопці "📅 Перенести" в списку записів.
    if (adminSettings.studentCanReschedule === false || hoursUntilLesson(booking) < (adminSettings.minChangeHours ?? 24)) {
      showModalToast(`Перенесення доступне не пізніше ніж за ${adminSettings.minChangeHours ?? 24} год до уроку`)
      return
    }
    if (!profile?.noIntervalLimit && tooCloseToBookings(formatDateYMD(selectedDate), otherBookings, adminSettings.minBookingIntervalDays)) {
      showModalToast(intervalMessage(adminSettings.minBookingIntervalDays))
      return
    }
    if (!slotsList.some(s => s.time === selectedTime && s.available !== false && !s.overlapBlocked)) {
      showModalToast('Цей час уже недоступний. Оберіть інший.')
      return
    }
    setSaving(true)
    if (!(await waitConnected())) { setSaving(false); showModalToast(NO_CONNECTION); return }
    try {
      const newDate = formatDateYMD(selectedDate)

      // Перерахунок надбавки за новими слотами + заборона VIP-годин для не-VIP
      const { newPrice, newSurcharge, manualPrice, noDiscount, vipBlocked } = calcNewPrice(newDate, selectedTime)
      if (vipBlocked) {
        showModalToast('Неможливо перенести: наступна година є VIP-слотом')
        setSaving(false)
        return
      }

      // Поки вікно було відкрите, інструктор міг скасувати або посунути цей урок
      const live = await getBooking(user.uid, booking.id)
      if (!live || live.status === 'cancelled' || live.date !== booking.date || live.time !== booking.time) {
        showModalToast('Цей урок щойно змінив інструктор. Закрийте вікно і перевірте записи.')
        setSaving(false)
        return
      }

      // 1. Атомарно займаємо новий слот ДО скасування старого
      const claimed = await claimSlot(newDate, selectedTime)
      if (!claimed) {
        showModalToast('Цей слот щойно зайняли. Оберіть інший час.')
        setSaving(false)
        return
      }
      // Далі — весь час уроку (2+ год): якщо частину щойно зайняли, перенос не починаємо
      const interval = adminSettings.interval || 30
      try {
        await markSlotsUnavailable(newDate, selectedTime, durationHours, interval)
      } catch {
        await unclaimSlot(newDate, selectedTime).catch(() => {})
        showModalToast('Частину цього часу щойно зайняли. Оберіть інший час.')
        setSaving(false)
        return
      }
      // 2. Спочатку створюємо новий запис і лише ПОТІМ скасовуємо старий —
      // якщо створення не вдасться (обрив мережі тощо), учень не лишиться
      // без обох записів, а щойно зайнятий слот звільняємо назад.
      try {
        await createBooking(user.uid, {
          date: newDate,
          time: selectedTime,
          serviceType: booking.serviceType,
          serviceId: booking.serviceId,
          serviceName: booking.serviceName,
          price: newPrice,
          manualPrice: manualPrice ?? undefined,
          surcharge: newSurcharge || undefined,
          discountAmt: (manualPrice != null || noDiscount) ? undefined : (discountHour || undefined),
          durationHours,
          studentName: booking.studentName,
          phone: booking.phone,
          rescheduledFrom: `${booking.date} ${booking.time}`,
          studentNote: booking.studentNote || undefined, // нотатка інструктору переходить на новий час
        })
      } catch (createErr) {
        await releaseSlotRange(newDate, selectedTime, durationHours).catch(() => {})
        // Новий час міг перетинатися зі старим уроком — повертаємо позначку зайнятості старому
        if (newDate === booking.date) await markSlotsUnavailable(booking.date, booking.time, durationHours, interval).catch(() => {})
        throw createErr
      }
      // Запрошення з черги на цей час використано — інакше банер створив би другий урок
      await closeOffersInRange(user.uid, newDate, selectedTime, durationHours).catch(() => {})
      // 3. Скасовуємо старий запис (відновлює старі слоти)
      await cancelBooking(user.uid, booking.id, { isReschedule: true })
      // 4. Закриваємо слоти (фантомні 30-хв + повна тривалість)
      await markSlotsUnavailable(newDate, selectedTime, durationHours, adminSettings.interval || 30)
      onDone()
    } catch (e) {
      showModalToast('Помилка: ' + e.message)
    } finally {
      setSaving(false)
    }
  }

  const summary = step === 3 && selectedDate && selectedTime ? calcNewPrice(formatDateYMD(selectedDate), selectedTime) : null
  const STEP_LABELS = ['Оберіть день', 'Оберіть час', 'Перевірте і підтвердіть']
  // «Сб, 12 грудня» — родовий відмінок місяця для підсумку
  const dayLabel = d => { const t = d.toLocaleDateString('uk-UA', { weekday: 'short', day: 'numeric', month: 'long' }); return t.charAt(0).toUpperCase() + t.slice(1) }

  return createPortal(
    <div className="dialog-backdrop show" onClick={e => e.target.classList.contains('dialog-backdrop') && onClose()} ref={el => el && (el.scrollTop = 0)}>
      {ModalToastEl}
      <div className="dialog">
        <div className="dialog-handle" />
        <div className="dialog-title" style={{ fontSize: 16, marginBottom: 4 }}><MetalIcon name="calendar" size={22}/> Перенести урок</div>
        <div style={{ fontSize: 12, color: 'var(--dim)', marginBottom: 14, textAlign: 'center' }}>
          {booking.serviceName} · {formatDateLabel(parseYMD(booking.date))} о {booking.time}
        </div>
        <div data-testid="rs-step" style={{ fontSize: 12, color: 'var(--dim)', marginBottom: 10, textAlign: 'center', fontWeight: 700 }}>
          Крок {step} з 3 · {STEP_LABELS[step - 1]}
        </div>

        {/* КРОК 1 — CALENDAR */}
        {step === 1 && <div className="cal-card" style={{ marginBottom: 14 }}>
          <div className="cal-head">
            <button className="cal-nav-btn" onClick={() => setViewMonth(m => new Date(m.getFullYear(), m.getMonth() - 1, 1))}>‹</button>
            <div className="cal-month">{getMonthName(viewMonth.getMonth())} {viewMonth.getFullYear()}</div>
            <button className="cal-nav-btn" onClick={() => setViewMonth(m => new Date(m.getFullYear(), m.getMonth() + 1, 1))}>›</button>
          </div>
          <div className="cal-weekdays">
            {['Пн','Вт','Ср','Чт','Пт','Сб','Нд'].map(d => <div key={d} className="cal-wd">{d}</div>)}
          </div>
          <div className="cal-days">
            {days.map((d, i) => {
              if (!d) return <div key={i} className="cal-day empty" />
              const disabled = isPast(d) || d > maxDate
              const isToday = isSameDay(d, today)
              const selected = selectedDate && isSameDay(d, selectedDate)
              const isCurrent = d && formatDateYMD(d) === booking.date
              const dateStr = formatDateYMD(d)
              const avail = monthAvail[dateStr]
              const availClass = (!disabled && !isCurrent) ? (avail ? `day-${avail}` : '') : ''
              return (
                <button
                  key={i}
                  data-testid={`rs-day-${dateStr}`}
                  className={`cal-day ${disabled || isCurrent ? 'disabled' : ''} ${isToday ? 'today' : ''} ${selected ? 'selected' : ''} ${availClass}`}
                  onClick={() => { if (disabled || isCurrent) return; if (!selected) { setSelectedDate(d); setSelectedTime(null) } setStep(2) }}
                  disabled={disabled || isCurrent}
                >
                  {d.getDate()}
                </button>
              )
            })}
          </div>
        </div>}

        {/* КРОК 2 — TIME SLOTS */}
        {step === 2 && selectedDate && (
          <>
            <div className="section-title" style={{ marginTop: 0 }}>
              Час · {formatDateLabel(selectedDate)}
            </div>
            {loading ? (
              <div style={{ textAlign:'center', padding:16 }}><div className="spinner" style={{ margin:'0 auto' }} /></div>
            ) : slotsList.length === 0 ? (
              <div style={{ textAlign:'center', color:'var(--dim)', fontSize:13, padding:16 }}>На цю дату немає слотів</div>
            ) : (
              <div className="slots-grid" style={{ marginBottom: 16 }}>
                {slotsList.map(slot => {
                  const unavail = slot.available === false || slot.overlapBlocked
                  const isSelected = selectedTime === slot.time
                  return (
                    <button
                      key={slot.time}
                      data-testid={`rs-slot-${slot.time}`}
                      className={`slot ${unavail ? 'taken' : ''} ${isSelected ? 'selected' : ''}`}
                      onClick={() => { if (!unavail) { setSelectedTime(slot.time); setStep(3) } }}
                      disabled={unavail}
                    >
                      <div className="slot-time">{slot.time}</div>
                    </button>
                  )
                })}
              </div>
            )}
          </>
        )}

        {/* КРОК 3 — ПІДСУМОК */}
        {summary && (
          <div data-testid="rs-summary" className="cal-card" style={{ marginBottom: 14, padding: '12px 14px', display: 'grid', gridTemplateColumns: 'auto 1fr', gap: '8px 12px', fontSize: 14, alignItems: 'baseline' }}>
            <span style={{ color: 'var(--dim)', fontSize: 12 }}>Було</span>
            <span style={{ color: 'var(--dim)', textDecoration: 'line-through', minWidth: 0 }}>{dayLabel(parseYMD(booking.date))} · {booking.time}</span>
            <span style={{ color: 'var(--dim)', fontSize: 12 }}>Стане</span>
            <span style={{ color: 'var(--text)', fontWeight: 800, minWidth: 0 }}>{dayLabel(selectedDate)} · {selectedTime}</span>
            {(summary.newPrice != null || booking.price != null) && <>
              <span style={{ color: 'var(--dim)', fontSize: 12 }}>Ціна</span>
              <span style={{ color: 'var(--text)', fontWeight: 700, minWidth: 0 }}>
                {booking.price != null && summary.newPrice !== booking.price
                  ? <><span style={{ color: 'var(--dim)', textDecoration: 'line-through' }}>{booking.price} ₴</span> → {summary.newPrice} ₴</>
                  : `${summary.newPrice ?? booking.price} ₴`}
              </span>
            </>}
          </div>
        )}

        <div className="dialog-actions">
          {step === 1
            ? <button className="dialog-btn secondary" onClick={onClose}>Скасувати</button>
            : <button className="dialog-btn secondary" data-testid="rs-back" onClick={() => setStep(s => s - 1)} disabled={saving}>‹ Назад</button>}
          {step === 3 && (
            <button
              className="dialog-btn primary"
              data-testid="reschedule-confirm"
              onClick={handleConfirm}
              disabled={!selectedDate || !selectedTime || saving}
            >
              {saving ? 'Зберігаємо...' : 'Перенести'}
            </button>
          )}
        </div>
      </div>
    </div>,
    document.body
  )
}

// ─── MAIN ────────────────────────────────────────────────────────
export default function BookingsTab({ user, profile, bookingsData }) {
  const { upcoming: upcomingRaw, completed: completedRaw, cancelledSoon: cancelledSoonRaw, loading } = bookingsData
  // Урок, який записав інструктор, може не мати назви послуги — беремо її зі списку послуг за serviceId
  const [services, setServices] = useState([])
  useEffect(() => { getAdminServices().then(setServices).catch(dbFail('bookings:services2')) }, [])
  const named = list => (list || []).map(b => (b.serviceName ? b : { ...b, serviceName: services.find(s => s.id === b.serviceId)?.name || 'Урок' }))
  const upcoming = named(upcomingRaw), completed = named(completedRaw), cancelledSoon = named(cancelledSoonRaw)
  // Історія: проведені/очікувані окремо від скасованих (скасовані згорнуті під кнопкою)
  const doneList = completed.filter(b => b.status !== 'cancelled')
  const cancelledList = completed.filter(b => b.status === 'cancelled')
  const [rescheduleBooking, setRescheduleBooking] = useState(null)
  const [cancelConfirmId, setCancelConfirmId] = useState(null)
  const [toast, setToast] = useState(null)
  const [showAllCompleted, setShowAllCompleted] = useState(false)
  const [showCancelled, setShowCancelled] = useState(false) // скасовані в історії — згорнуті
  const [noteOpenId, setNoteOpenId] = useState(null)
  const [reviewBk, setReviewBk] = useState(null) // запис, для якого відкрито вікно відгуку
  const [calOpenId, setCalOpenId] = useState(null) // яка картка розгорнула вибір календаря
  const [noteDraft, setNoteDraft] = useState('')
  const [confirmingId, setConfirmingId] = useState(null) // запис, присутність на якому саме підтверджується
  const [lateSent, setLateSent] = useState(null) // { id, min } — кому і на скільки вже повідомили про запізнення
  const [lateSending, setLateSending] = useState(false)
  const [ratingDraft, setRatingDraft] = useState(null) // { id, text } — коментар до оцінки уроку, що редагується
  const [ratingSaving, setRatingSaving] = useState(false)
  const [gReviewHidden, setGReviewHidden] = useState(() => googleReviewHidden(user?.uid))
  const weather = useWeekWeather()
  const scrolledTo = useRef(null)

  // Перехід із push-нагадування (?confirm=<id>) — прокрутити до запису з кнопкою «Підтверджую»
  useEffect(() => {
    const id = new URLSearchParams(window.location.search).get('confirm')
    if (!id || !upcoming.some(b => b.id === id)) return
    const el = document.getElementById(`bk-${id}`)
    if (!el || scrolledTo.current === id) return
    scrolledTo.current = id // лише один раз: список оновлюється часто, сторінка не має стрибати
    el.scrollIntoView({ block: 'center', behavior: 'smooth' })
  }, [upcoming])

  // Онлайн-оплата уроку: ?pay=<id> — прокрутити до запису з кнопкою «Оплатити»; ?paid=<id> — повернення зі сторінки банку
  const [payingId, setPayingId] = useState(null)
  useEffect(() => {
    const qs = new URLSearchParams(window.location.search)
    const id = qs.get('pay') || qs.get('paid')
    if (!id || !upcoming.some(b => b.id === id)) return
    const el = document.getElementById(`bk-${id}`)
    if (!el || scrolledTo.current === id) return
    scrolledTo.current = id // лише один раз: список оновлюється часто, сторінка не має стрибати
    el.scrollIntoView({ block: 'center', behavior: 'smooth' })
  }, [upcoming])
  useEffect(() => {
    if (!new URLSearchParams(window.location.search).get('paid')) return
    setToast({ msg: 'Дякуємо! Статус оплати оновиться за хвилину', type: 'success' })
    const t = setTimeout(() => setToast(null), 3200)
    return () => clearTimeout(t)
  }, [])
  const payErr = code => ({ // функція: adminSettings оголошено нижче
    'too-early': `Оплата відкриється за ${adminSettings.payments?.notifyHours ?? 24} год до уроку`,
    'deadline-passed': 'Час на оплату минув',
    'already-paid': 'Урок уже оплачено',
    'past': 'Урок уже почався',
    'not-required': 'Для цього уроку онлайн-оплата не потрібна',
  })[code]
  const doPay = async (b) => {
    if (payingId) return
    setPayingId(b.id)
    try { window.location.assign(await requestLessonPayment(b.id)) }
    catch (e) { showToast(payErr(e.message) || 'Не вдалося відкрити оплату. Спробуйте ще раз', 'error'); setPayingId(null) }
  }

  const doConfirm = async (b) => {
    if (confirmingId) return
    setConfirmingId(b.id)
    if (!(await waitConnected())) { setConfirmingId(null); showToast(NO_CONNECTION, 'error'); return }
    try { await confirmAttendance(user.uid, b.id); showToast('Дякуємо! Інструктор побачить підтвердження') }
    catch { showToast('Не вдалося підтвердити', 'error') }
    finally { setConfirmingId(null) }
  }
  const [adminSettings, setAdminSettings] = useState({ studentCanCancel: true, studentCanReschedule: true, minChangeHours: 24 })

  useEffect(() => {
    getAdminSettings().then(s => setAdminSettings(s)).catch(dbFail('bookings:settings2'))
  }, [])

  const changeWindowHours = adminSettings.minChangeHours ?? 24

  const sendLate = async (b, min) => {
    if (lateSending) return
    setLateSending(true)
    if (!(await waitConnected())) { setLateSending(false); showToast(NO_CONNECTION, 'error'); return }
    try {
      await sendStudentMessage(user.uid, `⏱ Запізнююсь на ${min} хв на урок о ${b.time}. Вибачте!`)
      setLateSent({ id: b.id, min })
      showToast('Інструктора повідомлено')
    } catch {
      showToast('Не вдалося надіслати', 'error')
    } finally {
      setLateSending(false)
    }
  }

  const googleReviewUrl = typeof adminSettings.googleReviewUrl === 'string' && /^https:\/\//i.test(adminSettings.googleReviewUrl)
    ? adminSettings.googleReviewUrl : ''
  const googleReviewAfter = Number(adminSettings.googleReviewAfter) > 0 ? Number(adminSettings.googleReviewAfter) : 5
  const lessonsDone = doneList.filter(b => b.status === 'confirmed').length
  const showGoogleReview = !!googleReviewUrl && !gReviewHidden && lessonsDone >= googleReviewAfter

  // Пакети уроків: залишок годин і купівля (ціни задає інструктор: admin_settings/payments/packages)
  const [packages, setPackages] = useState({})
  useEffect(() => (user?.uid ? subscribeLessonPackages(user.uid, setPackages) : undefined), [user?.uid])
  const hoursLeft = Object.values(packages).filter(p => p?.status === 'active').reduce((sum, p) => sum + (Number(p.hoursLeft) || 0), 0)
  const packageOffers = Object.entries(adminSettings.payments?.packages || {})
    .map(([id, v]) => ({ id, hours: Number((/^h(\d+)$/.exec(id) || [])[1]) || 0, price: Math.round(Number(v?.price) || 0) }))
    .filter(o => o.hours > 0 && o.hours % 5 === 0 && o.price > 0)
    .sort((a, b) => a.hours - b.hours)
  const [buyingPkg, setBuyingPkg] = useState(null)
  // Повернення пакета учнем: сума як на сервері (lessonPayments.packageRefundAmount)
  const pkgRefund = (p) => {
    const hours = Number(p?.hours) || 0, left = Number(p?.hoursLeft) || 0, amount = Number(p?.amount) || 0
    if (!hours || left <= 0 || amount <= 0) return 0
    if (typeof p.usedValue === 'number') return Math.max(0, Math.floor(amount - p.usedValue))
    return Math.floor((amount * Math.min(left, hours)) / hours)
  }
  const [refundAsk, setRefundAsk] = useState(null) // id пакета, для якого показано підтвердження
  const [refundBusy, setRefundBusy] = useState(false)
  const REFUND_ERR = { 'nothing-to-refund': 'Повертати нічого: проведені уроки вже покривають суму пакета', 'not-active': 'Пакет уже повернено' }
  const doRefund = async (id) => {
    if (refundBusy) return
    setRefundBusy(true)
    try { const amt = await refundMyPackage(id); showToast(`Повернення ${amt} ₴ оформлено, гроші надійдуть на картку`) }
    catch (e) { showToast(REFUND_ERR[e.message] || 'Не вдалося оформити повернення. Спробуйте ще раз', 'error') }
    finally { setRefundBusy(false); setRefundAsk(null) }
  }
  const activePackages = Object.entries(packages).filter(([, p]) => p?.status === 'active' && (Number(p.hoursLeft) || 0) > 0)
  // Повернулись зі сторінки банку кнопкою «Назад» (сторінка з кешу) — знімаємо «Зачекайте…»
  useEffect(() => {
    const onShow = (e) => { if (e.persisted) { setBuyingPkg(null); setPayingId(null) } }
    window.addEventListener('pageshow', onShow)
    return () => window.removeEventListener('pageshow', onShow)
  }, [])
  const buyPackage = async (o) => {
    if (buyingPkg) return
    setBuyingPkg(o.id)
    try { window.location.assign(await requestLessonPayment({ packageId: o.id })) }
    catch { showToast('Не вдалося відкрити оплату. Спробуйте ще раз', 'error'); setBuyingPkg(null) }
  }


  const toastTimer = useRef(null)
  const showToast = (msg, type = 'success') => {
    setToast({ msg, type })
    clearTimeout(toastTimer.current)
    toastTimer.current = setTimeout(() => setToast(null), 3200)
  }

  const handleCancel = async (booking) => {
    if (adminSettings.studentCanCancel === false) {
      showToast('Самостійна відміна вимкнена. Зверніться до інструктора.', 'error')
      return
    }
    if (hoursUntilLesson(booking) < changeWindowHours) {
      showToast(`Скасувати урок можна не пізніше ніж за ${changeWindowHours} год до початку. Зверніться до інструктора.`, 'error')
      return
    }
    if (cancelConfirmId !== booking.id) {
      setCancelConfirmId(booking.id)
      return
    }
    setCancelConfirmId(null)
    if (!(await waitConnected())) { showToast(NO_CONNECTION, 'error'); return }
    try {
      await cancelBooking(user.uid, booking.id)
      // Завчасно — гроші чи години повертає сервер сам; пізно — вирішує інструктор
      const pays = adminSettings.payments, isPkg = booking.payment?.method === 'package'
      const autoBack = hoursUntilLesson(booking) >= (Number(pays?.refundCutoffHours) || 24) && (isPkg || pays?.autoRefundStudentCancel !== false)
      showToast(`Урок ${formatDateLabel(parseYMD(booking.date))} о ${booking.time} скасовано` + (booking.payment?.status !== 'paid' ? ''
        : autoBack ? (isPkg ? '. Години повернуться в пакет' : '. Кошти повернуться на картку автоматично')
        : ". Щодо повернення оплати інструктор зв'яжеться з вами"))
    } catch (e) {
      showToast('Помилка: ' + e.message, 'error')
    }
  }

  const renderCard = (b, isPast = false) => {
    const d = parseYMD(b.date)
    const endTime = b.time && b.durationHours
      ? (() => {
          const [h, m] = b.time.split(':').map(Number)
          const total = h * 60 + (m || 0) + b.durationHours * 60
          return `${String(Math.floor(total / 60)).padStart(2,'0')}:${String(total % 60).padStart(2,'0')}`
        })()
      : null
    const upcomingCard = !isPast && b.status !== 'cancelled'
    const cancelLocked = adminSettings.studentCanCancel === false || hoursUntilLesson(b) < changeWindowHours
    const rescheduleLocked = adminSettings.studentCanReschedule === false || hoursUntilLesson(b) < changeWindowHours
    const statusClass = b.status === 'confirmed' ? 'status-confirmed'
      : b.status === 'cancelled' ? 'status-cancelled' : 'status-pending'
    const statusText = b.status === 'confirmed' ? (isPast ? 'Завершено' : 'Підтверджено')
      : b.status === 'cancelled' ? 'Скасовано' : 'Очікує'

    // manualPrice — свідомий override адміна (кнопка "Редагувати ціну і
    // час"), замінює весь розрахунок цілком, без додавання надбавки.
    const lessonTotal = b.manualPrice != null ? b.manualPrice : (b.price || 0) // надбавка вже входить у price
    const surchargeNote = (b.manualPrice == null && b.surcharge > 0) ? ` (+${b.surcharge}₴)` : ''
    // Статус, таймер, оцінка, оплата, примітки: у минулих — під часом; у майбутніх — під шапкою на всю ширину
    const extras = (
      <div className={upcomingCard ? 'booking-extras' : undefined}>
          <div className="booking-status-row" style={{display:'flex',alignItems:'center',gap:6,flexWrap:'wrap',marginTop:4}}>
            {(b.status === 'confirmed' || b.status === 'cancelled') && <div className={`booking-status ${statusClass}`}>{statusText}</div>}
            {!isPast && b.status === 'confirmed' && lessonCountdown(b) && (
              <div style={{fontSize:11,fontWeight:700,color:'var(--warn, #fbbf24)',padding:'2px 7px',borderRadius:RAD.xs,background:'rgba(251,146,60,0.1)'}}>⏱ {lessonCountdown(b)}</div>
            )}
          </div>
{isPast && b.status !== 'cancelled' && (b.lessonRating >= 1 || b.lessonNote) && (
            <div style={{marginTop:6,padding:'7px 10px',borderRadius:RAD.sm,
              background:'rgba(251,191,36,0.08)',border:'1px solid rgba(251,191,36,0.25)',
              fontSize:11,color:'var(--text)',lineHeight:1.5,wordBreak:'break-word'}}>
              <span style={{fontSize:11,fontWeight:700,color:'#fbbf24',display:'block',marginBottom:2}}>Оцінка інструктора</span>
              {b.lessonRating >= 1 && <span style={{fontSize:15,letterSpacing:1,color:'#fbbf24'}}>{'★'.repeat(Math.min(5, Math.round(b.lessonRating)))}{'☆'.repeat(5 - Math.min(5, Math.round(b.lessonRating)))}</span>}
              {b.lessonNote && <div>{b.lessonNote}</div>}
            </div>
          )}
          {isPast && b.status === 'confirmed' && (
            <div style={{marginTop:6,display:'flex',alignItems:'center',gap:4,flexWrap:'wrap'}}>
              <span style={{fontSize:11,color:'var(--dim)',marginRight:2}}>Оцінка уроку:</span>
              {[1,2,3,4,5].map(star => (
                <span key={star} role="button" aria-label={`Оцінка ${star} з 5`} data-testid={`rate-${b.id}-${star}`}
                  onClick={() => {
                    rateBooking(user.uid, b.id, star).catch(() => showToast('Не вдалося зберегти оцінку', 'error'))
                    // Після першої оцінки одразу пропонуємо коментар
                    if (!b.rating && !b.ratingComment) setRatingDraft({ id: b.id, text: '' })
                  }}
                  style={{fontSize:22,cursor:'pointer',lineHeight:1,padding:'4px 2px',minWidth:32,minHeight:32,display:'inline-flex',alignItems:'center',justifyContent:'center',boxSizing:'border-box',
                    color:(b.rating || 0) >= star ? '#fbbf24' : 'rgba(127,127,127,0.35)',transition:'color 0.15s'}}>★</span>
              ))}
            </div>
          )}
          {isPast && b.status === 'confirmed' && (b.rating >= 1 || b.ratingComment) && (
            ratingDraft?.id === b.id ? (
              <div data-testid={`rating-comment-${b.id}`} style={{marginTop:6}}>
                <textarea value={ratingDraft.text} maxLength={500} rows={2} autoFocus
                  onChange={e => setRatingDraft({ id: b.id, text: e.target.value })}
                  placeholder="Що сподобалось, а що ні? Бачить лише інструктор"
                  style={{width:'100%',boxSizing:'border-box',resize:'none',borderRadius:RAD.sm,padding:8,fontSize:16,fontFamily:'inherit',
                    background:'rgba(0,0,0,0.2)',color:'var(--text)',border:'1px solid rgba(255,255,255,0.14)',outline:'none'}}/>
                <div style={{display:'flex',gap:8,marginTop:6}}>
                  <button data-testid={`rating-comment-save-${b.id}`} disabled={ratingSaving}
                    onClick={async () => {
                      setRatingSaving(true)
                      try { await saveRatingComment(user.uid, b.id, ratingDraft.text); setRatingDraft(null); showToast('Дякуємо! Інструктор побачить') }
                      catch { showToast('Не вдалося зберегти', 'error') }
                      finally { setRatingSaving(false) }
                    }}
                    style={{padding:'7px 14px',borderRadius:RAD.sm,border:'none',background:'linear-gradient(145deg,#fbbf24,#d97706)',color:'#1f1300',fontSize:12,fontWeight:800,fontFamily:'inherit',cursor:'pointer'}}>
                    {ratingSaving ? 'Зберігаю…' : 'Зберегти'}
                  </button>
                  <button onClick={() => setRatingDraft(null)}
                    style={{padding:'7px 12px',borderRadius:RAD.sm,border:'1px solid rgba(255,255,255,0.12)',background:'transparent',color:'var(--dim)',fontSize:12,fontWeight:700,fontFamily:'inherit',cursor:'pointer'}}>
                    Пізніше
                  </button>
                </div>
              </div>
            ) : b.ratingComment ? (
              <div style={{marginTop:4,fontSize:11,color:'var(--dim)',lineHeight:1.45,wordBreak:'break-word'}}>
                Ваш коментар (бачить лише інструктор): {b.ratingComment}{' '}
                <span role="button" onClick={() => setRatingDraft({ id: b.id, text: b.ratingComment })} style={{color:'var(--text)',fontWeight:700,cursor:'pointer'}}>Змінити</span>
              </div>
            ) : (
              <button data-testid={`rating-comment-add-${b.id}`} onClick={() => setRatingDraft({ id: b.id, text: '' })}
                style={{marginTop:4,padding:0,border:'none',background:'none',color:'var(--dim)',fontSize:11,fontWeight:700,fontFamily:'inherit',cursor:'pointer',textDecoration:'underline'}}>
                + Коментар до оцінки (бачить лише інструктор)
              </button>
            )
          )}
          {isPast && b.status === 'confirmed' && (b.reviewed ? (
            <div className="booking-meta" style={{ marginTop: 6 }}>
              <span style={{display:'inline-flex',alignItems:'center',gap:5}}><MetalIcon name="edit" size={16}/>Відгук залишено — дякуємо!</span>
            </div>
          ) : (
            <button onClick={() => setReviewBk(b)} style={{marginTop:6,padding:'7px 12px',borderRadius:RAD.sm,border:'1px solid rgba(251,191,36,0.45)',background:'rgba(251,191,36,0.1)',color:'var(--text)',fontFamily:'inherit',fontSize:12,fontWeight:700,cursor:'pointer'}}>
              <span style={{display:'inline-flex',alignItems:'center',gap:5}}><MetalIcon name="edit" size={16}/>Залишити відгук</span>
            </button>
          ))}
          {b.payment?.status === 'paid' && (
            <div className="booking-meta" style={{ color: '#4caf50', marginTop: 4 }}>💳 Оплачено{b.payment.method === 'package' ? ' з пакета' : b.payment.paidAmount ? ` ${b.payment.paidAmount} ₴` : ''}</div>
          )}
          {b.payment?.status === 'refunded' && (
            <div className="booking-meta" style={{ color: 'var(--dim)', marginTop: 4 }}>↩️ Кошти повернено</div>
          )}
          {b.status === 'cancelled' && b.cancelledBy === 'payment_timeout' && (
            <div className="booking-meta" style={{ color: 'var(--dim)', marginTop: 4 }}>Скасовано: оплата не надійшла вчасно</div>
          )}
          {!isPast && b.status !== 'cancelled' && b.studentConfirmed && (
            <div className="booking-meta" style={{ color: '#4caf50', marginTop: 4 }}>
              <MetalIcon name="check" size={16}/> Ви підтвердили присутність
            </div>
          )}
          {!isPast && b.status !== 'cancelled' && (cancelLocked || rescheduleLocked) && (
            <div className="booking-meta" style={{ color: 'var(--dim)', marginTop: 4 }}>
              <MetalIcon name="hourglass" size={16}/> Зміни/скасування — не пізніше ніж за {changeWindowHours} год
            </div>
          )}
      </div>
    )
    return (
      <div key={b.id} id={`bk-${b.id}`} className={`booking-card${upcomingCard ? ' booking-card--stack' : ''}`} data-testid={`booking-${b.id}`} data-status={b.status} style={isPast ? {opacity:0.92} : {}}>
        <div className={upcomingCard ? 'booking-head' : 'booking-head booking-head--inline'}>
        <div className="booking-date">
          <div className="booking-day">{d.getDate()}</div>
          <div className="booking-mon">{getMonthShort(d.getMonth())}</div>
        </div>
        <div className="booking-body">
          <div className="booking-time">
            <span>{b.time}{endTime ? ' —' : ''}</span>{endTime ? <> <span>{endTime}</span></> : null}
          </div>
          <div className="booking-type">
            {b.serviceName} · {b.durationHours || 1}{'\u00A0'}год
            {!upcomingCard && lessonTotal > 0 && (
              <span style={{marginLeft:6, color:'var(--gold)', fontWeight:700}}>
                {lessonTotal} ₴{surchargeNote}
              </span>
            )}
          </div>
          {!upcomingCard && extras}
        </div>
        {/* Майбутній урок: ціна окремо праворуч, крупно */}
        {upcomingCard && lessonTotal > 0 && (
          <div className="booking-price" data-testid={`price-${b.id}`}>
            <div>{lessonTotal} ₴</div>
            {surchargeNote && <div className="booking-price-sub">{surchargeNote.trim()}</div>}
          </div>
        )}
        </div>
        {upcomingCard && extras}
        {/* Майбутній урок (варіант 3): оплата й дії на всю ширину під шапкою, чотири однакові кнопки в ряд */}
        {upcomingCard && (
          <div className="booking-full">
          {/* Онлайн-оплата: стан пише сервер (bookings/{uid}/{id}/payment) */}
          {!isPast && b.status !== 'cancelled' && b.noPayment !== true && hoursUntilLesson(b) > 0 && (b.payment?.status === 'awaiting' || (payOptional && !b.payment?.status && ((b.createdBy !== 'admin' && b.origCreatedBy !== 'admin') || adminSettings.payments?.requireForAdminBookings === true) && Number(b.createdAt) >= (Number(adminSettings.payments?.enabledAt) || 0) && b.source !== 'finddrive' && lessonTotal > 0)) && (
            <div>
              <button data-testid={`pay-${b.id}`} className="neo-btn booking-pay-btn" disabled={payingId === b.id} onClick={() => doPay(b)}>
                💳 {payingId === b.id ? 'Відкриваю оплату…' : `Оплатити ${b.payment?.amount || lessonTotal} ₴`}
              </button>
              {b.payment?.deadlineAt && (
                <div className="booking-meta" style={{ color: 'var(--dim)', marginTop: 6, textAlign: 'center' }}>
                  {(b.payment.optional === true || (b.payment.optional == null && payOptional)) ? 'Можна оплатити онлайн до початку уроку' : <>Оплатіть до {new Date(b.payment.deadlineAt).toLocaleString('uk', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}, інакше урок скасується</>}
                </div>
              )}
            </div>
          )}
          {/* Підтвердження присутності — за 48 год до уроку (нагадування за 24 і 2 год ведуть сюди) */}
          {!isPast && b.status !== 'cancelled' && !b.studentConfirmed && hoursUntilLesson(b) > 0 && hoursUntilLesson(b) <= 48 && (
            <button data-testid={`confirm-${b.id}`} className="neo-btn card-btn--ok" disabled={confirmingId === b.id} onClick={() => doConfirm(b)}>
              <MetalIcon name="check" size={16}/>{confirmingId === b.id ? 'Підтверджую…' : 'Підтверджую, буду'}
            </button>
          )}
          {cancelConfirmId === b.id ? (
            <div className="grid-2">
              <button className="cal-add-btn card-btn" onClick={() => setCancelConfirmId(null)}>Ні</button>
              <button className="cal-add-btn card-btn card-btn--danger" data-testid="cancel-yes" onClick={() => handleCancel(b)}>Так, скасувати</button>
            </div>
          ) : (
            <div className="grid-4">
              <button className="cal-add-btn card-btn card-btn--col" aria-expanded={calOpenId === b.id} onClick={() => setCalOpenId(calOpenId === b.id ? null : b.id)}>
                <MetalIcon name="calendar" size={22}/><span>Календар</span>
              </button>
              <button className="cal-add-btn card-btn card-btn--col" aria-expanded={noteOpenId === b.id} onClick={()=>{ if (noteOpenId === b.id) { setNoteOpenId(null) } else { setNoteOpenId(b.id); setNoteDraft(b.studentNote||'') } }}>
                <MetalIcon name="chat" size={22}/><span>Нотатка</span>
              </button>
              <button className="cal-add-btn card-btn card-btn--col" data-testid="reschedule-btn"
                title={rescheduleLocked ? `Перенесення доступне не пізніше ніж за ${changeWindowHours} год` : 'Перенести'}
                onClick={() => !rescheduleLocked && setRescheduleBooking(b)} disabled={rescheduleLocked}
                style={rescheduleLocked ? { opacity: 0.4 } : undefined}>
                <MetalIcon name="swap" size={22}/><span>Перенести</span>
              </button>
              <button className="cal-add-btn card-btn card-btn--col card-btn--danger" data-testid="cancel-btn"
                title={cancelLocked ? `Скасування доступне не пізніше ніж за ${changeWindowHours} год` : 'Скасувати'}
                onClick={() => handleCancel(b)} disabled={cancelLocked}
                style={cancelLocked ? { opacity: 0.4 } : undefined}>
                <MetalIcon name="cross" size={22}/><span>Скасувати</span>
              </button>
            </div>
          )}
          {calOpenId === b.id && (
            <div className="grid-2">
              <a href={googleCalendarLink(b)} onClick={e => { setCalOpenId(null); onGoogleCalendarClick(e, b) }} target="_blank" rel="noopener noreferrer" className="cal-add-btn card-btn">
                <MetalIcon name="calendar" size={18}/>Google Calendar
              </a>
              <button className="cal-add-btn card-btn" onClick={() => { downloadICS(b); setCalOpenId(null) }}>
                <MetalIcon name="apple" size={18}/>Apple Calendar
              </button>
            </div>
          )}
          {noteOpenId === b.id && (
            <div>
              <textarea
                value={noteDraft}
                onChange={e=>setNoteDraft(e.target.value)}
                placeholder="Що хочете відпрацювати на уроці?"
                maxLength={150}
                rows={2}
                style={{width:'100%',padding:'8px 10px',borderRadius:RAD.sm,border:'1px solid rgba(99,211,120,0.25)',background:'rgba(99,211,120,0.05)',color:'var(--text)',fontSize:13,fontFamily:'inherit',resize:'none',boxSizing:'border-box',outline:'none',marginBottom:8}}
              />
              <div className="grid-2">
                <button className="cal-add-btn card-btn" onClick={()=>setNoteOpenId(null)}>Скасувати</button>
                <button className="cal-add-btn card-btn card-btn--ok" onClick={()=>{saveStudentNote(user.uid,b.id,noteDraft.trim()).catch(dbFail('bookings:note','Нотатку не збережено. Перевірте інтернет.'));setNoteOpenId(null);}}>Зберегти</button>
              </div>
            </div>
          )}
          {b.studentNote && noteOpenId !== b.id && (
            <div className="booking-meta" style={{color:'var(--dim)',wordBreak:'break-word'}}><MetalIcon name="chat" size={16}/> {b.studentNote}</div>
          )}
          </div>
        )}
        {isPast && (() => {
          const lessonBadges = Object.values(profile?.badges || {}).filter(bd => bd.bookingId === b.id)
          if (!lessonBadges.length) return null
          return (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 3, flexShrink: 0, alignItems: 'center' }}>
              {lessonBadges.map((bd, i) => (
                <span key={i} title={bd.label} style={{ fontSize: 18, lineHeight: 1 }}>{bd.icon}</span>
              ))}
            </div>
          )
        })()}
      </div>
    )
  }

  if (loading) {
    return <div style={{textAlign:'center', padding:'60px'}}><div className="spinner" style={{margin:'0 auto'}}></div></div>
  }

  // Режим оплати: off | optional | required (старі налаштування — лише enabled)
  const payModeOn = ['optional', 'required'].includes(adminSettings.payments?.mode) || (adminSettings.payments?.mode == null && adminSettings.payments?.enabled === true)
  const packagesOn = hoursLeft > 0 || (payModeOn && packageOffers.length > 0)
  const payOptional = adminSettings.payments?.mode === 'optional'
  const pkgN = packageOffers.length
  const pkgCols = pkgN <= 3 ? Math.max(pkgN, 1) : pkgN % 3 === 0 ? 3 : pkgN % 2 === 0 ? 2 : 3

  return (
    <div className="fade-up">
      {packagesOn && (
        <div data-testid="packages-card" className="neo-win" style={{marginTop:12}}>
          <div style={{display:'flex',alignItems:'baseline',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
            <span style={{fontSize:14,fontWeight:800,color:'var(--text)'}}>Пакет уроків</span>
            <span data-testid="packages-left" style={{fontSize:13,fontWeight:800,color:hoursLeft > 0 ? '#4caf50' : 'var(--dim)'}}>Залишок: {Math.round(hoursLeft * 100) / 100} год</span>
          </div>
          {hoursLeft > 0 && <div style={{fontSize:11,color:'var(--dim)',marginTop:3}}>Уроки оплачуються з пакета автоматично за {adminSettings.payments?.notifyHours ?? 24} год до початку</div>}
          {packageOffers.length > 0 && (
            // Кнопки на всю ширину й однакові: рівні колонки (4 → 2×2, 6 → 3×2), однакова висота
            <div style={{display:'grid',gridTemplateColumns:`repeat(${pkgCols}, minmax(0, 1fr))`,gap:8,marginTop:10}}>
              {packageOffers.map(o => (
                <button key={o.id} data-testid={`buy-${o.id}`} disabled={!!buyingPkg} onClick={() => buyPackage(o)}
                  className="neo-btn" style={{minHeight:56,flexDirection:'column',opacity:buyingPkg && buyingPkg !== o.id ? 0.5 : 1}}>
                  <span>{o.hours} год</span>
                  <span style={{fontWeight:700,color:'var(--gold)'}}>{buyingPkg === o.id ? 'Зачекайте…' : `${o.price} ₴`}</span>
                </button>
              ))}
            </div>
          )}
          {activePackages.map(([id, p]) => {
            const amt = pkgRefund(p)
            return (
              <div key={id} style={{marginTop:12}}>
                <div style={{fontSize:12,color:'var(--text)',fontWeight:700}}>Пакет {p.hours} год · лишилось {p.hoursLeft} год</div>
                {amt > 0 && (refundAsk === id ? (
                  <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:8,marginTop:8}}>
                    <button data-testid={`refund-no-${id}`} disabled={refundBusy} onClick={() => setRefundAsk(null)} className="neo-btn">Ні</button>
                    <button data-testid={`refund-yes-${id}`} disabled={refundBusy} onClick={() => doRefund(id)} className="neo-btn card-btn--danger">{refundBusy ? 'Зачекайте…' : `Так, повернути ${amt} ₴`}</button>
                  </div>
                ) : (
                  <button data-testid={`refund-${id}`} onClick={() => setRefundAsk(id)} className="neo-btn" style={{marginTop:8}}>Повернути пакет · {amt} ₴</button>
                ))}
              </div>
            )
          })}
          {(packageOffers.length > 0 || activePackages.length > 0) && (
            <div data-testid="packages-refund-rule" style={{fontSize:11,color:'var(--dim)',marginTop:8,lineHeight:1.4}}>
              Пакет можна повернути будь-коли кнопкою «Повернути пакет». Проведені уроки тоді рахуються за звичайною ціною, решта суми одразу повертається на картку, а години пакета обнуляються.
            </div>
          )}
        </div>
      )}
      {upcoming.length === 0 && completed.length === 0 && cancelledSoon.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-emoji"><MetalIcon name="calendar" size={56}/></div>
          <div className="empty-state-title">Поки нема записів</div>
          <div className="empty-state-desc">Перейди на вкладку Запис і вибери час уроку</div>
        </div>
      ) : (
        <>
          {upcoming.length > 0 && (() => {
            // Сьогоднішні уроки, що вже закінчились, не вважаємо «наступним»
            const next = upcoming.find(b => lessonEndMs(b) > Date.now())
            if (!next) return null
            const hrs = hoursUntilLesson(next)
            const d = parseYMD(next.date)
            const countdown = !isFinite(hrs) ? '' : hrs <= 0 ? 'Триває зараз' : hrs < 1 ? 'Менше за годину' : hrs < 24 ? `Через ${Math.round(hrs)} год` : `Через ${Math.round(hrs / 24)} дн`
            return (
              <div className="neo-win">
                <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',marginBottom:10}}>
                  <div style={{fontSize:11,color:'var(--dim)',fontWeight:700,textTransform:'uppercase',letterSpacing:1}}>Наступний урок</div>
                  {countdown && <div style={{fontSize:11,fontWeight:800,padding:'3px 9px',borderRadius:RAD.sm,color:'#6b9bff',background:'rgba(107,155,255,0.12)'}}>{countdown}</div>}
                </div>
                <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:10}}>
                  <div style={{fontSize:28,fontWeight:900,color:'var(--text)',lineHeight:1}}>{next.time}</div>
                  {weather[next.date] && (
                    <div data-testid="next-weather" style={{display:'flex',alignItems:'center',gap:6,fontSize:13,fontWeight:700,color:'var(--text)',minWidth:0}}>
                      <WeatherIcon kind={weather[next.date].kind} size={22}/>
                      <span style={{whiteSpace:'nowrap'}}>{weather[next.date].rangeText}</span>
                    </div>
                  )}
                </div>
                <div style={{fontSize:14,fontWeight:700,color:'var(--text)',margin:'4px 0 2px'}}>{d.getDate()} {getMonthShort(d.getMonth())}{next.serviceName ? ` · ${next.serviceName}` : ''}</div>
                <div style={{fontSize:12,color:'var(--dim)',marginBottom:12}}>{next.durationHours || 1} год · Верховинна, 44</div>
                {next.status !== 'cancelled' && isFinite(hrs) && hrs <= 3 && (
                  <div data-testid="late-row" style={{marginBottom:12}}>
                    <div style={{fontSize:12,fontWeight:800,color:'var(--text)',marginBottom:8}}>⏱ Запізнююсь</div>
                    <div style={{display:'grid',gridTemplateColumns:`repeat(${LATE_MINUTES.length}, minmax(0, 1fr))`,gap:8}}>
                      {LATE_MINUTES.map(min => {
                        const sent = lateSent?.id === next.id && lateSent.min === min
                        return (
                          <button key={min} data-testid={`late-${min}`} disabled={lateSending} onClick={() => sendLate(next, min)} className={`neo-btn${sent ? ' card-btn--ok' : ''}`} style={{minHeight:36,padding:'6px 4px',fontSize:12}}>{min} хв</button>
                        )
                      })}
                    </div>
                    {lateSent?.id === next.id && (
                      <div style={{fontSize:11,color:'var(--dim)',marginTop:5}}>Інструктор отримав: запізнююсь на {lateSent.min} хв</div>
                    )}
                  </div>
                )}
                <div className="booking-cal-row">
                  <a href={googleCalendarLink(next)} onClick={e => onGoogleCalendarClick(e, next)} target="_blank" rel="noopener noreferrer" className="cal-add-btn"><MetalIcon name="calendar" size={18}/>Google Calendar</a>
                  <button className="cal-add-btn" onClick={() => downloadICS(next)}><MetalIcon name="apple" size={18}/>Apple Calendar</button>
                </div>
              </div>
            )
          })()}
          {showGoogleReview && (
            <div data-testid="google-review-card" className="neo-win">
              <div style={{fontSize:14,fontWeight:800,color:'var(--text)',marginBottom:4}}>Подобаються уроки?</div>
              <div style={{fontSize:12,color:'var(--dim)',lineHeight:1.45,marginBottom:10}}>Залиште, будь ласка, відгук на Google Картах. Це допомагає іншим знайти інструктора.</div>
              <div className="grid-2">
                <a data-testid="google-review-go" href={googleReviewUrl} target="_blank" rel="noopener noreferrer"
                  onClick={() => { setGoogleReviewState(user.uid, { done: true }); setGReviewHidden(true) }}
                  className="neo-btn neo-btn--primary">
                  Залишити відгук
                </a>
                <button data-testid="google-review-later"
                  onClick={() => { setGoogleReviewState(user.uid, { snoozeUntil: Date.now() + 30 * 86400000 }); setGReviewHidden(true) }}
                  className="neo-btn">
                  Не зараз
                </button>
              </div>
            </div>
          )}
          {upcoming.length > 0 && (
            <>
              <div className="section-title" style={{ fontSize: 14, fontWeight: 800, color: 'var(--text)', textAlign: 'center' }}>Найближчі</div>
              {upcoming.map(b => renderCard(b))}
            </>
          )}
          {cancelledSoon.length > 0 && (
            <>
              <div className="section-title" style={{ fontSize: 14, fontWeight: 800, color: 'var(--text)', textAlign: 'center' }}>Скасовані</div>
              {cancelledSoon.map(b => renderCard(b, true))}
            </>
          )}
          {completed.length > 0 && (
            <>
              <div className="section-title" style={{ fontSize: 14, fontWeight: 800, color: 'var(--text)', textAlign: 'center' }}>Завершені ({doneList.length})</div>
              {(showAllCompleted ? doneList : doneList.slice(0, 10)).map(b => renderCard(b, true))}
              {cancelledList.length > 0 && (
                <button onClick={() => setShowCancelled(v => !v)} className="neo-btn" style={{margin:'8px 0 16px'}}>{showCancelled ? '▲ Сховати скасовані' : `▼ Показати скасовані (${cancelledList.length})`}</button>
              )}
              {showCancelled && cancelledList.map(b => renderCard(b, true))}
              {doneList.length > 10 && (
                <button
                  onClick={() => setShowAllCompleted(v => !v)}
                  className="neo-btn" style={{margin:'8px 0 16px'}}
                >
                  {showAllCompleted ? '▲ Сховати' : `▼ Показати всі (${doneList.length})`}
                </button>
              )}
            </>
          )}
        </>
      )}

      {rescheduleBooking && (
        <RescheduleModal
          booking={rescheduleBooking}
          otherBookings={[...upcoming, ...completed].filter(b => b.id !== rescheduleBooking.id)}
          user={user}
          profile={profile}
          onClose={() => setRescheduleBooking(null)}
          onDone={() => { setRescheduleBooking(null); showToast('Урок перенесено') }}
        />
      )}

      {toast && (
        <div style={{
          position:'fixed', bottom:90, left:'50%', transform:'translateX(-50%)',
          background:'var(--surface)', color: toast.type === 'error' ? 'var(--accent)' : 'var(--green)',
          padding:'11px 18px', borderRadius:RAD.md, fontSize:13, fontWeight:600,
          boxShadow:'var(--shadow)', zIndex:9999, maxWidth:340, width:'calc(100% - 32px)',
          borderLeft: `3px solid ${toast.type === 'error' ? 'var(--accent)' : 'var(--green)'}`,
          animation:'fadeInUp .2s ease', pointerEvents:'none',
        }}>
          {toast.type !== 'error' && '✓ '}{toast.msg}
        </div>
      )}
      {reviewBk && (
        <ReviewModal user={user} profile={profile} booking={reviewBk}
          onClose={() => setReviewBk(null)}
          onDone={() => setReviewBk(null)} />
      )}
    </div>
  )
}
