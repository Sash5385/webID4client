// Вставляється в бандл (patch.py, розділ 10). Не модуль — шматок коду в області видимості бандла.
// Ситуації: 0 — ні, 1 — інколи (випадково), 2 — завжди
var SitK="trainer.situations",Sit={em:1,off:1,reg:1,ev:1};try{let v=JSON.parse(localStorage.getItem(SitK)||"{}");for(let k in Sit)(v[k]===0||v[k]===1||v[k]===2)&&(Sit[k]=v[k])}catch{}
var SitN={em:"Спецтранспорт",off:"Несправний світлофор",reg:"Регулювальник",ev:"Несподіванки"},SitV=["Ні","Інколи","Завжди"];
function SitUI(){let P=document.getElementById("cfgPanel"),B=document.getElementById("sit"),bk=document.getElementById("sitBack");if(!P||!B||!bk)return;
let items=Object.keys(Sit).map(k=>document.getElementById("sit_"+k)),lbl=()=>{for(let k in Sit){let b=document.getElementById("sit_"+k);b&&(b.textContent=SitN[k]+": "+SitV[Sit[k]])}B.textContent="Ситуації: "+Object.values(Sit).filter(v=>v>0).length+"/"+Object.keys(Sit).length+" ▸"};
// підменю: показуємо лише пункти ситуацій, решту ховаємо (панель не росте)
let sub=on=>{for(let c of P.children)c.classList.contains("sitb")?c.hidden=!on:(c.hidden=on)};
B.addEventListener("click",()=>sub(!0)),bk.addEventListener("click",()=>sub(!1));
for(let k in Sit){let b=document.getElementById("sit_"+k);b&&b.addEventListener("click",()=>{Sit[k]=(Sit[k]+1)%3;try{localStorage.setItem(SitK,JSON.stringify(Sit))}catch{}lbl(),K5()})}
// панель закривається, щойно учень рушає або торкається сцени — не заважає огляду
let close=()=>{P.hidden||(P.hidden=!0,sub(!1))};for(let id of["gas","brake","c"]){let el=document.getElementById(id);el&&el.addEventListener("pointerdown",close,{passive:!0})}
addEventListener("keydown",e=>{(e.key==="ArrowUp"||e.key==="ArrowDown"||e.key===" ")&&close()});
let cf=document.getElementById("cfg");cf&&cf.addEventListener("click",()=>{P.hidden&&sub(!1)});lbl(),sub(!1),void items}
// Пояснення помилок: [правило, як треба, схема]
var ExD={crash:["ПДР 13.1, 12.3","Тримайте дистанцію, щоб устигнути зупинитися, якщо передній різко загальмує. Бачите небезпеку — гальмуйте аж до зупинки.","gap"],
pedestrianHit:["ПДР 18.1, 12.3","Перед переходом знижуйте швидкість і будьте готові зупинитися. Пішохід на дорозі — гальмуйте аж до зупинки.","ped"],
redLight:["ПДР 8.7.3, 8.10","Червоний забороняє рух: зупиніться перед стоп-лінією, а якщо її немає — перед світлофором, і чекайте зеленого.","red"],
yellowLight:["ПДР 8.7.3, 8.11","Жовтий забороняє рух. Якщо можна зупинитися без різкого гальмування — зупиніться. Зелений почав блимати — заздалегідь скидайте швидкість.","red"],
offRoute:["Маршрут іспиту","Стежте за підказкою «Далі» вгорі й готуйтеся до маневру заздалегідь: смуга, покажчик, швидкість.",null],
pedestrianYield:["ПДР 18.1","Наближаючись до переходу, зменшіть швидкість і зупиніться, щоб пропустити пішоходів, які переходять або виходять на перехід.","ped"],
ringYield:["Знаки 4.10 і 2.1","Перед вʼїздом на кільце зі знаком «Дати дорогу» пропустіть транспорт, що вже рухається по колу.","ring"],
ringExitLane:["ПДР 10.4","Перед зʼїздом з кільця заздалегідь перестройтеся в крайню праву смугу й увімкніть правий покажчик.","ring"],
oncomingYield:["ПДР 16.13","Повертаючи ліворуч чи розвертаючись, пропустіть зустрічний транспорт, що їде прямо або праворуч.","oncoming"],
junctionJam:["ПДР 16.9","Не виїжджайте на перехрестя, якщо за ним затор: доведеться зупинитися посеред перехрестя і заблокувати рух у поперечному напрямку. Зачекайте перед стоп-лінією, поки звільниться місце за перехрестям.","give"],highBeam:["ПДР 19.4","Дальнє світло перемикайте на ближнє щонайменше за 250 м до зустрічного транспорту, а також коли воно може засліпити інших водіїв.","signal"],mirrorCheck:["ПДР 10.1","Перед перестроюванням спершу подивіться в дзеркало з того боку, куди перестроюєтесь, і переконайтеся, що смуга вільна. У тренажері — торкніться дзеркала або клавіші 1 / 2 / 3.","signal"],seatbelt:["ПДР 2.3","Пристебніть ремінь безпеки до початку руху — і водій, і пасажири.","signal"],lightsOff:["ПДР 19.1","У темну пору доби, у сутінки й при поганій видимості вмикайте ближнє світло фар.","signal"],noSignal:["ПДР 9.2","Перед перестроюванням, поворотом, розворотом, зупинкою і початком руху вмикайте покажчик повороту.","signal"],
lateSignal:["ПДР 9.4","Покажчик вмикайте заздалегідь — у місті за 50–100 м до маневру — і вимикайте одразу після нього.","signal"],
solidLine:["Розмітка 1.1 (ПДР 34.1)","Суцільну лінію перетинати не можна. Перестроюйтеся заздалегідь, там, де лінія переривчаста.","solid"],
uturnNotCenter:["ПДР 10.4","Розвертаючись на перехресті, займіть крайню ліву смугу, виїдіть на середину перехрестя і тоді розвертайтеся.",null],
uturnWrongLane:["ПДР 10.4","Перед розворотом заздалегідь займіть крайню ліву смугу.",null],
turnWrongLane:["ПДР 10.4","Перед поворотом праворуч займіть крайню праву смугу, ліворуч — крайню ліву. Перестроюйтеся заздалегідь.",null],
leftLaneHog:["ПДР 11.2","Якщо права смуга вільна, рухайтеся нею. Ліва — для обгону, випередження й повороту ліворуч.","lane"],
speeding:["ПДР 12.4, знак 3.29","У місті — не більше 50 км/год, а де стоїть знак обмеження — не більше вказаного. Стежте за спідометром і знаками.","speed"],
closeOvertake:["ПДР 13.1","Обʼїжджаючи велосипедиста чи самокатника, залиште збоку безпечний інтервал. Місця немає — зачекайте позаду.","gap"],
forcedBraking:["ПДР 10.1","Перед перестроюванням і початком руху переконайтеся, що не змусите інших гальмувати: дзеркала, «мертва зона».","lane"],
skid:["ПДР 12.1","На слизькій дорозі знижуйте швидкість до повороту й гальмуйте плавно, ще на прямій.","speed"],
emergencyYield:["ПДР 3.2","Почувши сирену й побачивши мигалки, звільніть смугу: перестройтеся праворуч і пропустіть спецтранспорт.","em"],
giveWayMain:["ПДР 16.11","На перехресті нерівнозначних доріг із другорядної пропустіть транспорт на головній. Світлофор не працює — дійте за знаками.","give"]},
ExR=["ПДР 8.8","Регулювальник боком до вас — можна прямо й праворуч; грудьми чи спиною — стоп; рука вгору — стоп усім. Його сигнали важливіші за світлофор і знаки.",null];
var ExN=0;function ExSvg(k){if(!k)return"";let id="ex"+ ++ExN,rd="#5b6270",o=[],
car=(x,y,c,r=0)=>o.push(`<g transform="translate(${x} ${y}) rotate(${r})"><rect x="-4.5" y="-7.5" width="9" height="15" rx="2" fill="${c}"/><rect x="-3.3" y="-5.5" width="6.6" height="3.5" rx="1" fill="#cfe3ff" opacity=".8"/></g>`),
ar=(d,c,dash)=>o.push(`<path d="${d}" fill="none" stroke="${c}" stroke-width="2.2" ${dash?'stroke-dasharray="4 3"':""} marker-end="url(#${id}${c==="#2fbf5b"?"g":"r"})"/>`),
vr=(x=40,w=40)=>o.push(`<rect x="${x}" y="0" width="${w}" height="80" fill="${rd}"/>`),hr=(y=10,h=30)=>o.push(`<rect x="0" y="${y}" width="120" height="${h}" fill="${rd}"/>`),
ln=(x1,y1,x2,y2,dash,w=1.6)=>o.push(`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#fff" stroke-width="${w}" ${dash?'stroke-dasharray="5 4"':""}/>`),
G="#2fbf5b",R="#e5484d",ME="#3b82f6";
switch(k){
case"red":vr();ln(40,34,80,34,0,2.6);o.push('<rect x="86" y="10" width="9" height="22" rx="2" fill="#222"/><circle cx="90.5" cy="15" r="3" fill="#ff3b30"/><circle cx="90.5" cy="21" r="3" fill="#553"/><circle cx="90.5" cy="27" r="3" fill="#353"/>');car(66,46,ME);ar("M66 26 L66 6",R,1);break;
case"ped":vr();for(let x=42;x<80;x+=7)o.push(`<rect x="${x}" y="22" width="4" height="12" fill="#fff"/>`);o.push('<circle cx="55" cy="28" r="3.5" fill="#f59e0b"/>');ar("M50 28 L74 28",G);car(66,48,ME);break;
case"solid":vr(30,60);ln(60,0,60,80,0,2);car(74,56,ME);ar("M74 46 L74 10",G);ar("M72 46 Q66 30 48 20",R,1);break;
case"signal":vr();hr(8,26);car(68,62,ME);o.push('<circle cx="72.5" cy="55" r="2.4" fill="#ffb020"/>');ar("M68 52 Q68 22 98 21",G);o.push('<text x="6" y="66" font-size="9" fill="#cbd5e1">50–100 м</text>');break;
case"lane":vr(30,60);ln(60,0,60,80,1);car(45,62,ME);ar("M45 52 Q45 38 74 24 L74 10",G);break;
case"em":vr(30,60);ln(60,0,60,80,1);car(74,40,ME);ar("M45 66 L45 12",R);o.push('<g transform="translate(45 66)"><rect x="-5" y="-8" width="10" height="16" rx="2" fill="#f2f2f2"/><rect x="-1" y="-5" width="2" height="7" fill="#d62f2f"/><rect x="-3.5" y="-2.5" width="7" height="2" fill="#d62f2f"/><rect x="-4" y="-8" width="8" height="2" fill="#2f6bff"/></g>');ar("M74 62 L74 52",G);break;
case"oncoming":vr();hr(14,26);ln(60,0,60,14,0);ln(60,40,60,80,0);car(68,50,ME);ar("M66 40 Q62 24 40 22",G,1);car(50,8,"#9aa3ad",180);ar("M50 18 L50 70",R);break;
case"give":hr(8,30);vr(48,24);ln(48,40,72,40,0,2.4);o.push('<path d="M84 44 L96 44 L90 54 Z" fill="#fff" stroke="#e5484d" stroke-width="2.4"/>');car(60,54,ME);car(16,30,"#9aa3ad",90);ar("M26 30 L110 30",R);break;
case"ring":o.push(`<rect width="120" height="80" fill="#3a4250"/><circle cx="60" cy="34" r="24" fill="none" stroke="${rd}" stroke-width="14"/><rect x="53" y="56" width="14" height="24" fill="${rd}"/><circle cx="60" cy="34" r="15" fill="#3f6b3f"/>`);car(60,70,ME);car(38,26,"#9aa3ad",200);ar("M44 50 Q60 64 78 52",R);break;
case"gap":vr();car(60,18,"#9aa3ad");car(60,62,ME);o.push('<line x1="72" y1="27" x2="72" y2="53" stroke="#2fbf5b" stroke-width="2"/><line x1="68" y1="27" x2="76" y2="27" stroke="#2fbf5b" stroke-width="2"/><line x1="68" y1="53" x2="76" y2="53" stroke="#2fbf5b" stroke-width="2"/>');break;
case"speed":vr();o.push('<circle cx="96" cy="22" r="13" fill="#fff" stroke="#d21f1f" stroke-width="4"/><text x="96" y="26.5" font-size="12" font-weight="700" text-anchor="middle" fill="#111">50</text>');car(60,56,ME);ar("M60 46 L60 14",G);break;
default:return""}
return `<svg viewBox="0 0 120 80" role="img" aria-hidden="true"><defs><marker id="${id}g" markerWidth="6" markerHeight="6" refX="4" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="${G}"/></marker><marker id="${id}r" markerWidth="6" markerHeight="6" refX="4" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="${R}"/></marker></defs><rect width="120" height="80" fill="#3a4250"/>${o.join("")}</svg>`}
var ExSeen=null;function ExF(li,t){let d=/регулювальник/.test(t.message||"")?ExR:ExD[t.code],key=d===ExR?"reg":t.code;
let line=document.createElement("div");line.textContent=`${g0(t.t)} — ${t.message}${t.severity==="serious"?" (груба)":""}`,li.appendChild(line);
if(!d||ExSeen.has(key))return;ExSeen.add(key);let x=document.createElement("div");x.className="exp";
x.innerHTML=ExSvg(d[2])+'<div><b>Як треба:</b> <span></span><small></small></div>';x.querySelector("span").textContent=d[1],x.querySelector("small").textContent=d[0],li.appendChild(x)}
