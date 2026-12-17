import sys
src=sys.argv[1]; s=open(src,encoding='utf8').read()
def rep(old,new,count=1):
    global s
    n=s.count(old)
    assert n==count,(old[:60],n)
    s=s.replace(old,new)
U=lambda t:t.encode('unicode_escape').decode().replace('\\u','\\u')  # не потрібно
def esc(t): return ''.join(c if ord(c)<128 else '\\u%04X'%ord(c) for c in t)

# ---- 1. Велосипедисти-порушники на «зебрі»: новий движок (граф) ----
rep('spawn(e,t,n=2){let s=this.lines.get(e.id),i=this.rng.next()<.5?1:-1;for(let a=0;a<t;a++){',
    'spawn(e,t,n=2){let s=this.lines.get(e.id),i=this.rng.next()<.5?1:-1;if(e.kind==="zebra"&&this.rng.next()<.25){let o=this.rng.next()<.5?1:-1,l=this.rng.range(3.8,5.2),d={id:this.nextId++,kind:"crossing",bike:!0,featureId:e.id,x:0,z:0,dir:o,v:l,a:Math.atan2(s.ux*o,-s.uz*o),speed:0,delay:0,started:!1,done:!1,u:o===1?-1.9:s.length+1.9,lat:this.rng.range(-.6,.6),line:s};this.placeOnLine(d),this.list.push(d);return}for(let a=0;a<t;a++){')
# виїжджає лише при безпечному розриві (як пішохід) — інакше ситуація для учня була б неуникною
rep('conflict(e,t,n,s){return this.list.some(i=>i.featureId===e&&(i.kind==="crossing"||i.kind==="jaywalker")&&this.walking(i)&&this.onSpan(i,t,n,s))}',
    'conflict(e,t,n,s){let i=this.list.find(a=>a.featureId===e&&(a.kind==="crossing"||a.kind==="jaywalker")&&this.walking(a)&&this.onSpan(a,t,n,s));return this.lastHit=i||null,!!i}')
# ---- старий движок (маршрут 7) ----
rep('spawn(e,t,n=2){let s=this.rng.next()<.5?1:-1;for(let i=0;i<t;i++){',
    'spawn(e,t,n=2){let s=this.rng.next()<.5?1:-1;if(e.def.kind==="zebra"&&this.rng.next()<.25){let a=this.rng.next()<.5?1:-1;this.list.push({id:this.nextId++,kind:"crossing",bike:!0,featureId:e.def.id,x:-a*(this.edge+3),z:e.worldZ+this.rng.range(-.6,.6),dir:a,v:this.rng.range(3.8,5.2),a:a*Math.PI/2,speed:0,delay:0,started:!1,done:!1});return}for(let i=0;i<t;i++){')
rep('conflict(e,t,n){return this.list.some(s=>s.featureId===e&&s.kind==="crossing"&&this.walking(s)&&this.onHalf(s,t,n))}',
    'conflict(e,t,n){let s=this.list.find(i=>i.featureId===e&&i.kind==="crossing"&&this.walking(i)&&this.onHalf(i,t,n));return this.lastHit=s||null,!!s}')
# ---- зіткнення, помилки, підказки (обидва движки) ----
BIKE_HIT=esc("Зіткнення з велосипедистом на пішохідному переході")
rep('if(this.peds.walking(t)&&Os(t.x,t.z,e)<.3){this.fault("pedestrianHit");return}',
    'if(this.peds.walking(t)&&Os(t.x,t.z,e)<(t.bike?.8:.3)){t.bike?this.fault("crash","%s"):this.fault("pedestrianHit");return}'%BIKE_HIT,2)
BIKE_Y=esc("Не пропущено велосипедиста на переході: він порушує ПДР, але аварійну ситуацію створювати не можна")
rep('this.fault("pedestrianYield")','this.fault("pedestrianYield",this.peds.lastHit&&this.peds.lastHit.bike?"%s":void 0)'%BIKE_Y,3)
HINT=esc("Пішохід на переході — пропустіть.")
BH=esc("Велосипедист їде переходом, не спішившись, — пригальмуйте й пропустіть.")
rep('"%s"'%HINT,'(this.peds.lastHit&&this.peds.lastHit.bike?"%s":"%s")'%(BH,HINT),2)
# ---- рендер: велосипедист на переході — модель велосипеда, а не пішохід ----
rep('this.riders.forEach(this.dropRider),this.crowd.update(e,i.ped)',
    'for(let d of e.peds.list){if(!d.bike)continue;let k="pb"+d.id,h=this.riders.get(k);h||(h=new q7({id:d.id,kind:"bike"}),this.riders.set(k,h),this.group.add(h.group)),h.seen=this.frame,h.place({x:d.x,z:d.z,a:d.a,v:d.speed},n,t);let f=d.x-l.x,u=d.z-l.z;h.group.visible=f*f+u*u<i.rider*i.rider}this.riders.forEach(this.dropRider),this.crowd.update(e,i.ped)')
rep('for(let h of e.peds.list){let f=h.x-i.x,','for(let h of e.peds.list){if(h.bike)continue;let f=h.x-i.x,')
# ---- 2. Будівлі на дорозі ----
# навіс (building=roof/carport) — плита на опорах; інша будівля, що стоїть на проїжджій частині, — не малюється
rep('X.length<3)continue;let e1=Math.max(2.6,Y.height),n1=0,J=0,j=0;',
    'X.length<3)continue;let cv_=Y.kind==="roof"||Y.kind==="carport"||Y.kind==="canopy",y0_=0;{let bx0=1/0,bz0=1/0,bx1=-1/0,bz1=-1/0;for(let p_ of X)bx0=Math.min(bx0,p_.x),bx1=Math.max(bx1,p_.x),bz0=Math.min(bz0,p_.z),bz1=Math.max(bz1,p_.z);let st_=Math.max(1,Math.sqrt((bx1-bx0)*(bz1-bz0)/2e4)*.5+.5*Math.min(1,Math.sqrt((bx1-bx0)*(bz1-bz0)/2e4))),on_=!1;for(let x_=bx0+st_/2;x_<bx1&&!on_;x_+=st_)for(let z_=bz0+st_/2;z_<bz1;z_+=st_)if(M(x_,z_,Y.pts)&&q(x_,z_,-.25,null)){on_=!0;break}if(on_&&!cv_)continue}let e1=Math.max(2.6,Y.height),n1=0,J=0,j=0;cv_&&(y0_=Math.max(e1,4.6)-.45,e1=y0_+.45);')
rep('C=H1/Dt,o1=Math.max(1,Math.ceil(Ve/10));','C=cv_?.04:H1/Dt,o1=Math.max(1,Math.ceil(Ve/10));')
rep('ue=[O1,0,G1,ie,0],Me=[C1,0,se,K1,0]','ue=[O1,y0_,G1,ie,0],Me=[C1,y0_,se,K1,0]')
# опори навісу — у вершинах, що не на проїжджій частині (обидві сторони граней, щоб не залежати від обходу)
rep('let D1=rs.triangulateShape(X.map(Y1=>new L1(Y1.x,Y1.z)),[]);',
    'if(cv_&&X.length<=12)for(let p_ of X){if(q(p_.x,p_.z,.8,null))continue;let r_=.17,c_=[[p_.x-r_,p_.z-r_],[p_.x+r_,p_.z-r_],[p_.x+r_,p_.z+r_],[p_.x-r_,p_.z+r_]];for(let f_=0;f_<4;f_++){let a_=c_[f_],b_=c_[(f_+1)%4],nx_=b_[1]-a_[1],nz_=a_[0]-b_[0],l_=Math.hypot(nx_,nz_);nx_/=l_,nz_/=l_;let A_=[a_[0],0,a_[1]],B_=[b_[0],0,b_[1]],T_=[b_[0],y0_,b_[1]],Q_=[a_[0],y0_,a_[1]];for(let v_ of[A_,B_,T_,A_,T_,Q_,A_,T_,B_,A_,Q_,T_])h1.fac.vert(v_[0],v_[1],v_[2],nx_,0,nz_,0,.02,M1)}}let D1=rs.triangulateShape(X.map(Y1=>new L1(Y1.x,Y1.z)),[]);')
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok')
# ===== 3. Обмеження швидкості й лежачі поліцейські з OSM =====
import json
X=open(sys.argv[3] if len(sys.argv)>3 else 'extra.json',encoding='utf8').read()
rep('var qa={1:Ya,2:Ea,3:Ha,4:Ka,5:Ja};',
 'var qa={1:Ya,2:Ea,3:Ha,4:Ka,5:Ja};var OsmX='+X+';for(let D of[za,Ya,Ea,Ha,Ka,Ja]){let x=OsmX[D.id];if(!x||D.__osmx)continue;D.__osmx=1;for(let e of D.edges){let q=x.edges[e.id];q&&(q.z&&(e.speedZones=q.z),q.b&&(e.bumps=q.b))}for(let s of x.signs)D.signs.push(s)}'
 'function Sz(e,s0,s1=s0){let z=e.speedZones;if(!z)return e.speedKmh;let m=1/0;for(let q of z)q[1]>=s0&&q[0]<=s1&&(m=Math.min(m,q[2]));return m===1/0?e.speedKmh:m}')
LIM=esc("Обмеження ")
KMH=esc(" км/год")
BUMP=esc("Попереду лежачий поліцейський — пригальмуйте до 20 км/год.")
rep('checkSpeed(e){let t=this.mode==="edge"?Math.min(this.cfg.rules.speedLimitKmh,this.edge.data.speedKmh):this.cfg.rules.speedLimitKmh;',
 'checkSpeed(e){let t=this.mode==="edge"?Math.min(this.cfg.rules.speedLimitKmh,Sz(this.edge.data,this.s-4)):this.cfg.rules.speedLimitKmh;'
 'if(this.mode==="edge"){t<50&&this.limShown!==this.edge.id+":"+t&&(this.limShown=this.edge.id+":"+t,this.hint("lim:"+this.edge.id+":"+t,"%s"+t+"%s"));let b=this.edge.data.bumps;if(b)for(let q of b){let d=q-this.s;d>0&&d<40&&this.v*3.6>22&&this.hint("bump:"+this.edge.id+":"+q,"%s")}}'%(LIM,KMH,BUMP))
rep('n.mode==="edge"&&n.edge&&(i=Math.min(i,t.net.edge(n.edge).data.speedKmh/3.6-1.2))',
 'n.mode==="edge"&&n.edge&&(i=Math.min(i,(m_=>Math.max(1,m_/3.6-(m_>15?1.2:.3)))(Sz(t.net.edge(n.edge).data,n.s-4,n.s+35))))')
# знаки: «Обмеження швидкості» (3.29), «Кінець обмеження» (3.30), «Штучна нерівність» (1.11)
rep('for(let k of f.signs){P.addGeometry(j3,ce(k.x,1.25,k.z,0,.08,2.5,.08),Z1.pole);let Z=-Math.sin(k.a)*.08,Y=Math.cos(k.a)*.08;',
 'let SgT={},Sgn=k=>{let key=k.kind+(k.v||"")+":"+(k.was||"");if(!SgT[key]){let cv=document.createElement("canvas");cv.width=cv.height=128;let c=cv.getContext("2d");c.lineJoin="round";'
 'if(k.kind==="bump"){c.fillStyle="#fff";c.strokeStyle="#d21f1f";c.lineWidth=12;c.beginPath();c.moveTo(64,10);c.lineTo(120,112);c.lineTo(8,112);c.closePath();c.fill();c.stroke();c.fillStyle="#111";c.beginPath();c.moveTo(30,96);c.quadraticCurveTo(64,52,98,96);c.closePath();c.fill()}'
 'else{c.fillStyle="#fff";c.beginPath();c.arc(64,64,60,0,7);c.fill();if(k.kind==="speed"){c.strokeStyle="#d21f1f";c.lineWidth=14;c.beginPath();c.arc(64,64,52,0,7);c.stroke()}else{c.strokeStyle="#222";c.lineWidth=3;c.beginPath();c.arc(64,64,58,0,7);c.stroke()}'
 'c.fillStyle="#111";c.font="bold "+(k.kind==="speed"?60:52)+"px Arial,sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillText(String(k.kind==="speed"?k.v:k.was),64,68);'
 'if(k.kind==="speedEnd"){c.strokeStyle="#333";c.lineWidth=6;for(let o of[-14,0,14]){c.beginPath();c.moveTo(24+o,104+o);c.lineTo(104+o,24+o);c.stroke()}}}'
 'let tx=new i3(cv);tx.colorSpace="srgb";SgT[key]=new be({map:tx,transparent:!0,toneMapped:!1})}'
 'let m=new J1(new y2(.75,.75),SgT[key]);m.position.set(k.x-Math.sin(k.a)*.1,2.65,k.z+Math.cos(k.a)*.1),m.rotation.y=-k.a,g.add(m);'
 'let bk=new J1(new y2(.72,.72),new be({color:9474192,side:1}));bk.position.copy(m.position),bk.rotation.y=-k.a,g.add(bk)};'
 'for(let k of f.signs){P.addGeometry(j3,ce(k.x,1.25,k.z,0,.08,2.5,.08),Z1.pole);if(k.kind==="speed"||k.kind==="speedEnd"||k.kind==="bump"){Sgn(k);continue}let Z=-Math.sin(k.a)*.08,Y=Math.cos(k.a)*.08;')
# лежачі: жовто-чорні смуги поперек смуг руху
rep('let G=[],we=[];for(let k of f.signals)',
 'for(let e of h.edgeList){let b=e.data.bumps;if(!b)continue;let W=e.n*e.W,n_=Math.max(2,Math.round(W/.6));for(let s of b)for(let i=0;i<n_;i++){let p=h.pose(e,s,(i+.5)*W/n_);P.addGeometry(We,ce(p.x,Xe+.035,p.z,-p.a,W/n_,.07,.6),F1.color(i%2?1710618:16101888))}}'
 'let G=[],we=[];for(let k of f.signals)')
# ===== 4. Звук при зміні наступної дії «Далі: …» =====
rep('let r=E1.next;x1("next").textContent=',
 'let r=E1.next;r.text!==window.__nx&&(window.__nx!==void 0&&D2.ctx&&(D2.tone(880,.12,"sine",.22),D2.tone(1320,.18,"sine",.2,.13)),window.__nx=r.text);x1("next").textContent=')
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok2')
# ===== 5. Прогрес маршруту у % (рядок з помилками) =====
rep('${i4==="exam"?" \\u0456\\u0441\\u043F\\u0438\\u0442":""}`,x1("faults").classList.toggle("warn",E1.minorCount>0);let e=i7(E1);',
 '${i4==="exam"?" \\u0456\\u0441\\u043F\\u0438\\u0442":""}${(p_=>p_==null?"":" \\u00B7 "+p_+"%")(Pg(E1))}`,x1("faults").classList.toggle("warn",E1.minorCount>0);let e=i7(E1);')
# Pg: частка пройденого шляху за кроками маршруту (ребро — його довжина, маневр ≈ 15 м); не зменшується
rep('function mS(){',
 'function Pg(m){try{if(!m.steps||!m.net||!m.net.edge)return null;if(m.result&&m.result.passed)return 100;if(!m.__pgT){let c=[0];for(let q of m.steps){let L=15;if(q.kind==="edge"){let e=m.net.edge(q.edge);L=e?e.length:0}c.push(c[c.length-1]+L)}m.__pgT=c,m.__pgM=0}'
 'let c=m.__pgT,i=Math.max(0,Math.min(m.stepIdx|0,c.length-2)),st=m.steps[i],a=c[i]+(m.mode==="edge"&&st&&st.kind==="edge"&&m.edge&&st.edge===m.edge.id?Math.min(m.s,m.edge.length):0),v=Math.floor(100*a/Math.max(1,c[c.length-1]));return m.__pgM=Math.max(m.__pgM,Math.min(99,v)),m.__pgM}catch{return null}}'
 'function mS(){',1)
# ===== 6. Клавіатура ПК: підказка один раз на старті (лише миша/тачпад) =====
KB=esc("Клавіатура: ↑ газ, ↓ гальмо, Q/E покажчики, A/D смуга, пробіл — поворот за покажчиком (Z ліворуч, C праворуч), W/S передача, X зчеплення.")
rep('let r=E1.next;r.text!==window.__nx',
 'let r=E1.next;!window.__kb&&E1.hint&&matchMedia("(hover:hover) and (pointer:fine)").matches&&(window.__kb=1,E1.hint("kb","%s"));r.text!==window.__nx'%KB)
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok3')
# ===== 7. Слизька дорога: занос/попередження на 10 км/год пізніше =====
rep('this.v>t*1.35?this.fault("skid"):this.v>t*1.05','this.v>t*1.35+10/3.6?this.fault("skid"):this.v>t*1.05+10/3.6')
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok4')
# ===== 8. Щільність трафіку 10–100 % (крок 10), кнопка в «Налаштуваннях», зберігається =====
TR=esc("Трафік: ")
rep('var x1=r=>document.getElementById(r)',
 'var DnK="traffic.density",DnB={m:Un.traffic.maxCars,s:Un.traffic.streetCarsPerLane,r:Un.riders.perDir.slice(),w:Un.peds.sidewalkPerSide.slice()},DnP=100;try{let v=+localStorage.getItem(DnK);v>=10&&v<=100&&(DnP=Math.round(v/10)*10)}catch{}'
 'var DnF=1;function DnA(){let f=DnP/100;DnF=f;Un.traffic.maxCars=Math.max(1,Math.round(DnB.m*f)),Un.traffic.streetCarsPerLane=Math.max(1,Math.round(DnB.s*f)),Un.riders.perDir=DnB.r.map(v=>Math.round(v*f)),Un.peds.sidewalkPerSide=DnB.w.map(v=>Math.round(v*f));let b=document.getElementById("dens");b&&(b.textContent="%s"+DnP+"%%")}DnA();'
 'var x1=r=>document.getElementById(r)'%TR)
rep('window.__dbg=r}})();','window.__dbg=r}{let b=x1("dens");b&&b.addEventListener("click",()=>{DnP=DnP>=100?10:DnP+10;try{localStorage.setItem(DnK,String(DnP))}catch{}DnA(),K5()})}})();')
rep('a+=this.rng.range(80,150))','a+=this.rng.range(80,150)/DnF)')
rep('h>=2||this.rng.next()<.35&&this.addCar(','h>=Math.max(1,Math.round(2*DnF))||this.rng.next()<.35*DnF&&this.addCar(')
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok5')
# ===== 9. Довгі ряди припаркованих авто в правому ряду =====
rep('parkedStretches:[3,5],parkedPerStretch:[1,3],parkedGap:[.8,6]','parkedStretches:[2,4],parkedPerStretch:[5,12],parkedGap:[.6,2.5]')
# ===== 10. Спецтранспорт: швидка / поліція / 3 пожежні позаду в лівій смузі; не звільнив смугу 5 с — груба помилка (ПДР 3.2) =====
EMY=esc("Не надано дорогу транспорту з увімкненими спецсигналами (ПДР 3.2)")
EMH=esc("Позаду спецтранспорт із сиреною — перестройтеся праворуч і дайте проїхати.")
EMC=esc("Зіткнення з автомобілем спецслужби")
rep('this.traffic.step(this.t,t,this.body(),this.peds,this.riders.bodies(),this.ghost(),()=>this.playerWillStop()),this.checkCollisions()',
    'this.traffic.step(this.t,t,this.body(),this.peds,this.riders.bodies(),this.ghost(),()=>this.playerWillStop()),this.checkCollisions(),EmStep(this,t)')
EMSTEP=('Un.severity.emergencyYield="serious";Xn.emergencyYield="%s";'
'function EmStep(m,dt){if(m.result||!m.net||!m.net.pose||!m.net.laneD)return;let E=m.__em;E||(E=m.__em={next:m.t+40+Math.random()*140,list:[],blockT:0,cnt:0});'
'if(!E.list.length){if(E.cnt>=2||m.t<E.next||m.mode!=="edge"||!m.edge||m.edge.n<2)return;let rem=m.edge.length-m.s;if(rem<230||m.s<60)return;{let c_=m.expectedConn&&m.expectedConn();if(c_&&(c_.turn==="left"||c_.turn==="uturn"))return}'
'let r=Math.random(),k=r<.4?"amb":r<.75?"police":"fire",n=k==="fire"?3:1,e=m.edge,d0=m.net.laneD(e,0);'
'm.traffic&&(m.traffic.cars=m.traffic.cars.filter(c=>{if(c.kind!=="car")return!0;let p=e.ref.project(c.x,c.z);return!(p.s>m.s-90&&p.s<e.length&&Math.abs(p.d-d0)<1.4)}));'
'for(let i=0;i<n;i++)E.list.push({id:"em"+E.cnt+"_"+i,kind:k,s:m.s-75-i*14,v:Math.max(m.v+4,14),len:k==="fire"?8.4:k==="amb"?5.6:4.6,x:0,z:0,a:0});'
'E.edge=e,E.cnt++,E.next=m.t+120+Math.random()*120,E.blockT=0,E.faulted=!1,m.hint&&m.hint("em:"+E.cnt,"%s")}'
'let e=E.edge;if(m.mode!=="edge"||m.edge!==e){E.list=[];return}'
'let d0=m.net.laneD(e,0),inL=Math.abs(m.d-d0)<1.6,blk=Math.abs(m.d-d0)<2.9,prev=null;'
'for(let v of E.list){let lim=1/0,pv=17;prev&&(lim=prev.s-prev.len/2-v.len/2-4,pv=prev.v);if(blk&&m.s>v.s){let g=m.s-v.s-(m.cfg.car.length/2+v.len/2)-2;g<lim&&(lim=g,pv=m.v)}'
# швидкість, з якої встигає зупинитись до перешкоди (6 м/с²) + швидкість перешкоди
'let tv=Math.min(17,pv+Math.max(0,lim-8)*.6,Math.sqrt(12*Math.max(0,lim-1))+pv*.9);v.v+=Math.max(-11,Math.min(3,(tv-v.v)*2.5))*dt,v.v<0&&(v.v=0),v.s+=v.v*dt;let p=m.net.pose(e,v.s,d0);v.x=p.x,v.z=p.z,v.a=p.a,prev=v}'
'E.list=E.list.filter(v=>v.s<e.length-6);'
# помилка лише якщо праворуч є куди перестроїтись (смуга 1 вільна поруч з учнем)
'let d1=m.net.laneD(e,1),rf=!(m.traffic&&m.traffic.cars.some(c=>{if(Math.abs(c.x-m.x)>40||Math.abs(c.z-m.z)>40)return!1;let p=e.ref.project(c.x,c.z);return Math.abs(p.d-d1)<2&&p.s>m.s-12&&p.s<m.s+18}));'
'let ld=E.list[0];ld&&inL&&rf&&m.s>ld.s&&m.s-ld.s<40?(E.blockT+=dt,E.blockT>5&&!E.faulted&&(E.faulted=!0,m.fault("emergencyYield"))):E.blockT=Math.max(0,E.blockT-dt*.5);'
'let b=m.box();for(let v of E.list)if(k5(b,{x:v.x,z:v.z,a:v.a,hl:v.len/2,hw:1.1})){if(v.s<m.s){v.v=0,v.s-=.3;continue}m.fault("crash","%s");return}}'
'function EmMesh(k){let g=new ve,L=k==="fire"?8.4:k==="amb"?5.6:4.6,H=k==="fire"?2.9:k==="amb"?2.5:1.45,W=k==="fire"?2.4:2,M=c=>new De({color:c,flatShading:!0}),A=(geo,mat,x,y,z)=>{let o=new J1(geo,mat);return o.position.set(x,y,z),o.castShadow=!0,g.add(o),o};'
'A(new Ce(W,H-.35,L),M(k==="fire"?0xc81e1e:0xf2f2f2),0,.35+(H-.35)/2,0);A(new Ce(W+.03,.26,L*.96),M(k==="police"?0x1e3a8a:k==="amb"?0xd62f2f:0xf0e68c),0,.35+(H-.35)*.42,0);'
'A(new Ce(W*.9,.5,.06),M(0x141820),0,.35+(H-.35)*.72,L/2+.01);for(let z of[L*.32,-L*.32])for(let x of[-W/2,W/2])A(new Ce(.26,.7,.7),M(0x111111),x,.35,z);'
'k==="fire"&&A(new Ce(.9,.14,L*.8),M(0xbdbdbd),0,H+.07,-L*.05);'
'let l1=A(new Ce(W*.36,.18,.3),new be({color:k==="fire"?0xff2a2a:0x2f6bff}),-W*.22,H+.09,L*.33),l2=A(new Ce(W*.36,.18,.3),new be({color:k==="police"?0xff2a2a:0x2f6bff}),W*.22,H+.09,L*.33);return{g,l1,l2,seen:0}}'
)%(EMY,EMH,EMC)
rep('var DnK="traffic.density"',EMSTEP+'var DnK="traffic.density"')
rep('this.cars.forEach(this.dropCar);for(let d of e.riders.list)',
 'this.cars.forEach(this.dropCar);{let L=e.__em?e.__em.list:[];this.emM||(this.emM=new Map);for(let v of L){let m=this.emM.get(v.id);m||(m=EmMesh(v.kind),this.emM.set(v.id,m),this.group.add(m.g)),m.seen=this.frame,m.g.position.set(v.x,0,v.z),m.g.rotation.y=-v.a;let on=Math.floor(t*6)%%2===0;m.l1.visible=on,m.l2.visible=!on}this.emM.forEach((m,k)=>{m.seen!==this.frame&&(this.group.remove(m.g),this.emM.delete(k))})}for(let d of e.riders.list)'.replace('%%','%'))
# сирена
rep('let r=E1.next;!window.__kb',
 'let r=E1.next;{let E=E1.__em,L=E&&E.list;if(L&&L.length&&D2.ctx&&!D2.muted){let v=L[0],dd=Math.hypot(v.x-E1.x,v.z-E1.z),g=.16*Math.max(0,1-dd/220),n=performance.now();g>.005&&n>(window.__sir||0)&&(window.__sirP=!window.__sirP,D2.tone(window.__sirP?720:980,.42,"sawtooth",g),window.__sir=n+450)}}!window.__kb')
# автопілот: при спецтранспорті позаду — з лівої смуги праворуч
rep('baseLane(e){let t=this.sim,n=t.where,','baseLane(e){let r_=this.baseLane0(e),E_=this.sim.__em;return E_&&E_.list.length&&E_.edge===e&&e.n>1&&r_===0?1:r_}baseLane0(e){let t=this.sim,n=t.where,')
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok6')
