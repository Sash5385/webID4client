import { useEffect } from 'react'

// «Туман» увімкнений за замовчуванням; вимикач у Профілі зберігає 'off' у localStorage
export const FOG_KEY = 'id4_fog'
export function isFogOn() {
  try { return localStorage.getItem(FOG_KEY) !== 'off' } catch { return true }
}
export function applyFog(on) {
  document.documentElement.setAttribute('data-fog', on ? 'on' : 'off')
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', on ? '#10141c' : '#1c1d21')
}

// Масштаб інтерфейсу: Мін / Середній / Макс (CSS zoom вмісту кабінету, зберігається в браузері)
export const UI_SCALES = [
  { id: 's', name: 'Мін',     zoom: 0.9 },
  { id: 'm', name: 'Середній', zoom: 1 },
  { id: 'l', name: 'Макс',    zoom: 1.15 },
]
const SCALE_EVENT = 'dp-scale'
export function readScale() {
  try {
    const v = localStorage.getItem('uiScale')
    return UI_SCALES.some(x => x.id === v) ? v : 'm'
  } catch { return 'm' }
}
export function applyUiScale(id) {
  const z = UI_SCALES.find(x => x.id === id)?.zoom || 1
  document.documentElement.style.setProperty('--ui-zoom', String(z)) // застосовується до вмісту кабінету (.cab-content); шапка й нижня панель не змінюються
}
// Збереження й застосування вибору (подія — щоб інші вкладки/компоненти підхопили зміну)
export function setUiScale(id) {
  if (!UI_SCALES.some(x => x.id === id)) return
  applyUiScale(id)
  try { localStorage.setItem('uiScale', id) } catch { /* сховище недоступне */ }
  window.dispatchEvent(new CustomEvent(SCALE_EVENT, { detail: id }))
}

// Палітри оформлення (styles/palettes.css, з Juno). «Стандартна» — поточний «Туман», без data-palette
export const PALETTES = [
  { id: 'fog',   name: 'Стандартная', colors: ['#60a5fa', '#818cf8', '#93c5fd'], bg: '#10141c' },
  { id: 'neon',  name: 'Неон-ніч',    colors: ['#ff3d9a', '#22d3ee', '#8b5cf6'], bg: '#0a0614' },
  { id: 'ocean', name: 'Океан',       colors: ['#14b8a6', '#0ea5e9', '#6366f1'], bg: '#04121c' },
]
const PALETTE_KEY = 'id4_palette'
export function readPalette() {
  try {
    const v = localStorage.getItem(PALETTE_KEY)
    return PALETTES.some(x => x.id === v) ? v : 'fog'
  } catch { return 'fog' }
}
export function applyPalette(id) {
  const pal = PALETTES.find(x => x.id === id) || PALETTES[0]
  if (pal.id === 'fog') document.documentElement.removeAttribute('data-palette')
  else document.documentElement.setAttribute('data-palette', pal.id)
  if (pal.id !== 'fog') document.querySelector('meta[name="theme-color"]')?.setAttribute('content', pal.bg)
  else document.querySelector('meta[name="theme-color"]')?.setAttribute('content', isFogOn() ? '#10141c' : '#1c1d21')
}
export function setPalette(id) {
  if (!PALETTES.some(x => x.id === id)) return
  applyPalette(id)
  try { localStorage.setItem(PALETTE_KEY, id) } catch { /* сховище недоступне */ }
}

export function useTheme() {
  const theme = 'dark'

  useEffect(() => {
    document.body.setAttribute('data-theme', theme)
    applyFog(isFogOn())
    applyPalette(readPalette())
    applyUiScale(readScale())
  }, [])

  return { theme, toggle: () => {}, setTheme: () => {} }
}
