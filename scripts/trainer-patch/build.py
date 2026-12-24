# Збирає public/trainer/index.html: оригінальний бандл + patch.py + CSS
import subprocess,sys,os
here=os.path.dirname(os.path.abspath(__file__)); repo=sys.argv[1]
orig=subprocess.run(['git','-C',repo,'show','c5becb9:public/trainer/index.html'],capture_output=True,text=True,check=True).stdout
a=orig.find('<script>')+8;b=orig.find('</script>',a)
open(os.path.join(here,'_orig.js'),'w',encoding='utf8').write(orig[a:b])
subprocess.run([sys.executable,os.path.join(here,'patch.py'),os.path.join(here,'_orig.js'),os.path.join(here,'_new.js'),os.path.join(here,'extra.json')],check=True)
js=open(os.path.join(here,'_new.js'),encoding='utf8').read()
out=orig[:a]+js+orig[b:]
css='/* Відкрите меню налаштувань: ховаємо кнопку камери й бейдж «❄/ABS», що лягали поверх пунктів; без горизонтальної смуги прокрутки */\n#stage:has(#cfgPanel:not([hidden])) #cam, #stage:has(#cfgPanel:not([hidden])) #absBadge { visibility: hidden; }\n#cfgPanel { overflow-x: hidden; padding-right: 2px; }\n/* підменю «Ситуації»: прихованим пунктам не даємо display від .mini; на широких екранах — дві колонки, щоб панель була нижчою */\n#cfgPanel [hidden] { display: none !important; }\n@media (min-width: 560px) { #cfgPanel:not([hidden]) { display: grid; grid-template-columns: repeat(2, max-content); align-content: start; } }\n/* пояснення помилок на екрані результату */\n.exp { display: flex; gap: 8px; align-items: flex-start; margin: 4px 0 8px; font-size: 13px; line-height: 1.35; }\n.exp svg { flex: 0 0 96px; width: 96px; height: 64px; border-radius: 6px; }\n.exp small { display: block; opacity: .7; margin-top: 2px; }\n@media (max-width: 360px) { .exp svg { flex-basis: 72px; width: 72px; height: 48px; } }\n'+open(os.path.join(here,'landscape.css'),encoding='utf8').read()+'</style>'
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
open(os.path.join(repo,'public/trainer/index.html'),'w',encoding='utf8').write(out)
for f in ('_orig.js','_new.js'):os.remove(os.path.join(here,f))
print('built',len(out))
