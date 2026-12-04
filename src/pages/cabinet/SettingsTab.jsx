import { useState } from "react";
import { MetalIcon } from "../../MetalIcon";
import { APP_VERSION } from "../../version.js";
import { useTheme, UI_SCALES, readScale, setUiScale, PALETTES, readPalette, setPalette, isFogOn, applyFog, FOG_KEY } from "../../hooks/useTheme";
import "./ProfileTab.css";

// Налаштування застосунку (кнопка ⚙️ у шапці): оформлення, розмір інтерфейсу, оновлення.
// Перенесено з вкладки «Профіль» без змін логіки.
export default function SettingsTab({ onForceUpdate }) {
  useTheme();
  const [uiScale, setUiScaleLocal] = useState(readScale);
  const [palette, setPaletteLocal] = useState(readPalette);
  const [fog, setFog] = useState(isFogOn);
  const toggleFog = () => {
    const next = !fog;
    setFog(next);
    applyFog(next);
    try { localStorage.setItem(FOG_KEY, next ? 'on' : 'off'); } catch { /* приватний режим */ }
  };

  return (
    <div className="profile-tab">
      <div className="profile-section">
        <div className="section-title"><span style={{display:'inline-flex',alignItems:'center',gap:8}}><MetalIcon name="paint" size={28}/>Оформлення</span></div>
        <div className="edit-tiles">
          {PALETTES.map(p => (
            <button key={p.id} type="button" className={`edit-tile${palette === p.id ? " selected" : ""}`} onClick={() => { setPalette(p.id); setPaletteLocal(p.id); }}>
              <span style={{display:"flex",justifyContent:"center",gap:4,marginBottom:6}}>
                {p.colors.map(c => <i key={c} style={{width:14,height:14,borderRadius:"50%",background:c,display:"block",boxShadow:"0 0 0 1.5px rgba(255,255,255,0.35)"}}/>)}
              </span>
              {p.name}
            </button>
          ))}
        </div>
        <div className="edit-tiles" style={{marginTop:8}}>
          <button type="button" className={`edit-tile${fog ? " selected" : ""}`} onClick={toggleFog}>
            <span style={{display:"block",marginBottom:4}}><MetalIcon name="sparkle" size={22}/></span>
            Стиль «Туман»: {fog ? "увімк." : "вимк."}
          </button>
        </div>
      </div>

      <div className="profile-section">
        <div className="section-title"><span style={{display:'inline-flex',alignItems:'center',gap:8}}><MetalIcon name="zoom" size={28}/>Розмір інтерфейсу</span></div>
        <div className="edit-tiles">
          {UI_SCALES.map(sc => (
            <button key={sc.id} type="button" className={`edit-tile${uiScale === sc.id ? " selected" : ""}`} onClick={() => { setUiScale(sc.id); setUiScaleLocal(sc.id); }}>
              <span style={{display:"block",fontWeight:800,fontSize:sc.id === "s" ? 13 : sc.id === "l" ? 20 : 16,marginBottom:2}}>Аа</span>
              {sc.name}
            </button>
          ))}
        </div>
      </div>

      <div className="profile-section">
        <div className="section-title"><span style={{display:'inline-flex',alignItems:'center',gap:8}}><MetalIcon name="refresh" size={28}/>Оновлення</span></div>
        <button type="button" className="pf-btn" style={{width:"100%"}} onClick={onForceUpdate}>Перевірити оновлення · {APP_VERSION}</button>
      </div>
    </div>
  );
}
