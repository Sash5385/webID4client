// Погода на найближчий тиждень (Київ, місце зустрічі — Верховинна, 44).
// Джерело — Open-Meteo (безкоштовно, без ключа). Кеш у localStorage на 1 год,
// щоб не смикати API при кожному відкритті екрана.
import { useEffect, useState } from "react";

const LAT = 50.454;
const LON = 30.386;
const CACHE_KEY = "weather7d:v1";
const TTL_MS = 60 * 60 * 1000;
const URL = `https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}`
  + "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
  + "&timezone=Europe%2FKyiv&forecast_days=7";

// Коди WMO → іконка і коротка назва
export function weatherInfo(code) {
  if (code == null) return { icon: "", label: "" };
  if (code === 0) return { icon: "☀️", label: "ясно" };
  if (code <= 2) return { icon: "🌤️", label: "мінлива хмарність" };
  if (code === 3) return { icon: "☁️", label: "хмарно" };
  if (code === 45 || code === 48) return { icon: "🌫️", label: "туман" };
  if (code >= 51 && code <= 55) return { icon: "🌦️", label: "мряка" };
  if (code === 56 || code === 57 || code === 66 || code === 67) return { icon: "🧊", label: "ожеледь" };
  if (code >= 61 && code <= 65) return { icon: "🌧️", label: "дощ" };
  if (code >= 71 && code <= 77) return { icon: "🌨️", label: "сніг" };
  if (code >= 80 && code <= 82) return { icon: "🌧️", label: "злива" };
  if (code === 85 || code === 86) return { icon: "🌨️", label: "снігопад" };
  if (code >= 95) return { icon: "⛈️", label: "гроза" };
  return { icon: "☁️", label: "" };
}

const fmtT = (t) => {
  const n = Math.round(t);
  return `${n > 0 ? "+" : ""}${n}°`;
};

function parse(data) {
  const d = data?.daily;
  if (!d || !Array.isArray(d.time)) return {};
  const out = {};
  d.time.forEach((date, i) => {
    const max = d.temperature_2m_max?.[i];
    const min = d.temperature_2m_min?.[i];
    if (max == null || min == null) return;
    const code = d.weather_code?.[i];
    const info = weatherInfo(code);
    out[date] = {
      code,
      icon: info.icon,
      label: info.label,
      max: Math.round(max),
      min: Math.round(min),
      maxText: fmtT(max),
      rangeText: `${fmtT(min)}…${fmtT(max)}`,
      precip: d.precipitation_probability_max?.[i] ?? null,
    };
  });
  return out;
}

function readCache() {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    if (!raw) return null;
    const c = JSON.parse(raw);
    if (!c || typeof c.at !== "number" || !c.days) return null;
    return c;
  } catch { return null; }
}

let inflight = null;
async function loadWeather() {
  const c = readCache();
  if (c && Date.now() - c.at < TTL_MS) return c.days;
  if (!inflight) {
    inflight = fetch(URL)
      .then(r => (r.ok ? r.json() : Promise.reject(new Error(`weather ${r.status}`))))
      .then(json => {
        const days = parse(json);
        try { localStorage.setItem(CACHE_KEY, JSON.stringify({ at: Date.now(), days })); } catch { /* приватний режим */ }
        return days;
      })
      .catch(() => (c ? c.days : {}))  // немає мережі — старий кеш або нічого
      .finally(() => { inflight = null; });
  }
  return inflight;
}

// { "2026-12-21": { icon, label, maxText, rangeText, precip, ... }, ... } — до 7 днів від сьогодні
export function useWeekWeather() {
  const [days, setDays] = useState(() => readCache()?.days || {});
  useEffect(() => {
    let alive = true;
    loadWeather().then(d => { if (alive && d) setDays(d); });
    return () => { alive = false; };
  }, []);
  return days;
}
