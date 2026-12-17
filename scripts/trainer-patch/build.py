# Збирає public/trainer/index.html: оригінальний бандл + patch.py + CSS
import subprocess,sys,os
here=os.path.dirname(os.path.abspath(__file__)); repo=sys.argv[1]
orig=subprocess.run(['git','-C',repo,'show','c5becb9:public/trainer/index.html'],capture_output=True,text=True,check=True).stdout
a=orig.find('<script>')+8;b=orig.find('</script>',a)
open(os.path.join(here,'_orig.js'),'w',encoding='utf8').write(orig[a:b])
subprocess.run([sys.executable,os.path.join(here,'patch.py'),os.path.join(here,'_orig.js'),os.path.join(here,'_new.js'),os.path.join(here,'extra.json')],check=True)
js=open(os.path.join(here,'_new.js'),encoding='utf8').read()
out=orig[:a]+js+orig[b:]
css='/* Відкрите меню налаштувань: ховаємо кнопку камери й бейдж «❄/ABS», що лягали поверх пунктів; без горизонтальної смуги прокрутки */\n#stage:has(#cfgPanel:not([hidden])) #cam, #stage:has(#cfgPanel:not([hidden])) #absBadge { visibility: hidden; }\n#cfgPanel { overflow-x: hidden; padding-right: 2px; }\n</style>'
i=out.find('</style>');out=out[:i]+css+out[i+8:]
q='<button class="mini" id="qual" aria-label="Якість графіки">Якість: Середня</button>'
assert out.count(q)==1
out=out.replace(q,q+'\n    <button class="mini" id="dens" aria-label="Щільність трафіку">Трафік: 100%</button>')
open(os.path.join(repo,'public/trainer/index.html'),'w',encoding='utf8').write(out)
for f in ('_orig.js','_new.js'):os.remove(os.path.join(here,f))
print('built',len(out))
