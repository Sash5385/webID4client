# Збирає public/trainer/index.html: оригінальний бандл + patch.py + CSS
import subprocess,sys,os
here=os.path.dirname(os.path.abspath(__file__)); repo=sys.argv[1]
orig=subprocess.run(['git','-C',repo,'show','c5becb9:public/trainer/index.html'],capture_output=True,text=True,check=True).stdout
a=orig.find('<script>')+8;b=orig.find('</script>',a)
open(os.path.join(here,'_orig.js'),'w',encoding='utf8').write(orig[a:b])
subprocess.run([sys.executable,os.path.join(here,'patch.py'),os.path.join(here,'_orig.js'),os.path.join(here,'_new.js'),os.path.join(here,'extra.json')],check=True)
js=open(os.path.join(here,'_new.js'),encoding='utf8').read()
out=orig[:a]+js+orig[b:]
css='/* Відкрите меню налаштувань: ховаємо кнопку камери й бейдж «❄/ABS», що лягали поверх пунктів; без горизонтальної смуги прокрутки */\n#stage:has(#cfgPanel:not([hidden])) #cam, #stage:has(#cfgPanel:not([hidden])) #absBadge { visibility: hidden; }\n#cfgPanel { overflow-x: hidden; padding-right: 2px; }\n/* підменю «Ситуації»: прихованим пунктам не даємо display від .mini; на широких екранах — дві колонки, щоб панель була нижчою */\n#cfgPanel [hidden] { display: none !important; }\n@media (min-width: 560px) { #cfgPanel:not([hidden]) { display: grid; grid-template-columns: repeat(2, max-content); align-content: start; } }\n/* пояснення помилок на екрані результату */\n.exp { display: flex; gap: 8px; align-items: flex-start; margin: 4px 0 8px; font-size: 13px; line-height: 1.35; }\n.exp svg { flex: 0 0 96px; width: 96px; height: 64px; border-radius: 6px; }\n.exp small { display: block; opacity: .7; margin-top: 2px; }\n@media (max-width: 360px) { .exp svg { flex-basis: 72px; width: 72px; height: 48px; } }\n'+open(os.path.join(here,'landscape.css'),encoding='utf8').read()+open(os.path.join(here,'toy.css'),encoding='utf8').read()+'</style>'
i=out.find('</style>');out=out[:i]+css+out[i+8:]
q='<button class="mini" id="qual" aria-label="Якість графіки">Якість: Середня</button>'
assert out.count(q)==1
out=out.replace(q,q+'\n    <button class="mini" id="dens" aria-label="Щільність трафіку">Трафік: 100%</button>'
 '\n    <button class="mini" id="seas" aria-label="Пора року">Пора року: Авто</button>'
 '\n    <button class="mini" id="sway" aria-label="Хитавиця камери">Хитавиця: Увімк</button>'
 '\n    <button class="mini" id="lights" aria-label="Фари (клавіша L)">Фари: Вимк</button>'
 '\n    <button class="mini" id="voice" aria-label="Голос інспектора">Голос інспектора: Увімк</button>'
 '\n    <button class="mini" id="mirb" aria-label="Перевірка дзеркал">Перевірка дзеркал: Увімк</button>'
 '\n    <button class="mini" id="sit" aria-label="Ситуації на дорозі">Ситуації ▸</button>'
 '\n    <button class="mini sitb" id="sit_em" hidden>Спецтранспорт: Інколи</button>'
 '\n    <button class="mini sitb" id="sit_off" hidden>Несправний світлофор: Інколи</button>'
 '\n    <button class="mini sitb" id="sit_reg" hidden>Регулювальник: Інколи</button>'
 '\n    <button class="mini sitb" id="sit_ev" hidden>Несподіванки: Інколи</button>'
 '\n    <button class="mini sitb" id="sit_brk" hidden>Різке гальмування: Інколи</button>'
 '\n    <button class="mini sitb" id="sitBack" hidden>‹ Назад</button>')
# Стабільність: помилки тренажера з пристроїв учнів — у «Помилки» адмінки (той самий /api/report-error, без особистих даних; до 8 за сесію)
RPT=r'''<script>(function(){if(/dbg=1/.test(location.search)||/^(localhost|127\.0\.0\.1)$/.test(location.hostname))return;var n=0,seen={},IG=/ResizeObserver loop|^Script error\.?$|AbortError|Failed to fetch|Load failed|NetworkError|extension:|ServiceWorker/i;
// звіт про помилку сам не має ламати тренажер
function rep(m,st){try{m=String(m||"").slice(0,280);st=String(st||"").slice(0,1500);if(!m||IG.test(m)||IG.test(st)||n>=8||seen[m+st.slice(0,80)])return;seen[m+st.slice(0,80)]=1;n++;var q=new URLSearchParams(location.search);fetch("/api/report-error",{method:"POST",headers:{"Content-Type":"application/json"},keepalive:!0,body:JSON.stringify({app:"client",message:"[Тренажер] "+m,stack:st+"\nroute="+(q.get("route")||"")+" q="+(localStorage.getItem("route7.quality")||"")+" "+innerWidth+"x"+innerHeight+"@"+devicePixelRatio,url:location.pathname,version:"trainer",ua:navigator.userAgent})}).catch(function(){})}catch(e){}}
window.__tRep=rep;addEventListener("error",function(e){rep(e.error&&e.error.message||e.message,e.error&&e.error.stack||(e.filename?e.filename+":"+e.lineno:""))});addEventListener("unhandledrejection",function(e){var r=e.reason;rep(r&&r.message||r,r&&r.stack)});
addEventListener("webglcontextlost",function(){rep("WebGL: контекст втрачено","")},!0)})()</script>'''
assert out.count('<head><meta charset="utf-8">')==1
out=out.replace('<head><meta charset="utf-8">','<head><meta charset="utf-8">'+RPT)
# Великі вбудовані ресурси (моделі, текстури, небо) — окремими файлами trainer/a/<хеш>.<розш>: HTML у ~2.5 раза менший,
# браузер вантажить їх паралельно і кешує назавжди (назва = хеш вмісту). Небо (Wo) читалось синхронно — тепер через fetch.
import re,base64,hashlib,shutil
adir=os.path.join(repo,'public/trainer/a');shutil.rmtree(adir,ignore_errors=True);os.makedirs(adir)
EXT={'image/jpeg':'jpg','image/png':'png','image/webp':'webp','image/avif':'avif'}
def ext_(v,mime): return EXT.get(mime) or ('bin' if v=='Wo' else 'glb')
def sub_(m):
    v,mime,b=m.group(1),m.group(2),m.group(3)
    if len(b)<5000: return m.group(0)
    raw=base64.b64decode(b);e=ext_(v,mime);n=hashlib.sha1(raw).hexdigest()[:12]+'.'+e
    open(os.path.join(adir,n),'wb').write(raw);return 'var %s="a/%s"'%(v,n)
out,cnt=re.subn(r'var ([A-Za-z0-9_$]+)="data:([a-z0-9/+.-]+);base64,([A-Za-z0-9+/=]+)"',sub_,out)
for a,b in [('function Zv(){let r=new $s().setDataType(je).parse(Av(Wo))','function Zv(hb){let r=new $s().setDataType(je).parse(hb)'),
            ('Bo,r)]).then(([e,t,n,s])=>({asphalt:e,paving:t,grass:n,concrete:s,sky:Zv()}))','Bo,r),fetch(Wo).then(q=>{if(!q.ok)throw new Error("sky "+q.status);return q.arrayBuffer()})]).then(([e,t,n,s,hb])=>({asphalt:e,paving:t,grass:n,concrete:s,sky:Zv(hb)}))')]:
    assert out.count(a)==1,a[:50];out=out.replace(a,b)
assert 'data:application/octet-stream' not in out or out.count('Av(Wo)')==0
open(os.path.join(repo,'public/trainer/index.html'),'w',encoding='utf8').write(out)
for f in ('_orig.js','_new.js'):os.remove(os.path.join(here,f))
print('built',len(out))
