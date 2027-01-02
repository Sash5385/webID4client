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
# старий рушій (route7): щільність ×3 максимум — на ×10 AI таранить учня у заторі
rep('this.cfg.traffic.streetCarsPerLane','Math.min(15,this.cfg.traffic.streetCarsPerLane)',2)
# шум шин утричі тихіший
rep('this.roadGain.gain.setTargetAtTime(n?Math.min(.3,a*.012*p):0,','this.roadGain.gain.setTargetAtTime(n?Math.min(.1,a*.004*p):0,')
# 12. розмітка не перетинає площу перехрестя (вісь вулиці проходить крізь полігон перехрестя)
rep('for(let k of h.edgeList){if(!X1(k))continue;let Z=k1(k);if(k.data.centreOwner&&k.data.centreLine!=="none"){let X=k.data.median,e1=xe(k,X),n1=D3(k.length,e1);',
 'let JX_=k=>{let r=[],a=-1,N=Math.max(2,Math.ceil(k.length)),oth=h.edgeList.filter(e=>e!==k&&e.n>0&&e.kind!=="driveway"&&!k.next.includes(e)&&!k.prev.includes(e)),inn=p=>oth.some(e=>{let b=e.bbox;if(p.x<b[0]||p.x>b[2]||p.z<b[1]||p.z>b[3])return!1;let q=e.ref.project(p.x,p.z);if(q.s<0||q.s>e.length||q.d<-(e.data.median||0)-.4||q.d>e.n*e.W+.4)return!1;let da=Math.abs(r3(e.ref.pose(q.s).a-p.a));return da>.5&&da<2.64});for(let i=0;i<=N;i++){let s=i*k.length/N,o=inn(h.pose(k,s,k.n*k.W/2));o&&a<0&&(a=Math.max(0,s-.5)),(!o||i===N)&&a>=0&&(r.push([a,Math.min(k.length,s+.5)]),a=-1)}return r},JS_=(iv,jx)=>jx.length?iv.flatMap(([a,b])=>D3(b-a,jx.map(([c,d])=>[c-a,d-a])).map(([c,d])=>[c+a,d+a])):iv;'
 'for(let k of h.edgeList){if(!X1(k))continue;let JX=JX_(k),Z=JS_(k1(k),JX);if(k.data.centreOwner&&k.data.centreLine!=="none"){let X=k.data.median,e1=xe(k,X),n1=JS_(D3(k.length,e1),JX);e1=JS_(e1,JX);')
rep('if(Z.some(([h1,g1])=>n1+3>h1-.5&&n1<g1+.5))continue;let J=c1(k,n1,e1)','if(Z.some(([h1,g1])=>n1+3>h1-.5&&n1<g1+.5)||JX.some(([h1,g1])=>n1+3>h1&&n1<g1))continue;let J=c1(k,n1,e1)')
rep('for(let[X,e1]of D3(k.length,Y))x4(R,k.ref.slice(X,e1),k.n*k.W-.2,Ge,_e,Z1.mark)','for(let[X,e1]of D3(k.length,Y.concat(JX)))x4(R,k.ref.slice(X,e1),k.n*k.W-.2,Ge,_e,Z1.mark)')
# 13. плавні повороти: згладжені траєкторії зʼєднувачів, курс AI-авто — по хорді між осями
rep('var Va=r=>new W3(','function SmP(p){if(!p||p.length<3)return p;let q=[p[0]],acc=0,st=.5;for(let i=1;i<p.length;i++){let a=p[i-1],b=p[i],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<1e-6)continue;let t=st-acc;for(;t<L;t+=st)q.push([a[0]+(b[0]-a[0])*t/L,a[1]+(b[1]-a[1])*t/L]);acc=L-(t-st)}let e=p[p.length-1],z=q[q.length-1];Math.hypot(e[0]-z[0],e[1]-z[1])<.2&&q.length>2&&q.pop(),q.push([e[0],e[1]]);if(q.length<7)return p;for(let k=0;k<8;k++){let r=q.map(v=>v.slice());for(let i=2;i<q.length-2;i++)r[i]=[.25*q[i-1][0]+.5*q[i][0]+.25*q[i+1][0],.25*q[i-1][1]+.5*q[i][1]+.25*q[i+1][1]];q=r}return q}'
 'function FiL(P,T){if(P.length<3)return P;let o=[P[0]];for(let i=1;i<P.length-1;i++){let a=P[i-1],b=P[i],c=P[i+1],l1=Math.hypot(b[0]-a[0],b[1]-a[1]),l2=Math.hypot(c[0]-b[0],c[1]-b[1]);if(l1<.1||l2<.1){o.push(b);continue}let u1=[(b[0]-a[0])/l1,(b[1]-a[1])/l1],u2=[(c[0]-b[0])/l2,(c[1]-b[1])/l2],cs=u1[0]*u2[0]+u1[1]*u2[1];if(cs>.998){o.push(b);continue}let t=Math.min(T,.45*l1,.45*l2),A=[b[0]-u1[0]*t,b[1]-u1[1]*t],B=[b[0]+u2[0]*t,b[1]+u2[1]*t],N=Math.max(3,Math.ceil(Math.acos(Math.max(-1,Math.min(1,cs)))*57/8));for(let j=0;j<=N;j++){let w=j/N,m=1-w;o.push([m*m*A[0]+2*m*w*b[0]+w*w*B[0],m*m*A[1]+2*m*w*b[1]+w*w*B[1]])}}return o.push(P[P.length-1]),o}'
 'function PA_(c,d){let L=c.legs,i=c.leg,s=c.s+d;for(;s>L[i].path.length&&i<L.length-1;)s-=L[i].path.length,i++;for(;s<0&&i>0;)i--,s+=L[i].path.length;return L[i].path.pose(s)}'
 'var Va=r=>new W3(')
rep('for(let h of e.connectors){let f=Va(h.path)','for(let h of e.connectors){h.__sm||(h.path=SmP(h.path),h.__sm=1);let f=Va(h.path)')
rep('let U=T.path.pose(c.s),z=Math.sin(U.a),E=-Math.cos(U.a);c.x=U.x-E*c.off,c.z=U.z+z*c.off,c.a=U.a+M','let U=T.path.pose(c.s),z=Math.sin(U.a),E=-Math.cos(U.a);c.x=U.x-E*c.off,c.z=U.z+z*c.off;{let F_=PA_(c,1.3),R_=PA_(c,-1.3),dx=F_.x-R_.x,dz=F_.z-R_.z;c.a=(dx*dx+dz*dz>.5?sg(dx,dz):U.a)+M}')
# краї другорядних вулиць — скруглення зламів
rep('return k;let Z=k.pts.map(Y=>[Y[0],Y[1]]);','return k;let Z=FiL(k.pts.map(Y=>[Y[0],Y[1]]),Math.max(3,(k.width||6)*1.2));')
# 14. бордюрні заокруглення на гострих примиканнях: радіус зменшується, а не пропускається
rep('let _1=5.5/Math.tan(g1/2);if(_1>14)return!1;','let rr_=Math.min(5.5,14*Math.tan(g1/2));if(rr_<1.5)return!1;let _1=rr_/Math.tan(g1/2);')
rep('ae=5.5/Math.sin(g1/2),oe={x:J.x+H1/Y1*ae','ae=rr_/Math.sin(g1/2),oe={x:J.x+H1/Y1*ae')
rep('Ae.push({x:oe.x+Math.cos(W2)*5.5,z:oe.z+Math.sin(W2)*5.5})','Ae.push({x:oe.x+Math.cos(W2)*rr_,z:oe.z+Math.sin(W2)*rr_})')
# 15. після перестроювання покажчик не вимикається сам — учень вимикає його сам (як у реальному авто)
rep('this.lane=t.target,this.sig===t.sign&&(this.sig=0),this.change=null','this.lane=t.target,this.change=null',2)
# 16. графіка: ореол стоп-сигналів і поворотників AI-авто (видно вдень здалеку)
rep('sv=new be({color:16722466,toneMapped:!1})','GlT_=null,GlM_=(c,o)=>{if(!GlT_){let v=document.createElement("canvas");v.width=v.height=64;let x=v.getContext("2d"),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,"rgba(255,255,255,1)"),g.addColorStop(.25,"rgba(255,255,255,.55)"),g.addColorStop(1,"rgba(255,255,255,0)"),x.fillStyle=g,x.fillRect(0,0,64,64),GlT_=new i3(v)}return new be({map:GlT_,color:c,transparent:!0,opacity:o,blending:2,depthWrite:!1,toneMapped:!1})},GlR_=null,GlA_=null,GlP_=null,GlH_=(m,x,y,z,sz,back)=>{GlP_||(GlP_=new y2(1,1));let q=new J1(GlP_,m);return q.position.set(x,y,z),q.scale.set(sz,sz,1),back||(q.rotation.y=Math.PI),q.visible=!1,q.renderOrder=3,q},sv=new be({color:16722466,toneMapped:!1})')
rep('for(let c of[-1,1])if(i&&this.tail.push(qn(sv,c*u*.52,1,f+.01,.34,.14,.08)),n){let g=c<0?this.sigL:this.sigR;g.push(qn(Ro,c*u*.62,.8,h-.01,.26,.14,.08)),g.push(qn(Ro,c*u*.68,1,f+.01,.26,.14,.08))}',
 'GlR_||(GlR_=GlM_(16721960,.7),GlA_=GlM_(16755200,.8));for(let c of[-1,1])if(i&&this.tail.push(qn(sv,c*u*.52,1,f+.01,.4,.18,.08),GlH_(GlR_,c*u*.52,1,f+.08,.8,!0)),n){let g=c<0?this.sigL:this.sigR;g.push(qn(Ro,c*u*.62,.8,h-.01,.3,.16,.08),GlH_(GlA_,c*u*.62,.8,h-.08,.6,!1)),g.push(qn(Ro,c*u*.68,1,f+.01,.3,.16,.08),GlH_(GlA_,c*u*.68,1,f+.08,.6,!0))}')
# 17. графіка: ACES і мʼякші тіні на середній якості; MSAA на будь-якому екрані
rep('L2.toneMapping=e?xn:H3,L2.toneMappingExposure=e?.95:.5','L2.toneMapping=t?H3:xn,L2.toneMappingExposure=e?.95:t?.5:+(window.__expo||1.05)')
rep('u2.castShadow=!t;let n=e?42:34','u2.castShadow=!t,u2.shadow.radius=e?1:2.5;let n=e?42:34')
rep('antialias:J5<2','antialias:!0')
# 18. графіка: макроплями й латки на асфальті, потерта розмітка (шейдер поверх текстури, лише граф-рушій)
rep('function SmP(p){','var WetU_={value:0},CldT_={value:0},CldA_={value:0};(function CL_(){CldT_.value=performance.now()/1e3,requestAnimationFrame(CL_)})();function DrP_(on){let e=document.getElementById("drops_");if(!e&&on){e=document.createElement("div"),e.id="drops_",e.style.cssText="position:fixed;inset:0;pointer-events:none;z-index:1;opacity:.6";let g=[];for(let i=0;i<40;i++){let x=Math.random()*100,y=Math.random()*100,r=3+Math.random()*8;g.push("radial-gradient(circle at "+x+"% "+y+"%,rgba(255,255,255,.32) 0,rgba(255,255,255,.1) "+r*.55+"px,rgba(255,255,255,0) "+r+"px)")}e.style.backgroundImage=g.join(","),_3.insertAdjacentElement("afterend",e)}e&&(e.style.display=on?"block":"none")}function AsW_(u){let H=`float hs_(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float vn_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs_(i),hs_(i+vec2(1,0)),f.x),mix(hs_(i+vec2(0,1)),hs_(i+vec2(1,1)),f.x),f.y);}`,W=(m,k,body,rb)=>{if(!m)return;m.customProgramCacheKey=()=>k,m.onBeforeCompile=sh=>{sh.vertexShader="varying vec3 vWp_;\\n"+sh.vertexShader.replace("#include <project_vertex>","#include <project_vertex>\\nvWp_=(modelMatrix*vec4(transformed,1.0)).xyz;"),sh.uniforms.uWet=WetU_,sh.uniforms.uTm=CldT_,sh.uniforms.uCl=CldA_,sh.fragmentShader="varying vec3 vWp_;uniform float uWet;uniform float uTm;uniform float uCl;\\n"+H+"\\n"+sh.fragmentShader.replace("#include <map_fragment>","#include <map_fragment>\\n{"+body+"}").replace("#include <roughnessmap_fragment>","#include <roughnessmap_fragment>\\n{"+(rb||"")+"}")},m.needsUpdate=!0},A="vec2 p=vWp_.xz;float n=vn_(p*.045)*.6+vn_(p*.13)*.4;diffuseColor.rgb*=mix(.68,1.14,n*n*(3.-2.*n));vec2 c=floor(p/6.);if(hs_(c)>.8){vec2 f=fract(p/6.),lo=vec2(hs_(c+3.1),hs_(c+7.7))*.4+.1,sz=vec2(hs_(c+1.3),hs_(c+5.2))*.35+.2;if(all(greaterThan(f,lo))&&all(lessThan(f,lo+sz)))diffuseColor.rgb*=.62;}float pd=smoothstep(.62,.72,vn_(vWp_.xz*.09)*.7+vn_(vWp_.xz*.4)*.3);diffuseColor.rgb*=mix(1.,mix(.6,.42,pd),uWet);",CL="diffuseColor.rgb*=1.-uCl*.3*smoothstep(.42,.68,vn_(vWp_.xz*.007+vec2(uTm*.015,uTm*.006)));",RB="float pd2=smoothstep(.62,.72,vn_(vWp_.xz*.09)*.7+vn_(vWp_.xz*.4)*.3);roughnessFactor=mix(roughnessFactor,mix(.32,.06,pd2),uWet);";A+=CL,W(u.asph,"asw",A,RB),W(u.fil,"asw",A,RB),W(u.side,"cld",CL),u.__cl=m=>W(m,"cld",CL),W(u.mark,"mkw","vec2 p=vWp_.xz;float m=vn_(p*1.6)*.6+vn_(p*5.)*.4;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.34),smoothstep(.42,.78,m)*.8);"+CL);return 0}function SmP(p){')
rep('u1={asph:q1(-1,I),side:q1(-2,r1),fil:q1(-3,I),edge:q1(-2,null),mark:q1(-4,null),props:q1(0,null),glass:q1(0,null,!0)}','u1={asph:q1(-1,I),side:q1(-2,r1),fil:q1(-3,I),edge:q1(-2,null),mark:q1(-4,null),props:q1(0,null),glass:q1(0,null,!0)},AsZ_=AsW_(u1)')
# 19. графіка: фасади — різні штори/скло, балконні плити (шейдер вікон)
rep('diffuseColor.rgb = mix(diffuseColor.rgb, w.rgb / tint, w.a); }','diffuseColor.rgb = mix(diffuseColor.rgb, w.rgb / tint, w.a); vec2 gq = vWUv * vec2(6.0, 4.0); vec2 cq = floor(gq); vec2 fq = fract(gq); float hq = fract(sin(dot(cq, vec2(12.9898, 78.233))) * 43758.5453); float hz = fract(hq * 7.13); if (w.a > 0.5) diffuseColor.rgb *= mix(vec3(0.78, 0.82, 0.9), vec3(1.12, 1.05, 0.95), hz); if (hq > 0.7 && fq.x > 0.08 && fq.x < 0.92) { if (fq.y < 0.17) diffuseColor.rgb *= 0.6; else if (fq.y < 0.22) diffuseColor.rgb *= 1.18; } }')
# 20. мокрий асфальт у дощ (глянець, відбиття неба, калюжі)
rep('function rS(){aS(),hS(),','function rS(){WetU_.value=n2==="rain"?1:0,aS(),hS(),')
# 21. графіка: деталі вулиці — кущі, тополі, урни біля ліхтарів
rep('S.at(h1.x,h1.z).trees.push({x:h1.x,z:h1.z,s:.8+c()*.6,y0:0})','S.at(h1.x,h1.z).trees.push({x:h1.x,z:h1.z,s:.8+c()*.6,y0:0,p:c()<.25}),c()<.7&&(()=>{let b_=h.pose(X,j+5,J+(n1>0?1.5:-1.5));q(b_.x,b_.z,2,X)||T(b_.x,b_.z,1.6)||t1(b_.x,b_.z,4)||S.at(b_.x,b_.z).trees.push({x:b_.x,z:b_.z,s:.55+c()*.3,y0:0,b:1})})()')
rep('k.trees.forEach((X,e1)=>{Z.setMatrixAt(e1,ce(X.x,X.y0+.7*X.s,X.z,0,.3*X.s,1.4*X.s,.3*X.s));','k.trees.forEach((X,e1)=>{Z.setMatrixAt(e1,X.b?ce(X.x,-5,X.z,0,.01,.01,.01):ce(X.x,X.y0+.7*X.s,X.z,0,.3*X.s,1.4*X.s,.3*X.s));')
rep('d?Y.setMatrixAt(j,ce(X.x+(J?(J===1?.8:-.7)*X.s:0),X.y0+(2.7+(J?.1*J:.5))*X.s,X.z+(J===2?.6*X.s:J===1?-.5*X.s:0),c()*6,(1.3-.15*J)*X.s,(1.2-.1*J)*X.s,(1.3-.15*J)*X.s))',
 'd?Y.setMatrixAt(j,X.b?ce(X.x+(J?(J===1?.55:-.5)*X.s:0),X.y0+(.55+.1*J)*X.s,X.z+(J===2?.45*X.s:J===1?-.4*X.s:0),c()*6,(1.05-.1*J)*X.s,(.7-.05*J)*X.s,(1.05-.1*J)*X.s):X.p?ce(X.x,X.y0+(3.3+.7*J)*X.s,X.z,c()*6,(.72-.1*J)*X.s,(2.1-.3*J)*X.s,(.72-.1*J)*X.s):ce(X.x+(J?(J===1?.8:-.7)*X.s:0),X.y0+(2.7+(J?.1*J:.5))*X.s,X.z+(J===2?.6*X.s:J===1?-.5*X.s:0),c()*6,(1.3-.15*J)*X.s,(1.2-.1*J)*X.s,(1.3-.15*J)*X.s))')
rep('(Y%2?S.at(j,h1).cu:S.at(j,h1).sq).push(ce(j,Qe,h1,Math.PI/2-J.a,7,g1,7)),re.push(','Y%3===0&&P.addGeometry(j3,ce(j+Math.sin(J.a)*1.3,Qe+.45,h1-Math.cos(J.a)*1.3,0,.45,.9,.45),Z1.black),(Y%2?S.at(j,h1).cu:S.at(j,h1).sq).push(ce(j,Qe,h1,Math.PI/2-J.a,7,g1,7)),re.push(')
# 22. графіка: фари/габарити вночі, відблиски вогнів на мокрому, бризки, краплі, тіні хмар, клювок кузова
rep('GlR_=null,GlA_=null,','GlR_=null,GlA_=null,GlW_=null,GlR2_=null,GlSR_=null,GlSW_=null,GlSP_=null,GlS_=(m,x,z,w,l)=>{GlP_||(GlP_=new y2(1,1));let q=new J1(GlP_,m);return q.rotation.x=-Math.PI/2,q.position.set(x,.04,z),q.scale.set(w,l,1),q.visible=!1,q.renderOrder=3,q},')
rep('GlR_||(GlR_=GlM_(16721960,.7),GlA_=GlM_(16755200,.8));','GlR_||(GlR_=GlM_(16721960,.7),GlA_=GlM_(16755200,.8),GlW_=GlM_(16775392,.75),GlR2_=GlM_(16721960,.35),GlSR_=GlM_(16721960,WetU_.value?.45:0),GlSW_=GlM_(16775392,WetU_.value?.35:0),GlSP_=new be({map:GlT_,color:15132390,transparent:!0,opacity:.3,depthWrite:!1}));')
rep('GlH_(GlR_,c*u*.52,1,f+.08,.8,!0))','GlH_(GlR_,c*u*.52,1,f+.08,.8,!0),GlS_(GlSR_,c*u*.52,f+1.9,.55,3.2))')
rep('this.head.push(g);','this.head.push(g,GlH_(GlW_,c*u*.58,.72,h-.08,1,!1),GlS_(GlSW_,c*u*.58,h-2.4,.65,4.2));')
rep('this.dim.push(S)}','this.dim.push(S,GlH_(GlR2_,c*u*.52,1,f+.08,.5,!0))}')
rep('for(let c of[...this.tail,...this.sigL,...this.sigR,...this.head,...this.dim])this.group.add(c)','if(n&&i){let q=new J1(GlP_,GlSP_);q.position.set(0,.55,f+1),q.scale.set(2.6,1.1,1),q.visible=!1,q.renderOrder=3,this.spray=q,this.group.add(q)}for(let c of[...this.tail,...this.sigL,...this.sigR,...this.head,...this.dim])this.group.add(c)')
rep('h.seen=this.frame,h.setBlob(this.quality==="low"),h.place(d.x,d.z,d.a,d.braking,n)','h.seen=this.frame,h.setBlob(this.quality==="low"),h.place(d.x,d.z,d.a,d.braking,n),h.spray&&(h.spray.visible=WetU_.value>0&&d.v>6),h.group.children[0]&&(h.__pt=(h.__pt||0)+((d.braking&&d.v>1?-.022:0)-(h.__pt||0))*.12,h.group.children[0].rotation.x=h.__pt)')
rep('function rS(){WetU_.value=n2==="rain"?1:0,','function rS(){WetU_.value=n2==="rain"?1:0,GlSR_&&(GlSR_.opacity=n2==="rain"?.45:0,GlSW_.opacity=n2==="rain"?.35:0),CldA_.value=n2==="clear"&&X2==="day"&&w2!=="low"?1:0,DrP_(n2==="rain"),')
rep('k.receiveShadow=!0,k.frustumCulled=!1,g.add(k)}','k.receiveShadow=!0,k.frustumCulled=!1,u1.__cl&&u1.__cl(k.material),g.add(k)}')
# 23. графіка: ореол увімкнених секцій світлофора (ділить instanceColor з лампами)
rep('te.instanceMatrix.needsUpdate=!0,te.frustumCulled=!1,g.add(te));','te.instanceMatrix.needsUpdate=!0,te.frustumCulled=!1,g.add(te),(()=>{let m=GlM_(16777215,.85);m.polygonOffset=!0,m.polygonOffsetFactor=-2;let q=new k2(new p5(.55,16),m,we.length);we.forEach((k,Z)=>q.setMatrixAt(Z,k)),q.instanceColor=te.instanceColor,q.instanceMatrix.needsUpdate=!0,q.frustumCulled=!1,q.renderOrder=3,g.add(q)})());')
# 24. машини: окремі колеса (обертання, поворот передніх), лак і скло, крен у поворотах, номери UA і дзеркала, кольори, бруд/іній, знак «Н»
rep('n.scene.traverse(l=>{let d=l;if(!d.isMesh)return;let h=d.geometry.clone().applyMatrix4(d.matrixWorld);t&&h.rotateY(t),s.push(h),i.push(d.material)});',
 'let wh_=[],sb_=[],ib_=[];n.scene.traverse(l=>{let d=l;if(!d.isMesh)return;let h=d.geometry.clone().applyMatrix4(d.matrixWorld);t&&h.rotateY(t),s.push(h),i.push(d.material);if(/^wheel-(front|back)-(left|right)/.test(d.name||"")){let g=h.clone();g.computeBoundingBox();let c=new K;g.boundingBox.getCenter(c),g.translate(-c.x,-c.y,-c.z),wh_.push({geo:g,mat:d.material,x:c.x,y:c.y,z:c.z,r:(g.boundingBox.max.y-g.boundingBox.min.y)/2,f:/front/.test(d.name)})}else sb_.push(h),ib_.push(d.material)});')
rep('return{geo:o,mat:a?i[0]:i,box:o.boundingBox.clone()}}',
 'let R_={geo:o,mat:a?i[0]:i,box:o.boundingBox.clone()};if(wh_.length>=4&&a&&ib_.every(l=>l===i[0])){let b=sb_.length===1?sb_[0]:I5(sb_,!1);b&&(R_.geoB=b,R_.wheels=wh_,CarM_(i[0]))}return R_}')
rep('let l=o.clone();return(d=l.color)==null||d.copy(i),l.userData.shared=!0,l}',
 'let l=o.clone();return o.onBeforeCompile&&(l.onBeforeCompile=o.onBeforeCompile,l.customProgramCacheKey=o.customProgramCacheKey),(d=l.color)==null||d.copy(i),l.userData.shared=!0,l}')
rep('d.scale.set(o,l,a),d.position.y=-e.box.min.y*l,d.castShadow=!0,d.receiveShadow=!1,this.group.add(d);',
 'd.scale.set(o,l,a),d.position.y=-e.box.min.y*l,d.castShadow=!0,d.receiveShadow=!1,this.group.add(d),this.body=d,CarX_(this,e,d,o,l,a,i);')
CARJS='\nvar CarU_={uDirt:{value:0},uFrost:{value:0}};\nfunction CarM_(m){m.onBeforeCompile=sh=>{sh.uniforms.uDirt=CarU_.uDirt,sh.uniforms.uFrost=CarU_.uFrost;\nsh.vertexShader=sh.vertexShader.replace("#include <common>","#include <common>\\nvarying float vCy_;varying vec3 vOn_;").replace("#include <begin_vertex>","#include <begin_vertex>\\nvCy_=position.y;vOn_=normal;");\nsh.fragmentShader=sh.fragmentShader.replace("#include <common>","#include <common>\\nvarying float vCy_;varying vec3 vOn_;uniform float uDirt;uniform float uFrost;")\n.replace("#include <map_fragment>","#include <map_fragment>\\nfloat lu_=dot(diffuseColor.rgb,vec3(.3,.59,.11));float wn_=0.;\\n#ifdef USE_MAP\\nwn_=step(vMapUv.x,.26)*step(.765,vMapUv.y)*(1.-step(.8,abs(vOn_.z))*step(vCy_,.62));if(wn_>.5)diffuseColor.rgb=mix(vec3(.035,.045,.06),vec3(.13,.15,.19),clamp((vMapUv.y-.77)*4.5,0.,1.));\\n#endif\\nfloat gq_=max(lu_<.16?1.:0.,wn_);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.31,.25),uDirt*.6*smoothstep(.42,.12,vCy_));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.82,.88,.94),uFrost*gq_*.7);")\n.replace("#include <roughnessmap_fragment>","#include <roughnessmap_fragment>\\nroughnessFactor=gq_>.5?mix(.06,.5,uFrost):mix(.34,.75,uDirt*smoothstep(.42,.12,vCy_));")\n.replace("#include <metalnessmap_fragment>","#include <metalnessmap_fragment>\\nmetalnessFactor=gq_>.5?.45:.18;")},m.customProgramCacheKey=()=>"carm",m.needsUpdate=!0}\nvar CarP_=null,CarPM_=null,CarUM_=null;\nfunction CarPT_(){if(CarP_)return;let v=document.createElement("canvas");v.width=256,v.height=320;let x=v.getContext("2d"),L="ABCEHIKMOPTX",r=n=>L[Math.floor(Math.random()*L.length)];\nfor(let i=0;i<8;i++){let y=i*32;x.fillStyle="#fafafa",x.fillRect(0,y,256,32),x.fillStyle="#1f4fbf",x.fillRect(0,y,30,32),x.fillStyle="#ffd500",x.fillRect(8,y+5,14,8),x.fillStyle="#111",x.font="bold 24px Arial",x.textBaseline="middle",x.fillText(r()+r()+" "+String(1e3+Math.floor(Math.random()*9e3)).slice(0,4)+" "+r()+r(),36,y+17),x.strokeStyle="#111",x.lineWidth=2,x.strokeRect(1,y+1,254,30)}\nx.fillStyle="#111",x.fillRect(0,0,4,256),x.fillStyle="#1f4fbf",x.fillRect(0,0,30,6),["Л","Б","Т","В"].forEach((t,k)=>{let cx=k*64+32,cy=288,g=x.createLinearGradient(cx-28,cy-28,cx+28,cy+28);g.addColorStop(0,"#f4f4f4"),g.addColorStop(.5,"#8a8f96"),g.addColorStop(1,"#e8e8e8"),x.fillStyle="#2a2f36",x.fillRect(k*64,256,64,64),x.beginPath(),x.ellipse(cx,cy,28,22,0,0,7),x.fillStyle=g,x.fill(),x.beginPath(),x.ellipse(cx,cy,21,15,0,0,7),x.fillStyle=k%2?"#0f2a55":"#5a0f14",x.fill(),x.fillStyle="#eee",x.font="bold 22px Arial",x.textAlign="center",x.textBaseline="middle",x.fillText(t,cx,cy+1)}),CarP_=new i3(v),CarP_.anisotropy=4,CarPM_=new Ie({map:CarP_,roughness:.5,metalness:.1});\nlet u=document.createElement("canvas");u.width=u.height=64;let q=u.getContext("2d");q.fillStyle="#fff",q.beginPath(),q.moveTo(32,3),q.lineTo(61,58),q.lineTo(3,58),q.closePath(),q.fill(),q.lineWidth=6,q.strokeStyle="#d81e1e",q.stroke(),q.fillStyle="#111",q.font="bold 28px Arial",q.textAlign="center",q.fillText("Н",32,50),CarUM_=new be({map:new i3(u),transparent:!0,alphaTest:.5,side:2})}\nfunction CarC_(k,id){if(k==="van"&&id%3===0)return{key:k,color:16107520};if(k==="taxi"||id%2)return;let P=[14423100,2003199,3355443,15658734,9807270,1644912,8388608,3050327,13421772,7372944];return{key:k,color:P[id%P.length]}}\nfunction CarX_(c,e,d,o,l,a,i){if(!i||!e.wheels||!e.geoB||Array.isArray(d.material))return;CarPT_();let H=(e.box.max.y-e.box.min.y)*l,y0=d.position.y,h=e.box.min.z*a,f=e.box.max.z*a,u=e.box.max.x*o;\nc.gF=e.geo,c.gB=e.geoB,c.wh=[],c.nr=!1;let zf=0,zb=0;for(let w of e.wheels){let m=new J1(w.geo,w.mat);m.scale.set(o,l,a),m.position.set(w.x*o,w.y*l+y0,w.z*a),m.rotation.order="YXZ",m.castShadow=!0,m.visible=!1,m.userData.f=w.f,c.wh.push(m),c.group.add(m),w.f?zf=w.z*a:zb=w.z*a,c.wr=w.r*l}c.wb=Math.abs(zf-zb)||2.5;\nlet g=[],pl=(z,rot,row)=>{let q=new y2(.52,.115);rot&&q.rotateY(Math.PI),q.translate(0,H*.27,z);let uv=q.attributes.uv;for(let j=0;j<uv.count;j++)uv.setXY(j,uv.getX(j),1-(row+1-uv.getY(j))/10);g.push(q)},em=(z,rot,k)=>{let q=new y2(.2,.16);rot&&q.rotateY(Math.PI),q.translate(0,H*.27+.17,z);let uv=q.attributes.uv;for(let j=0;j<uv.count;j++)uv.setXY(j,(k+uv.getX(j))/4,uv.getY(j)*.2);g.push(q)},row=Math.floor(Math.random()*8);\npl(f+.012,!1,row),pl(h-.012,!0,row);{let k=Math.floor(Math.random()*4);em(f+.016,!1,k),em(h-.016,!0,k)}{let fs=zf>=0?1:-1;if(e.ws_===void 0){e.ws_=null;let G=e.geo,P=G.attributes.position,N=G.attributes.normal,U=G.attributes.uv;if(P&&N&&U){let my=1e9,mz=0,mx=0;for(let j=0;j<P.count;j++){let x=U.getX(j),y=U.getY(j);if(x>.26||y<.765||N.getZ(j)*fs<.35)continue;let py=P.getY(j);if(py<e.box.min.y+(e.box.max.y-e.box.min.y)*.5)continue;py<my-.01?(my=py,mz=P.getZ(j)):Math.abs(py-my)<=.01&&(mz=fs>0?Math.max(mz,P.getZ(j)):Math.min(mz,P.getZ(j))),mx=Math.max(mx,Math.abs(P.getX(j)))}my<1e8&&(e.ws_={y:my,z:mz,w:mx})}}let W_=e.ws_;if(W_)for(let k of[-1,1]){let q=new Ce(W_.w*o*.8,.02,.035);q.rotateY(k*.07),q.translate(k*W_.w*o*.42,W_.y*l+y0+.02,W_.z*a+fs*.03);let uv=q.attributes.uv;for(let j=0;j<uv.count;j++)uv.setXY(j,.005,.5);g.push(q)}}for(let s of[-1,1]){let q=new Ce(.09,.11,.17);q.translate(s*(u+.04),H*.56,h+(f-h)*.3);let uv=q.attributes.uv;for(let j=0;j<uv.count;j++)uv.setXY(j,.005,.5);g.push(q)}\nlet G=I5(g,!1);if(G){let m=new J1(G,CarPM_);m.visible=!1,c.ext=m,c.group.add(m)}\nif(Math.random()<.07){let m=new J1(new y2(.42,.42),CarUM_);m.position.set(0,H+.24,h+(f-h)*.42),c.uS=m,m.visible=!1,c.group.add(m)}}\nfunction WhU_(c,near,dt){if(!c.wh)return;if(near!==c.nr){c.nr=near,c.body.geometry=near?c.gB:c.gF;for(let w of c.wh)w.visible=near;c.ext&&(c.ext.visible=near),c.uS&&(c.uS.visible=near)}if(!near){c.lx=void 0;return}\nlet x=c.group.position.x,z=c.group.position.z,ya=c.ya||0;if(c.lx!==void 0){let dx=x-c.lx,dz=z-c.lz,ds=Math.hypot(dx,dz);if(ds<5){let fw=Math.sin(ya)*dx-Math.cos(ya)*dz;c.sp=(c.sp||0)+(fw>=0?1:-1)*ds/(c.wr||.35);let dy=r3(ya-c.ly),st=ds>.02?Math.max(-.55,Math.min(.55,Math.atan(dy*c.wb/ds))):(c.st||0);c.st=(c.st||0)+(st-(c.st||0))*.25;\nlet rl=dt>1e-3?Math.max(-.045,Math.min(.045,ds/dt*dy/dt*.0035)):0;c.rl=(c.rl||0)+(rl-(c.rl||0))*.15,c.body.rotation.z=c.rl}}\nc.lx=x,c.lz=z,c.ly=ya;for(let w of c.wh)w.rotation.set(-(c.sp||0),w.userData.f?-(c.st||0):0,0)}\n'
rep('var WetU_={value:0}',CARJS+'var WetU_={value:0}')
# кольори руху: частина рухомих машин — пофарбовані (як припарковані), маршрутки — жовті фургони
rep('h=new Ds(this.models.cars[c],d.len,!g,g?{key:c,color:d.color}:void 0,!g&&!S)',
 'h=new Ds(this.models.cars[c],d.len,!g,g?{key:c,color:d.color}:CarC_(c,d.id),!g&&!S)')
rep('h.spray&&(h.spray.visible=WetU_.value>0&&d.v>6),','h.spray&&(h.spray.visible=WetU_.value>0&&d.v>6),WhU_(h,(d.x-e.player.x)**2+(d.z-e.player.z)**2<2025,n),')
rep('function rS(){WetU_.value=n2==="rain"?1:0,','function rS(){WetU_.value=n2==="rain"?1:0,CarU_.uDirt.value=n2==="rain"||n2==="snow"?1:0,CarU_.uFrost.value=n2==="ice"?1:0,')
# 25. автобуси/тролейбуси рушають від зупинок (ліве «покажчик», виїзд у правий ряд; тримають дистанцію до учня й авто попереду) — учень має дати можливість рушити; кишені на вул. Мрії (Нивки, Дитячий сад — у бік Турчина)
BUY=esc("Не дали маршрутному транспорту рушити від зупинки")
BUH=esc("Автобус рушає від зупинки — пригальмуйте й дайте йому виїхати.")
BUSJS=(r"""Un.severity.busYield="serious";Xn.busYield="%s";var BayL_=[],BayN_={"Готель \"Нивки\"":1,"Дитячий сад":1};
function BayHit_(x,z){for(let b of BayL_)if(Math.abs(x-b.x)<26&&Math.abs(z-b.z)<26){let dx=x-b.x,dz=z-b.z,u=dx*b.ux+dz*b.uz,v=dx*b.vx+dz*b.vz;if(Math.abs(u)<24&&v>-1&&v<4.6)return!0}return!1}
var BusMs_={};function BusM_(tb){if(BusMs_[tb])return BusMs_[tb];let e=new F1,L=12,W=2.5,H=3.05,B=(x,y,z,a,b,c,col)=>e.addGeometry(bt,X3(x,y,z,a,b,c),F1.color(col)),bc=tb?0x2c7fd6:0xe8c21a;
B(0,.35+(H-.35)/2,0,W,H-.35,L,0xf0f0f0),B(0,.75,0,W+.02,.5,L*.99,bc),B(0,2.0,.3,W+.03,1.0,L*.86,0x1b232d),B(0,1.75,-L/2-.005,W*.9,1.6,.02,0x1b232d),B(0,2.78,-L/2-.01,W*.7,.3,.02,0xff8a00),B(0,2.0,L/2+.005,W*.8,.8,.02,0x1b232d),
B(W/2+.015,1.35,-L*.3,.02,2.0,1.2,0x2a2f36),B(W/2+.015,1.35,L*.12,.02,2.0,1.2,0x2a2f36),B(0,H+.08,.5,W*.6,.16,L*.4,0xcfd3d8);for(let x of[-1,1]){for(let q=-4;q<=4;q++)B(x*(W/2+.02),2.0,q*1.3+.3,.02,1.0,.12,0xf0f0f0);B(x*(W/2-.35),.7,-L/2-.01,.36,.18,.02,0xfffbe8),B(x*(W/2-.3),.8,L/2+.01,.28,.3,.02,0xd01010),B(x*(W/2+.25),2.25,-L/2+.25,.08,.5,.08,0x111111),B(x*(W/2+.12),2.55,-L/2+.25,.3,.06,.06,0x111111)}B(0,.42,-L/2-.06,W*1.01,.3,.12,0x2a2d33),B(0,.42,L/2+.06,W*1.01,.3,.12,0x2a2d33),B(0,.62,-L/2-.012,.52,.12,.02,0xf5f5f5);
for(let z of[-L*.31,L*.27])for(let x of[-1,1])B(x*(W/2-.15),.48,z,.34,.96,.96,0x121212);
if(tb){for(let x of[-.35,.35]){let m=X3(x,H+1.0,L*.12+1.8,.06,.06,5.2);m.multiply(new T1().makeRotationX(.42)),e.addGeometry(bt,m,F1.color(0x222222))}}
let g=e.build();g.computeBoundingBox();return BusMs_[tb]={geo:g,mat:new Ie({vertexColors:!0,roughness:.45,metalness:.15}),box:g.boundingBox.clone(),exact:!0}}
function BusStep(m,dt){if(m.result||!m.net||!m.net.pose||!m.traffic||!m.traffic.cars)return;let B=m.__bus;B||(B=m.__bus={done:{},list:[],k:0});let d=m.net.data;
if(!B.list.length&&m.mode==="edge"&&m.edge&&d&&d.busStops){let e=m.edge;for(let bs of d.busStops){if(bs.edge!==e.id||B.done[bs.id])continue;let ah=bs.s-m.s;if(ah<55||ah>260||bs.s>e.length-30)continue;B.done[bs.id]=1;let bay=!!(BayN_[bs.name]&&/mrii_n/.test(e.id));if(!bay&&Math.random()>.6)continue;
let R=e.n-1,dR=m.net.laneD(e,R),d0=bay?e.n*e.W+1.5:dR+.25,p=m.net.pose(e,bs.s,d0);m.traffic.cars=m.traffic.cars.filter(c=>{if(c.kind!=="car")return!0;let q=e.ref.project(c.x,c.z);return!(Math.abs(q.s-bs.s)<22&&Math.abs(q.d-dR)<1.6)});
let tb=Math.random()<.35?1:0,o={id:9e5+B.k++,legs:[{path:e.ref,kind:"lane",edge:e,lane:R,s0:0}],leg:0,s:bs.s,v:0,v0:0,len:12,hw:1.25,color:0,x:p.x,z:p.z,a:p.a,braking:!0,kind:"bus",hazard:!1,turn:0,off:0,offT:0,lcSig:0,acc:0,leadId:-1,plan:null,commit:!1,home:R,merge:!1,bus:{e,bay,d0,dR,s0:bs.s,st:"wait",t:0,y:bay?.14:0,tb,trig:22+Math.random()*16,f:!1}};
m.traffic.cars.push(o),B.list.push(o);break}}
for(let o of B.list){let b=o.bus,e=b.e;if(m.edge!==e||m.mode!=="edge"){b.gone=!0;continue}let rear=o.s-6-(m.s+(m.cfg.car.length||4.4)/2);
if(b.st==="wait"&&rear<b.trig+45&&m.peds&&m.peds.list){let dr=m.net.pose(e,o.s-4.3,b.d0+1.45);for(let q of m.peds.list){if(q.kind!=="stop"||q.brd===0)continue;let dx=dr.x-q.x,dz=dr.z-q.z,L=Math.hypot(dx,dz);if(L>11)continue;if(L<.45){q.brd=0,q.x=1e6;continue}let st=Math.min(L,1.25*dt);q.x+=dx/L*st,q.z+=dz/L*st,q.a=Math.atan2(dx,-dz),q.speed=1.25,q.brd=1}}if(b.st==="wait"&&rear<b.trig&&rear>-3)b.st="sig",b.t=0,o.turn=-1,m.hint&&m.hint("bus:"+o.id,"%s");
if(b.st==="sig"&&(b.t+=dt)>1.6){let blk=b.bay&&m.traffic.cars.some(c=>{if(c===o||c.kind==="parked"||c.leadId===o.id)return!1;let q=e.ref.project(c.x,c.z),ds=q.s-o.s;return Math.abs(q.d-b.dR)<1.9&&ds>-22&&ds<9});blk||(b.st="go",o.braking=!1)}
if(b.st==="go"||b.st==="run"){let cap=11,dd0=b.d0+(b.dR-b.d0)*Math.min(1,Math.max(0,(o.s-b.s0)/24)),rl=(b.stk||0)>10,nb=(x,z,v1,L1,hw1,cn)=>{let q=e.ref.project(x,z),ds=q.s-o.s,lat=Math.abs(q.d-dd0);cn&&!rl&&ds>-3&&ds<24&&lat<4.8&&(cap=Math.min(cap,Math.max(0,(ds-6-L1-2)*.5)));if(ds>0&&ds<46&&lat<2.1){let g=ds-6-L1;g<40&&(cap=Math.min(cap,Math.max(0,v1+(g-3)*.6)))}else if(!rl&&Math.abs(ds)<6+L1+1.2&&lat<1.25+hw1+.7&&(ds>0||lat>1.3))cap=0};nb(m.x,m.z,m.v,2.2,.95);for(let c of m.traffic.cars){if(c===o||c.kind==="parked")continue;{let lg=c.legs&&c.legs[c.leg];nb(c.x,c.z,c.v||0,(c.len||4.4)/2,c.hw||.95,lg&&lg.kind!=="lane")}}o.v=o.v>cap?Math.max(cap,o.v-7*dt):Math.min(cap,o.v+1.15*dt),o.s+=o.v*dt;b.stk=(b.st==="go"||b.st==="run")&&o.v<.1?(b.stk||0)+dt:0;b.stk>45&&(b.gone=!0);let k=Math.min(1,Math.max(0,(o.s-b.s0)/24)),sm=k*k*(3-2*k),dd=b.d0+(b.dR-b.d0)*sm,k2=Math.min(1,(o.s+1.5-b.s0)/24),s2=k2*k2*(3-2*k2),p=m.net.pose(e,o.s,dd),q=m.net.pose(e,o.s+1.5,b.d0+(b.dR-b.d0)*s2);o.x=p.x,o.z=p.z,o.a=Math.atan2(q.x-p.x,-(q.z-p.z)),b.y=b.bay?.14*(1-sm):0;
if(k>=1&&b.st==="go")b.st="run",o.turn=0;for(let c of m.traffic.cars){if(c===o||c.kind==="parked"||c.kind==="bus")continue;let q=e.ref.project(c.x,c.z),ds=q.s-o.s,L1=(c.len||4.4)/2;if(ds<0&&ds>-(6+L1+1.5)&&Math.abs(q.d-dd)<1.25+(c.hw||.95)+.2){c.v=Math.min(c.v||0,o.v);let lg=c.legs&&c.legs[c.leg];if(lg&&lg.edge===e&&typeof c.s==="number"){let ov=6+L1+1.5+ds;ov>0&&(c.s-=ov)}}}
if(b.st==="go"&&!b.f&&k>.08){let inR=Math.abs(m.d-b.dR)<1.7;inR&&m.v>1.5&&rear<3.5&&rear>-11&&(b.f=!0,m.fault("busYield"))}
if(o.s>e.length-8)b.gone=!0}}
if(B.list.some(o=>o.bus.gone)){let G=new Set(B.list.filter(o=>o.bus.gone).map(o=>o.id));m.traffic.cars=m.traffic.cars.filter(c=>!G.has(c.id)),B.list=B.list.filter(o=>!G.has(o.id))}}
""")%(BUY,BUH)
rep('this.playerWillStop()),this.checkCollisions()','this.playerWillStop()),this.checkCollisions(),BusStep(this,t)')
rep('var WetU_={value:0}',BUSJS+'var WetU_={value:0}')
rep('hl:e.len/2,hw:this.cfg.car.width/2},v:e.v,kind:s','hl:e.len/2,hw:e.hw||this.cfg.car.width/2},v:e.v,kind:s')
# сцена: кишеня (асфальт на рівні тротуару) і павільйон глибше
rep('for(let X of f.busStops){let e1=h.edge(X.edge),n1=e1.ref.project(X.x,X.z),J=e1.n*e1.W,j=n1.d>J/2?1:-1,h1=j>0?Math.min(J+2.6,Math.max(n1.d,J+1.9)):Math.max(-2.6,Math.min(n1.d,-1.9))',
 'for(let X of f.busStops){let e1=h.edge(X.edge),n1=e1.ref.project(X.x,X.z),J=e1.n*e1.W,j=n1.d>J/2?1:-1,h1=j>0?Math.min(J+2.6,Math.max(n1.d,J+1.9)):Math.max(-2.6,Math.min(n1.d,-1.9)),bq_=j>0&&BayN_[X.name]&&/mrii_n/.test(e1.id)&&(()=>{h1=J+4.1;let P0=h.pose(e1,n1.s,J),P1=h.pose(e1,n1.s+1,J);BayL_.push({x:P0.x,z:P0.z,ux:P1.x-P0.x,uz:P1.z-P0.z,vx:Math.cos(P0.a),vz:Math.sin(P0.a)});let dp=t_=>{let a_=Math.abs(t_);return a_<13?3.1:a_>23?0:3.1*(23-a_)/10};for(let t_=-23;t_<23;t_+=2){let A_=h.pose(e1,n1.s+t_,J-.05),B_=h.pose(e1,n1.s+t_+2,J-.05),C_=h.pose(e1,n1.s+t_+2,J+dp(t_+2)),D_=h.pose(e1,n1.s+t_,J+dp(t_));R.quadUp({x:A_.x,z:A_.z},{x:B_.x,z:B_.z},{x:C_.x,z:C_.z},{x:D_.x,z:D_.z},Qe+.006,Z1.asphalt)}})()')
rep('if(q(j,h1,.8,X)||T(j,h1,0)||t1(j,h1,8))continue;','if(q(j,h1,.8,X)||T(j,h1,0)||t1(j,h1,8)||BayHit_(j,h1))continue;')
rep('S.at(h1.x,h1.z).trees.push({x:h1.x,z:h1.z,s:.8+c()*.6,y0:0,p:c()<.25})','BayHit_(h1.x,h1.z)||S.at(h1.x,h1.z).trees.push({x:h1.x,z:h1.z,s:.8+c()*.6,y0:0,p:c()<.25})')
# рендер автобуса
rep('h=new Ds(this.models.cars[c],d.len,!g,g?{key:c,color:d.color}:CarC_(c,d.id),!g&&!S)','h=new Ds(d.bus?BusM_(d.bus.tb):this.models.cars[c],d.len,!g,g?{key:c,color:d.color}:d.bus?void 0:CarC_(c,d.id),!g&&!S)')
rep('d.kind==="car"&&h.setNight(this.night)','(d.kind==="car"||d.bus)&&h.setNight(this.night),d.bus&&(h.group.position.y=d.bus.y)')
# 26. мотоцикли в потоці (частина AI-авто малюється мотоциклом з мотоциклістом)
MOTOJS=r"""var MotoM__=null;function MotoM_(){if(MotoM__)return MotoM__;let e=new F1,B=(x,y,z,a,b,c,col)=>e.addGeometry(bt,X3(x,y,z,a,b,c),F1.color(col));
for(let z of[-.72,.72]){let w=new Ye(.31,.31,.13,14);w.rotateZ(Math.PI/2),e.addGeometry(w,X3(0,.31,z),F1.color(0x141414))}
B(0,.62,0,.26,.34,1.05,0xb3121b),B(0,.84,-.18,.32,.2,.42,0xb3121b),B(0,.86,.3,.28,.1,.5,0x1a1a1a),B(0,.5,.05,.22,.22,.5,0x777777),B(0,1.02,-.6,.7,.04,.04,0x222222),B(0,.78,-.72,.06,.5,.06,0x999999),
B(0,1.27,.12,.38,.56,.28,0x23262b),B(0,1.6,0,.27,.28,.3,0xe6e6e6),B(0,1.6,-.15,.24,.12,.02,0x111111),B(-.19,1.1,-.25,.09,.09,.5,0x23262b),B(.19,1.1,-.25,.09,.09,.5,0x23262b),B(-.16,.75,.15,.11,.45,.12,0x1d2a44),B(.16,.75,.15,.11,.45,.12,0x1d2a44);
let g=e.build();g.computeBoundingBox();return MotoM__={geo:g,mat:new Ie({vertexColors:!0,roughness:.5,metalness:.2}),box:g.boundingBox.clone(),exact:!0}}
"""
rep('var WetU_={value:0}',MOTOJS+'var WetU_={value:0}')
rep('h=new Ds(d.bus?BusM_(d.bus.tb):this.models.cars[c],d.len,','let mo_=!d.bus&&!g&&!S&&d.kind==="car"&&d.id%19===7;h=new Ds(d.bus?BusM_(d.bus.tb):mo_?MotoM_():this.models.cars[c],mo_?2.15:d.len,')
rep('g?{key:c,color:d.color}:d.bus?void 0:CarC_(c,d.id),!g&&!S)','g?{key:c,color:d.color}:d.bus||mo_?void 0:CarC_(c,d.id),!g&&!S)')
# 27. «Україна»: вивіски крамниць на перших поверхах, МАФи біля зупинок, жовто-блакитні прапорці на ліхтарях, білборди; вигадані емблеми на авто
UAJS=r"""var UaT_=null;function UaTx_(){if(UaT_)return UaT_;let v=document.createElement("canvas");v.width=512,v.height=1024;let x=v.getContext("2d");
let S=[["ПРОДУКТИ","#1f6f3a","#fff"],["АПТЕКА","#ffffff","#1a8a3c"],["КАВʼЯРНЯ «РАНОК»","#3b2618","#f3d9a4"],["ХЛІБНА ХАТА","#c98a2b","#fff"],["КВІТИ","#d43f7a","#fff"],["ОВОЧІ · ФРУКТИ","#2f8f2f","#ffe14d"],["ПЕРУКАРНЯ","#1d3557","#fff"],["ВАРЕНИЧНА «КАЛИНА»","#b3121b","#fff"],["КНИГАРНЯ","#2b4c7e","#f5e6c8"],["ЗООТОВАРИ","#ff8c1a","#222"],["РЕМОНТ ВЗУТТЯ","#555","#fff"],["ПЕКАРНЯ «КОЛОСОК»","#e9c46a","#5a3a12"],["ГОСПОДАРЧІ ТОВАРИ","#264653","#fff"],["МОЛОКО · СИР","#4a90d9","#fff"],["ШИНОМОНТАЖ","#222","#ffd400"],["СМАКОЛИК","#7b2d8b","#fff"]];
S.forEach((q,i)=>{let y=i*48;x.fillStyle=q[1],x.fillRect(0,y,512,48),x.fillStyle=q[2],x.font="bold 30px Arial",x.textAlign="center",x.textBaseline="middle",x.fillText(q[0],256,y+25),x.fillStyle="rgba(0,0,0,.25)",x.fillRect(0,y+44,512,4)});
let K=[["КАВА","#6b3e26"],["ПРЕСА","#1d4e89"],["ШАУРМА","#c1121f"],["КВІТИ","#d43f7a"]];K.forEach((q,i)=>{let y=768+i*24;x.fillStyle=q[1],x.fillRect(0,y,256,24),x.fillStyle="#fff",x.font="bold 18px Arial",x.textAlign="center",x.textBaseline="middle",x.fillText(q[0],128,y+13)});
x.fillStyle="#0057b7",x.fillRect(256,768,256,32),x.fillStyle="#ffd700",x.fillRect(256,800,256,32);
let B=["КУПУЙ УКРАЇНСЬКЕ","ПРИСТЕБНИСЬ — ЖИТТЯ ДОРОЖЧЕ","ТРИМАЙ ДИСТАНЦІЮ"];B.forEach((t,i)=>{let y=864+i*53;x.fillStyle=i===0?"#fdf6e3":i===1?"#0057b7":"#ffd700",x.fillRect(0,y,512,53);if(i===0){for(let k=0;k<512;k+=16){x.fillStyle=k%32?"#b3121b":"#111",x.fillRect(k,y,8,8),x.fillRect(k+8,y+8,8,8),x.fillRect(k,y+45,8,8),x.fillRect(k+8,y+37,8,8)}}x.fillStyle=i===1?"#fff":"#1a1a1a",x.font="bold 28px Arial",x.textAlign="center",x.textBaseline="middle",x.fillText(t,256,y+27)});
let T=new i3(v);T.anisotropy=4;return UaT_={map:T,mat:new Ie({map:T,roughness:.6,side:2})}}
function UaQ_(arr,w,h,x,y,z,th,u0,v0,u1,v1){let q=new y2(w,h);q.rotateY(th),q.translate(x,y,z);let uv=q.attributes.uv;for(let j=0;j<uv.count;j++)uv.setXY(j,(u0+(u1-u0)*uv.getX(j))/512,1-(v1-(v1-v0)*uv.getY(j))/1024);arr.push(q)}
"""
rep('var WetU_={value:0}',UAJS+'var WetU_={value:0}')
UASCENE=r"""{let UA_=[],uaY=0;UaTx_();
for(let X of h.edgeList){if(!X1(X))continue;let J=X.n*X.W;
for(let sd of[1,-1]){let o0=sd>0?J+Cn+.3:-(Cn+.3);
for(let s_=20+c()*30;s_<X.length-15;s_+=38+c()*30){let k_=0;for(let k=1;k<42;k+=.5){let p=h.pose(X,s_,o0+sd*k);if(T(p.x,p.z,0)){k_=k;break}}if(k_<2.5)continue;
let p=h.pose(X,s_,o0+sd*(k_-.62)),th=Math.atan2(-sd*Math.cos(p.a),-sd*Math.sin(p.a)),i=Math.floor(c()*16);UaQ_(UA_,4.6,.62,p.x,3.3,p.z,th,0,i*48,512,i*48+44)}
for(let s_=60+c()*90;s_<X.length-30;s_+=220+c()*160){let p=h.pose(X,s_,o0+sd*7);if(q(p.x,p.z,4,X)||T(p.x,p.z,3)||t1(p.x,p.z,8)||BayHit_(p.x,p.z))continue;let th=Math.atan2(-sd*Math.cos(p.a),-sd*Math.sin(p.a)),fx=Math.sin(p.a),fz=-Math.cos(p.a);
for(let e_ of[-2.2,2.2])P.addGeometry(We,ce(p.x+fx*e_,1.6,p.z+fz*e_,-p.a,.18,3.2,.18),Z1.pole);P.addGeometry(We,ce(p.x+Math.cos(p.a)*sd*.05,4.4,p.z+Math.sin(p.a)*sd*.05,th,6.2,3.1,.2),Z1.pole);let i=uaY++%3;UaQ_(UA_,6,2.9,p.x-Math.cos(p.a)*sd*.14,4.4,p.z-Math.sin(p.a)*sd*.14,th,0,864+i*53,512,864+i*53+53)}}}
for(let X of f.busStops){let e1=h.edge(X.edge),n1=e1.ref.project(X.x,X.z),J=e1.n*e1.W;if(n1.d<J/2||c()<.35)continue;let p=h.pose(e1,n1.s+9,J+Cn+1.5);if(q(p.x,p.z,1.3,e1)||T(p.x,p.z,1))continue;let th=Math.atan2(-Math.cos(p.a),-Math.sin(p.a)),col=[13421772,14540253,15132390,12111044][uaY%4];
P.addGeometry(We,ce(p.x,1.3,p.z,th,2.6,2.6,2.2),F1.color(col)),P.addGeometry(We,ce(p.x,2.68,p.z,th,2.9,.16,2.5),F1.color(3355443));let i=uaY++%4;UaQ_(UA_,2.5,.42,p.x-Math.cos(p.a)*1.12,2.35,p.z-Math.sin(p.a)*1.12,th,0,768+i*24,256,768+i*24+22);UaQ_(UA_,1.6,1,p.x-Math.cos(p.a)*1.11,1.25,p.z-Math.sin(p.a)*1.11,th,0,673,4,677)}
{let Y=0;for(let X of h.edgeList){if(!X1(X))continue;let e1=X.n*X.W+Cn-.5;for(let n1=14+Y%5*3;n1<X.length-8;n1+=34,Y++){let J=X.ref.pose(n1),j=J.x+Math.cos(J.a)*e1,h1=J.z+Math.sin(J.a)*e1;if(q(j,h1,.8,X)||T(j,h1,0)||t1(j,h1,8)||BayHit_(j,h1))continue;if(Y%4!==2)continue;let th=Math.atan2(Math.sin(J.a),-Math.cos(J.a)),bx=-Math.cos(J.a)*.5,bz=-Math.sin(J.a)*.5;UaQ_(UA_,.9,.6,j+bx,5.5,h1+bz,th,256,768,512,832)}}}let G=UA_.length?I5(UA_,!1):null;if(G){let m=new J1(G,UaT_.mat);m.receiveShadow=!0,g.add(m)}}"""
rep('let re=[];{let Y=0;for(let X of h.edgeList){if(!X1(X))continue;',UASCENE+'let re=[];{let Y=0;for(let X of h.edgeList){if(!X1(X))continue;')
# прапорці на кожному 4-му ліхтарі (площина вздовж напрямку руху — видно з дороги)
# 28. графіка: ранок (світанок), туман з мрякою й приземним серпанком, люки/тріщини/зливоприймачі/сліди шин, пори року (налаштування), кучугури в снігопад, розклад і реклама на зупинках, пасажири сідають в автобус, табло відліку на світлофорах, відбиття в калюжах (висока якість, дощ)
SEAJS=r"""var SeaK_="trainer.season",SeaP_="auto";try{let v=localStorage.getItem(SeaK_);v&&(SeaP_=v)}catch{}
function SeaV_(){if(SeaP_!=="auto")return SeaP_;let m=new Date().getMonth();return m>=8&&m<=10?"autumn":m===11||m<=1?"winter":"summer"}
setTimeout(()=>{let b=document.getElementById("seas");SeaL_(),b&&b.addEventListener("click",()=>{let L=["auto","summer","autumn","winter"];SeaP_=L[(L.indexOf(SeaP_)+1)%L.length];try{localStorage.setItem(SeaK_,SeaP_)}catch{}SeaL_(),location.reload()})},0);function SeaL_(){let b=document.getElementById("seas");b&&(b.textContent="Пора року: "+{auto:"Авто",summer:"Літо",autumn:"Осінь",winter:"Зима"}[SeaP_])}
var SeaB_=!1,SeaO_=new T1().makeScale(0,0,0);function SeaC_(r){let a=r(),b=r(),v=SeaV_();SeaB_=v==="winter"&&a>.4;return v==="winter"&&!SeaB_?new b1().setHSL(.36,.4,.17+b*.05):v==="autumn"?new b1().setHSL(.05+a*.09,.72,.4+b*.1):v==="winter"?new b1().setHSL(.07,.1,.3+b*.06):new b1().setHSL(.3+a*.05,.45,.38+b*.08)}
var SnowG_=null,MistM_=null,RfRT_=null,RfC_=null,RfM_={value:new T1},RfT_={value:null},RfOn_={value:0},RfD_=null;
function MistMk_(){let v=document.createElement("canvas");v.width=v.height=256;let x=v.getContext("2d");for(let i=0;i<160;i++){let px=Math.random()*256,py=Math.random()*256,r=20+Math.random()*50,g=x.createRadialGradient(px,py,0,px,py,r);g.addColorStop(0,"rgba(255,255,255,.22)"),g.addColorStop(1,"rgba(255,255,255,0)"),x.fillStyle=g,x.fillRect(px-r,py-r,2*r,2*r)}let t=new i3(v);t.wrapS=t.wrapT=1e3,t.repeat.set(6,6);let m=new J1(new y2(420,420),new be({map:t,color:15791359,transparent:!0,opacity:.55,depthWrite:!1}));m.rotation.x=-Math.PI/2,m.renderOrder=4,m.visible=!1,ge.add(m);return m}
function RfU_(){let mist=n2==="fog"||X2==="morning";MistM_||(MistM_=MistMk_());MistM_.visible=mist&&w2!=="low";MistM_.visible&&(MistM_.position.set(fe.position.x,.7,fe.position.z),MistM_.material.map.offset.x=performance.now()*6e-6);
let on=WetU_.value>.9&&w2==="high";RfOn_.value=on?1:0;if(!on)return;let W=Math.max(64,Math.floor(_3.width/3)),H=Math.max(64,Math.floor(_3.height/3));RfRT_?(RfRT_.width!==W||RfRT_.height!==H)&&RfRT_.setSize(W,H):(RfRT_=new r2(W,H));RfD_||(RfD_=new i3(document.createElement("canvas")));RfC_||(RfC_=fe.clone());
RfC_.copy(fe);let d=new K;fe.getWorldDirection(d);let P=fe.position.clone(),T_=P.clone().add(d.multiplyScalar(10));P.y=-P.y,T_.y=-T_.y,RfC_.position.copy(P),RfC_.up.set(0,-1,0),RfC_.lookAt(T_),RfC_.updateMatrixWorld(),RfC_.projectionMatrix.copy(fe.projectionMatrix);
RfM_.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(RfC_.projectionMatrix).multiply(RfC_.matrixWorldInverse);RfT_.value=RfD_;let au=L2.shadowMap.autoUpdate;L2.shadowMap.autoUpdate=!1,MistM_&&(MistM_.visible=!1);L2.setRenderTarget(RfRT_),L2.render(ge,RfC_),L2.setRenderTarget(null),L2.shadowMap.autoUpdate=au,MistM_&&(MistM_.visible=mist&&w2!=="low");RfT_.value=RfRT_.texture}
var CdA_=[];function CdMk_(k,G_,g){let cv=document.createElement("canvas");cv.width=64,cv.height=40;let t=new i3(cv),m=new J1(new y2(.56,.35),new be({map:t,toneMapped:!1,side:2}));let dx=-Math.sin(k.a),dz=Math.cos(k.a);m.position.set(k.x+dx*.17,3.9-.95,k.z+dz*.17),m.rotation.y=-k.a,m.visible=!1,g.add(m),G_.cd={m,cv,t,x:k.x,z:k.z,last:""},CdA_.push(G_.cd),window.__cdA=CdA_}
function CdU_(G,Z,Y){if(!Z.net||!Z.net.light)return;let tq=Math.floor(Z.t*4);for(let e of G){let c=e.cd;if(!c)continue;let near=(c.x-Y.x)**2+(c.z-Y.z)**2<4900;if(!near){c.m.visible&&(c.m.visible=!1);continue}if(c.tq===tq)continue;c.tq=tq;let s=Z.light(e.ctrl,e.group),s0=Z.net.light(e.ctrl,e.group,Z.t,Z.cfg.signals),gr=x=>x==="green"||x==="greenBlink"?"g":x==="red"||x==="redYellow"?"r":"y";
if(s!==s0||gr(s)==="y"){c.m.visible=!1;continue}let G0=gr(s),rem=0;for(let d=.25;d<99;d+=.25)if(gr(Z.net.light(e.ctrl,e.group,Z.t+d,Z.cfg.signals))!==G0){rem=d;break}if(!rem){c.m.visible=!1;continue}
let lab=G0+Math.ceil(rem);c.m.visible=!0;if(lab===c.last)continue;c.last=lab;let x=c.cv.getContext("2d");x.fillStyle="#0b0b0b",x.fillRect(0,0,64,40),x.fillStyle=G0==="g"?"#3dff6a":"#ff3b30",x.font="bold 30px monospace",x.textAlign="center",x.textBaseline="middle",x.fillText(String(Math.ceil(rem)).padStart(2,"0"),32,22),c.t.needsUpdate=!0}}
"""
rep('var WetU_={value:0}',SEAJS+'var WetU_={value:0}')
# ранок
rep('if(r==="day"||r==="evening"||r==="night")return r;try{let e=localStorage.getItem(hl);if(e==="day"||e==="evening"||e==="night")return e}','if(r==="day"||r==="evening"||r==="night"||r==="morning")return r;try{let e=localStorage.getItem(hl);if(e==="day"||e==="evening"||e==="night"||e==="morning")return e}')
rep('ai=["day","evening","night"],dl={day:','ai=["day","evening","night","morning"],dl={morning:"%s",day:'%esc("Ранок"))
rep('fe.far=Math.min(fe.far,260)}','fe.far=Math.min(fe.far,260);if(X2==="morning"){let mb=new b1(15909046).lerp(ge.background instanceof b1?ge.background:Pi,n2==="clear"?0:.4);ge.background=mb,ge.fog=new q3(mb,10,Math.min(ge.fog&&ge.fog.far||160,150)),ge.environmentIntensity=.45,u2.color.set(16762010),u2.intensity=1.5,P3.set(-70,14,-35),s4.color.set(16767184),s4.groundColor.set(6969936),s4.intensity=1,t0.value=.15,s9.visible=!1,o2&&(o2.night=!1),p2&&p2.setNight(!1)}}')
rep('b0.configure(w2!=="low"&&n2==="clear",X2,','b0.configure(w2!=="low"&&n2==="clear",X2==="morning"?"evening":X2,')
# туман: мряка (рідкий дощ) + вологий асфальт
rep('w0.set(n2,w2==="low")','w0.set(n2==="fog"?"rain":n2,w2==="low"||n2==="fog")')
rep('function rS(){WetU_.value=n2==="rain"?1:0,','function rS(){WetU_.value=n2==="rain"?1:n2==="fog"?.45:0,SnowG_&&(SnowG_.visible=n2==="snow"||SeaV_()==="winter"&&n2!=="rain"),')
rep('B2&&w2==="high"?B2.render():L2.render(ge,fe)','RfU_(),B2&&w2==="high"?B2.render():L2.render(ge,fe)')
# відбиття в калюжах — у шейдері асфальту
rep('sh.uniforms.uWet=WetU_,','sh.uniforms.uWet=WetU_,sh.uniforms.tRf=RfT_,sh.uniforms.mRf=RfM_,sh.uniforms.uRf=RfOn_,')
rep('sh.fragmentShader="varying vec3 vWp_;uniform float uWet;','sh.fragmentShader="varying vec3 vWp_;uniform sampler2D tRf;uniform mat4 mRf;uniform float uRf;uniform float uWet;')
rep('diffuseColor.rgb*=mix(1.,mix(.6,.42,pd),uWet);"','diffuseColor.rgb*=mix(1.,mix(.6,.42,pd),uWet);if(uRf>.5){vec4 rp=mRf*vec4(vWp_.x,0.,vWp_.z,1.);vec3 rc=texture2DProj(tRf,rp).rgb;float fr=pd*uWet*.55;diffuseColor.rgb=mix(diffuseColor.rgb,rc*.85,fr);}vec2 mc=floor(p/17.);if(hs_(mc+9.1)>.72){vec2 mo=(mc+.5+(vec2(hs_(mc+2.),hs_(mc+4.))-.5)*.6)*17.;float r=length(p-mo);if(r<.36)diffuseColor.rgb*=r>.31?.42:.6+.12*step(.5,fract((p.x-mo.x)*5.));}float cr=vn_(p*.5)+vn_(p*1.7)*.3;diffuseColor.rgb*=1.-.35*smoothstep(.025,0.,abs(cr-.7))*step(.58,vn_(p*.03+3.));"')
# пори року: колір крон
rep('let n1=new b1().setHSL(.3+c()*.05,.45,.38+c()*.08);','let n1=SeaC_(c);SeaB_&&Z.setMatrixAt(e1,X.b?SeaO_:ce(X.x,X.y0+1.9*X.s,X.z,0,.2*X.s,3.8*X.s,.2*X.s));')
rep('Y.setColorAt(j,J?n1.clone().offsetHSL(0,0,.03*J):n1)','Y.setColorAt(j,J?n1.clone().offsetHSL(0,0,.03*J):n1),SeaB_&&Y.setMatrixAt(j,SeaO_)')
# сцена: кучугури, зливоприймачі, сліди шин; розклад і реклама на зупинках
SCN=r"""{let sb=new F1,nb=0;for(let X of h.edgeList){if(!X1(X))continue;let J=X.n*X.W;for(let s_=3;s_<X.length-3;s_+=5){let p=h.pose(X,s_,J-.28),p2_=h.pose(X,s_+4.6,J-.28);if(q(p.x,p.z,.2,X)||q(p2_.x,p2_.z,.2,X))continue;let L_=Math.hypot(p2_.x-p.x,p2_.z-p.z),mx=(p.x+p2_.x)/2,mz=(p.z+p2_.z)/2,an=Math.atan2(p2_.x-p.x,p2_.z-p.z);sb.addGeometry(We,ce(mx,.06,mz,an,.62,.16+.06*Math.sin(s_),L_),F1.color(15724527)),nb++}
for(let s_=25+c()*20;s_<X.length-10;s_+=45+c()*25){let A_=h.pose(X,s_,J-.62),B_=h.pose(X,s_+.9,J-.62),C_=h.pose(X,s_+.9,J-.15),D_=h.pose(X,s_,J-.15);q(A_.x,A_.z,.3,X)||R.quadUp({x:A_.x,z:A_.z},{x:B_.x,z:B_.z},{x:C_.x,z:C_.z},{x:D_.x,z:D_.z},_e+3e-3,F1.color(2236962))}
for(let F of X.features||[]){if(F.stop==null||F.stop<18||F.kind!=="signal")continue;for(let l=0;l<X.n;l++){let dc=(l+.5)*X.W;for(let o of[-.78,.78]){let A_=h.pose(X,F.stop-9,dc+o-.09),B_=h.pose(X,F.stop-1,dc+o-.09),C_=h.pose(X,F.stop-1,dc+o+.09),D_=h.pose(X,F.stop-9,dc+o+.09);R.quadUp({x:A_.x,z:A_.z},{x:B_.x,z:B_.z},{x:C_.x,z:C_.z},{x:D_.x,z:D_.z},_e+2e-3,F1.color(5592410))}}}}
if(nb){SnowG_=new J1(sb.build(),new De({vertexColors:!0})),SnowG_.receiveShadow=!0,SnowG_.visible=n2==="snow"||SeaV_()==="winter"&&n2!=="rain",g.add(SnowG_)}}"""
rep('let re=[];{let Y=0;for(let X of h.edgeList){if(!X1(X))continue;',SCN+'let re=[];{let Y=0;for(let X of h.edgeList){if(!X1(X))continue;')
rep('for(let X of f.busStops){let e1=h.edge(X.edge),n1=e1.ref.project(X.x,X.z),J=e1.n*e1.W;if(n1.d<J/2||c()<.35)continue;',
 'for(let X of f.busStops){let e1=h.edge(X.edge),n1=e1.ref.project(X.x,X.z),J=e1.n*e1.W;if(n1.d>J/2){let h1=BayN_[X.name]&&/mrii_n/.test(e1.id)?J+4.1:Math.min(J+2.6,Math.max(n1.d,J+1.9)),a0=h.pose(e1,n1.s-1.62,h1+.1),a1=h.pose(e1,n1.s,h1+.1),th=Math.atan2(a0.x-a1.x,a0.z-a1.z);UaQ_(UA_,1.5,1.9,a0.x,Qe+1.3,a0.z,th,0,864,170,917);let b0_=h.pose(e1,n1.s+.9,h1+.9),tb=Math.atan2(-Math.cos(b0_.a),-Math.sin(b0_.a));UaQ_(UA_,.5,.7,b0_.x,Qe+1.5,b0_.z,tb,256,832,352,864)}if(n1.d<J/2||c()<.35)continue;')
# розклад у текстурі
rep('x.fillStyle="#0057b7",x.fillRect(256,768,256,32),x.fillStyle="#ffd700",x.fillRect(256,800,256,32);','x.fillStyle="#0057b7",x.fillRect(256,768,256,32),x.fillStyle="#ffd700",x.fillRect(256,800,256,32),x.fillStyle="#f5f5f5",x.fillRect(256,832,96,32),x.fillStyle="#1d4e89",x.fillRect(256,832,96,7),x.fillStyle="#555";for(let k=0;k<4;k++)x.fillRect(262,843+k*5,60+((k*37)%25),2);')
# табло відліку — для ~половини світлофорів (за контролером)
rep('G.push({idx:e1,ped:Z,ctrl:k.ctrl,group:k.group,crossing:k.crossing,state:""})','G.push({idx:e1,ped:Z,ctrl:k.ctrl,group:k.group,crossing:k.crossing,state:""}),!Z&&String(k.ctrl).split("").reduce((a,b)=>a+b.charCodeAt(0),0)%2===0&&CdMk_(k,G[G.length-1],g)')
rep('let Z=k,Y=Z.player;','let Z=k,Y=Z.player;CdU_(G,Z,Y);')
# 29. машина учня: лобове й заднє скло (похилі ділянки даху), склоочисники, антена «плавник»; у салоні — скло з легкими відблисками й склоочисники під ним
rep('if(M===7||M===8){let T=h[L],U=h[L+1];return T.yr-T.ys+U.yr-U.ys>.3?Ug:P4}return P4}',
 'if(M===7||M===8){let T=h[L],U=h[L+1];return T.yr-T.ys+U.yr-U.ys>.3?Ug:P4}if(M>=10){let T=h[L],U=h[L+1],sl=Math.abs(U.yr-T.yr)/Math.max(.001,Math.abs(U.z-T.z));if(sl>.3&&Math.min(T.yr-T.ys,U.yr-U.ys)>.07)return Ug}return P4}')
rep('let P=[new J2({color:e.paint',
 '{let zw=-e.len;for(;zw<0&&R(zw).yr-R(zw).ys<.07;zw+=.02);let Q=R(zw);for(let x of[-.3,.32])c[Be].mesh(m,p(x,Q.yr+.012,zw+.04,.62,.014,.03,0,x<0?.1:.07,0)),c[Be].mesh(m,p(x+.29,Q.yr+.008,zw+.01,.03,.02,.07));let zr=e.len;for(;zr>0&&R(zr).yr-R(zr).ys<.07;zr-=.02);c[Be].mesh(m,p(0,R(zr).yr+.01,zr-.06,.4,.014,.025));let za=e.len*.47,Ra=R(za);c[Be].mesh(m,p(0,Ra.yr+.045,za,.06,.07,.17,.35))}let P=[new J2({color:e.paint')
rep('p(1.7,.06,.08,0,1.5,-.34,d),p(1.76,.03,1.9,0,1.52,.1,l);',
 'p(1.7,.06,.08,0,1.5,-.34,d),p(1.76,.03,1.9,0,1.52,.1,l);{let cv=document.createElement("canvas");cv.width=cv.height=128;let x=cv.getContext("2d"),gr=x.createLinearGradient(0,0,0,128);gr.addColorStop(0,"rgba(30,40,55,.28)"),gr.addColorStop(.25,"rgba(200,215,235,.05)"),gr.addColorStop(.85,"rgba(200,215,235,.03)"),gr.addColorStop(1,"rgba(160,170,185,.22)"),x.fillStyle=gr,x.fillRect(0,0,128,128);x.globalCompositeOperation="lighter";for(let [a,w_] of[[30,10],[52,4],[88,14]]){let g2=x.createLinearGradient(a,0,a+w_,0);g2.addColorStop(0,"rgba(255,255,255,0)"),g2.addColorStop(.5,"rgba(255,255,255,.07)"),g2.addColorStop(1,"rgba(255,255,255,0)"),x.fillStyle=g2,x.save(),x.transform(1,0,-.35,1,30,0),x.fillRect(a,0,w_,128),x.restore()}let tx=new i3(cv);this.texs.push(tx);let mt=new be({map:tx,transparent:!0,depthWrite:!1,side:2});this.mats.push(mt);let G_=new y2(1,1),P_=G_.getAttribute("position");P_.setXYZ(0,-.68,1.49,-.35),P_.setXYZ(1,.68,1.49,-.35),P_.setXYZ(2,-.78,.865,-1.01),P_.setXYZ(3,.78,.865,-1.01),P_.needsUpdate=!0,G_.computeVertexNormals(),this.geos.push(G_);let W_=new J1(G_,mt);W_.renderOrder=5,W_.castShadow=!1,this.group.add(W_);for(let q_ of[-.3,.34])p(.6,.012,.02,q_,.885,-1,f,this.group,-.12,q_<0?.1:.06)}')
# 30. розмітка за ПДР (ДСТУ 2587): 1.5 — штрих:проміжок 1:3 (3 м / 9 м); 1.1/1.3/1.2 не перетинають пішохідний перехід 1.14.1; 1.3 — на дорогах з 4+ смугами (2+ у кожному напрямку), на 2-смугових — 1.1; 1.13 — трикутники вершиною до водія; 1.17 — жовтий зигзаг на зупинках маршрутного транспорту
rep('let JX=JX_(k),Z=JS_(k1(k),JX);','let JX=JX_(k).concat(k.features.filter(f_=>f_.kind==="crossing").map(f_=>[f_.zone[0]-.25,f_.zone[1]+.25])),Z=JS_(k1(k),JX);')
rep('n1+=9){','n1+=12){')
rep('r7(y,F,u,3,6,Ge,_e,Z1.mark)','r7(y,F,u,3,9,Ge,_e,Z1.mark)')
# маршрут 7: осьова 1.3 переривається на переходах і перехрестях (без штрихів поверх «зебри»)
rep('for(let[V,F]of E)for(let $=V;$+3<=F+.01;$+=6)o3(y,z.slice($,$+3),0,Ge,_e,Z1.mark);','')
rep('if(k.data.centreLine==="double")for(let g1 of[-1,1])x4(R,h1,-X+g1*X*.5,Ge,_e,Z1.mark);else x4(R,h1,-X,Ge,_e,Z1.mark)',
 'if(k.n>=2)for(let g1 of[-1,1])x4(R,h1,-X+g1*Math.max(X*.5,.16),Ge,_e,Z1.mark);else x4(R,h1,-X,Ge,_e,Z1.mark)')
rep('let X=Math.hypot(Y.x-Z.x,Y.z-Z.z),e1=(Y.x-Z.x)/X,n1=(Y.z-Z.z)/X;for(let J=0;J<X-.2;J+=.9){let j=Math.min(J+.5,X);Q1({x:Z.x+e1*J,z:Z.z+n1*J},{x:Z.x+e1*j,z:Z.z+n1*j},.4,_e,Z1.mark)}}',
 'let X=Math.hypot(Y.x-Z.x,Y.z-Z.z),e1=(Y.x-Z.x)/X,n1=(Y.z-Z.z)/X,eg_=h.edge(k.edge),pa_=eg_?h.pose(eg_,k.s,0).a:Math.atan2(n1,-e1),fx_=-Math.sin(pa_),fz_=Math.cos(pa_);for(let J=.15;J+.5<=X;J+=.85){let P_={x:Z.x+e1*(J+.25),z:Z.z+n1*(J+.25)},A_={x:P_.x+fx_*.6,z:P_.z+fz_*.6},dx=A_.x-P_.x,dz=A_.z-P_.z,L=Math.hypot(dx,dz)||1,j=-dz/L*.25,hh=dx/L*.25;R.quadUp({x:P_.x-j,z:P_.z-hh},{x:P_.x+j,z:P_.z+hh},{x:A_.x+j*.05,z:A_.z+hh*.05},{x:A_.x-j*.05,z:A_.z-hh*.05},_e,Z1.mark)}}'
 '{let yl_=F1.color(15909376);for(let X of f.busStops){let e1=h.edge(X.edge);if(!e1)continue;let pr=e1.ref.project(X.x,X.z),J=e1.n*e1.W;if(pr.d<J/2)continue;let bay=BayN_[X.name]&&/mrii_n/.test(e1.id),s0=bay?pr.s-11:pr.s-14,s1=bay?pr.s+11:pr.s+6,d0=bay?J+3.1-.15:J-.15,d1=bay?J+3.1-1:J-1,P=[];P.push([s0,d0]);for(let t=s0+.75,i=1;t<s1;t+=1.5,i++)P.push([t,i%2?d1:d0]);P.push([s1,d0]);for(let i=0;i<P.length-1;i++){let a=h.pose(e1,P[i][0],P[i][1]),b=h.pose(e1,P[i+1][0],P[i+1][1]);Q1({x:a.x,z:a.z},{x:b.x,z:b.z},.12,(bay?Qe+.008:_e+1e-3),yl_)}}}')
# 31. реалістичність: водії з характером (швидкість, дистанція, затримка на зелений; покажчик перед перестроюванням — не менше 3 миготінь, 2 с), пішоходи (з телефоном, що біжать на кінець зеленого), звук міста (гул, птахи, далекі сигнали, сигнал ззаду на зеленому, лежачий, сирена з напрямком), хитавиця камери (гальмування, поворот, лежачий; вимикається), сонце й фари засліплюють, ореоли ліхтарів у тумані, склоочисники в салоні, голуби, собаки, кур'єри на самокатах, відчинені двері припаркованих авто, ями на асфальті
RLJS=r"""function Pf_(c){return c.pf_||(c.pf_=.86+No(c.id*7+3)%1000/1000*.3)}
var SwK_="trainer.sway",SwOn_=!0;try{SwOn_=localStorage.getItem(SwK_)!=="0"}catch{}
setTimeout(()=>{let b=document.getElementById("sway"),L=()=>{b&&(b.textContent="Хитавиця: "+(SwOn_?"Увімк":"Вимк"))};L(),b&&b.addEventListener("click",()=>{SwOn_=!SwOn_;try{localStorage.setItem(SwK_,SwOn_?"1":"0")}catch{}L()})},0);
var SwS_={v:null,a:null,p:0,r:0,b:0,bv:0,ls:null,le:null};
function BmpC_(sm){let S=SwS_,e=sm.mode==="edge"?sm.edge:null,s=sm.s;if(e&&S.le===e&&e.data&&e.data.bumps)for(let q of e.data.bumps)for(let o of[1.3,-1.3]){let a=S.ls+o-q,b=s+o-q;if(a<0&&b>=0){let v=Math.abs(sm.player.v);S.bv+=Math.min(v,9)*.055;D2.ctx&&!D2.muted&&(D2.burst(.12,Math.min(.6,.15+v*.05),95,.8),D2.tone(52,.16,"sine",Math.min(.4,.1+v*.03)))}}S.le=e,S.ls=s}
function SwU_(dt,e){let sm=I1!=null?I1:E1;if(!sm||!sm.player||!(dt>0)||dt>.2)return;let S=SwS_,P=sm.player,v=P.v;if(S.v==null){S.v=v,S.a=e.a;return}let acc=Math.max(-12,Math.min(8,(v-S.v)/dt)),yr=r3(e.a-S.a)/dt;S.v=v,S.a=e.a;
let k=1-Math.exp(-dt*5);S.p+=(Math.max(-.035,Math.min(.025,acc*.0035))-S.p)*k,S.r+=(Math.max(-.03,Math.min(.03,yr*v*.0045))-S.r)*k;S.bv+=(-S.b*160-S.bv*11)*dt,S.b+=S.bv*dt;
if(!SwOn_||I1&&xi||Li||Ql)return;let ck=j2==="cockpit";fe.position.y+=S.b*(ck?1:.6)+Math.sin(performance.now()*.013)*.0015*Math.min(1,v/12);fe.rotateX(S.p*(ck?1:.5)+S.b*.25),fe.rotateZ(S.r*(ck?1:.4))}
function SnU_(A,e,on){let c=A.ctx;if(!c)return;let X=A.__x,t=c.currentTime;if(!X){X=A.__x={lt:t,amb:t+10,bird:t+4,stop:0,horn:0};let nz=A.noise(),f=c.createBiquadFilter();f.type="bandpass",f.frequency.value=600,f.Q.value=.35,X.city=c.createGain(),X.city.gain.value=0,nz.connect(f).connect(X.city).connect(A.master),nz.start(.37);
let o=c.createOscillator();o.type="sawtooth",o.frequency.value=950;let lf=c.createOscillator();lf.frequency.value=.3,X.lf=lf;let lg=c.createGain();lg.gain.value=320,lf.connect(lg).connect(o.frequency);let sf=c.createBiquadFilter();sf.type="lowpass",sf.frequency.value=2400,X.sf=sf,X.sir=c.createGain(),X.sir.gain.value=0,X.pan=c.createStereoPanner?c.createStereoPanner():null,o.connect(sf).connect(X.sir),X.pan?X.sir.connect(X.pan).connect(A.master):X.sir.connect(A.master),o.start(),lf.start()}
let dt=Math.min(.25,Math.max(0,t-X.lt));X.lt=t;let wet=A.wx==="rain";X.city.gain.setTargetAtTime(on?wet?.012:.028:0,t,.5);
if(on&&t>X.amb){X.amb=t+14+Math.random()*26;let f=380+Math.random()*120;A.tone(f,.28,"square",.018,0),A.tone(f*1.26,.28,"square",.014,0)}
if(on&&!wet&&A.wx!=="snow"&&(X2==="day"||X2==="morning")&&t>X.bird){X.bird=t+3+Math.random()*9;let b=2600+Math.random()*1500,n=2+Math.floor(Math.random()*4);for(let i=0;i<n;i++)A.tone(b,.07,"sine",.03,i*.11,b*1.25)}
let E=e.__em,sg=0,pn=0;if(on&&E&&E.list&&E.list.length){let P=e.player,dm=1/0,best=null;for(let q of E.list){let d=Math.hypot(q.x-P.x,q.z-P.z);d<dm&&(dm=d,best=q)}if(best&&dm<220){sg=.13*Math.pow(1-dm/220,1.4);let rx=Math.cos(P.a),rz=Math.sin(P.a);pn=Math.max(-1,Math.min(1,((best.x-P.x)*rx+(best.z-P.z)*rz)/Math.max(1,dm)));X.lf.frequency.setTargetAtTime(best.kind==="police"?3.2:.3,t,.1),X.sf.frequency.setTargetAtTime(best.kind==="fire"?1600:2400,t,.1)}}X.sir.gain.setTargetAtTime(sg,t,.15),X.pan&&X.pan.pan.setTargetAtTime(pn*.85,t,.1);
if(on&&e.mode==="edge"&&e.edge&&e.traffic&&Math.abs(e.player.v)<.3){let g=!1;for(let f of e.edge.features)if(f.kind==="signal"&&f.ctrl){let d=f.stop-e.s;if(d>-1&&d<30){g=e.light(f.ctrl,f.group)==="green";break}}let bh=g&&e.traffic.cars.some(q=>q.leadId===0&&q.v<.5&&Math.hypot(q.x-e.player.x,q.z-e.player.z)<14);X.stop=bh?X.stop+dt:0;X.stop>3.5&&t>X.horn&&(X.horn=t+7,A.tone(392,.16,"square",.06),A.tone(494,.16,"square",.05),A.tone(392,.35,"square",.06,.24),A.tone(494,.35,"square",.05,.24))}else X.stop=0}
var GlD_=null,GlV_=new K,GlF_=new K,GlN_=0;
function GlU_(){let ov=!I1&&!Li&&!Ql;if(!GlD_){GlD_=document.createElement("div"),GlD_.id="glare_",GlD_.style.cssText="position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:1;mix-blend-mode:screen",_3.insertAdjacentElement("afterend",GlD_)}if(++GlN_%2)return;let R=_3.getBoundingClientRect(),W=R.width,H=R.height,G=[],sm=E1,P=sm&&sm.player;if(!ov||!P||!W){GlD_.style.background="none";return}fe.getWorldDirection(GlF_);
let pr=(x,y,z)=>{GlV_.set(x,y,z).project(fe);return GlV_.z<1&&Math.abs(GlV_.x)<1.3&&Math.abs(GlV_.y)<1.3?[R.left+(GlV_.x+1)/2*W,R.top+(1-GlV_.y)/2*H]:null},ck=j2==="cockpit",veil=0;
if((X2==="morning"||X2==="evening")&&n2==="clear"){let L=Math.hypot(P3.x,P3.y,P3.z)||1,d=(GlF_.x*P3.x+GlF_.y*P3.y+GlF_.z*P3.z)/L;if(d>.6){let a=Math.pow((d-.6)/.4,2)*(ck?.85:.6),q=pr(fe.position.x+P3.x/L*400,fe.position.y+P3.y/L*400,fe.position.z+P3.z/L*400);q&&G.push("radial-gradient(circle at "+q[0]+"px "+q[1]+"px,rgba(255,244,214,"+a.toFixed(3)+") 0,rgba(255,214,150,"+(a*.35).toFixed(3)+") "+H*.12+"px,rgba(255,200,140,0) "+H*.55+"px)"),veil=Math.max(veil,a*(ck?.22:.12))}}
if(X2==="night"||X2==="evening"){let nt=X2==="night"?1:.55,n=0,cs=[];for(let c of sm.traffic.cars){if(c.kind!=="car")continue;let fx=Math.sin(c.a),fz=-Math.cos(c.a),hx=c.x+fx*c.len/2,hz=c.z+fz*c.len/2,dx=fe.position.x-hx,dz=fe.position.z-hz,dd=Math.hypot(dx,dz);if(dd<4||dd>75)continue;let fa=(fx*dx+fz*dz)/dd;fa>.75&&cs.push([dd,hx,hz,fa,fx,fz])}cs.sort((a,b)=>a[0]-b[0]);for(let[dd,hx,hz,fa,fx,fz]of cs.slice(0,5)){let a=nt*Math.pow((fa-.75)/.25,1.5)*Math.pow(1-dd/75,1.3)*.85;for(let sd of[-.62,.62]){let q=pr(hx+Math.cos(c_a(fx,fz))*sd,.68,hz+Math.sin(c_a(fx,fz))*sd);q&&G.push("radial-gradient(circle at "+q[0]+"px "+q[1]+"px,rgba(255,250,235,"+a.toFixed(3)+") 0,rgba(235,240,255,"+(a*.3).toFixed(3)+") "+(4+300/dd)+"px,rgba(235,240,255,0) "+(10+900/dd)+"px)")}veil=Math.max(veil,a*.18)}
if(n2!=="clear"&&p2&&p2.lampPts){let fg=n2==="fog"?1:.45,L=[];for(let[x,z]of p2.lampPts){let d=Math.hypot(x-fe.position.x,z-fe.position.z);d>3&&d<(n2==="fog"?70:100)&&L.push([d,x,z])}L.sort((a,b)=>a[0]-b[0]);for(let[d,x,z]of L.slice(0,10)){let q=pr(x,6.8,z);if(!q)continue;let a=nt*fg*.32*Math.min(1,1.4-d/90),r=Math.min(H*.18,(n2==="fog"?1400:700)/d);G.push("radial-gradient(circle at "+q[0]+"px "+q[1]+"px,rgba(255,226,170,"+a.toFixed(3)+") 0,rgba(255,215,150,"+(a*.4).toFixed(3)+") "+r*.35+"px,rgba(255,210,140,0) "+r+"px)")}}}
veil>.01&&G.push("linear-gradient(rgba(255,240,220,"+veil.toFixed(3)+"),rgba(255,240,220,"+veil.toFixed(3)+"))");GlD_.style.background=G.length?G.join(","):"none"}
function c_a(fx,fz){return Math.atan2(fz,fx)+Math.PI/2}
var PgM_=null,PgL_=null,PgT_=new T1,PgQ_=new T1;
function PgU_(){let sm=I1!=null?I1:E1;if(!sm||!sm.net||!sm.net.data||!sm.net.data.busStops||w2==="low"){PgM_&&(PgM_.visible=!1);return}let st=sm.net.data.busStops;if(!PgM_){let g=new Ce(.13,.11,.24);g.translate(0,.09,0),PgM_=new k2(g,new De({color:7895160,flatShading:!0}),st.length*6),PgM_.frustumCulled=!1,PgM_.castShadow=!1,ge.add(PgM_),PgL_=[];for(let q of st)for(let i=0;i<6;i++){let rx=Math.cos(q.a),rz=Math.sin(q.a),al=(Math.random()-.5)*7,ou=2.6+Math.random()*1.4;PgL_.push({x:q.x+rx*ou+Math.sin(q.a)*al+(Math.random()-.5)*.5,z:q.z+rz*ou-Math.cos(q.a)*al,yaw:Math.random()*6.3,fly:-1,on:No(st.indexOf(q)+11)%3!==0,vx:0,vz:0})}}
PgM_.visible=n2!=="rain"&&n2!=="snow";let P=sm.player,t=performance.now()/1e3,dt=Math.min(.1,t-(PgU_.t||t));PgU_.t=t;PgL_.forEach((b,i)=>{let d=Math.hypot(b.x-P.x,b.z-P.z);if(!b.on||d>90){b.fly>=0&&d>45&&(b.fly=-1,b.y=0);PgM_.setMatrixAt(i,PgQ_.makeScale(0,0,0));return}if(b.fly<0&&d<13&&Math.abs(P.v)>.5){b.fly=0;let ux=(b.x-P.x)/d,uz=(b.z-P.z)/d;b.vx=ux*3+(Math.random()-.5)*2,b.vz=uz*3+(Math.random()-.5)*2,b.yaw=Math.atan2(b.vx,-b.vz)}let y=0,sx=1;if(b.fly>=0){b.fly+=dt,b.x+=b.vx*dt,b.z+=b.vz*dt,y=b.fly*2.6,sx=1.6+Math.sin(t*38+i)*.8;if(b.fly>6){PgM_.setMatrixAt(i,PgQ_.makeScale(0,0,0));return}}else y=Math.max(0,Math.sin(t*2.3+i*1.7)-.95)*1.4,b.yaw+=Math.sin(t*.7+i)*.01;PgT_.makeRotationY(-b.yaw).setPosition(b.x,y,b.z),PgQ_.makeScale(sx,1,1),PgT_.multiply(PgQ_),PgM_.setMatrixAt(i,PgT_)}),PgM_.instanceMatrix.needsUpdate=!0}
function CkW_(){let w=window.__ckw;if(!w||!w.length)return;let on=n2==="rain"||n2==="snow"||n2==="fog",t=performance.now()/1e3,sp=n2==="rain"?1.25:.55,ph=on?(t*sp)%(n2==="fog"?3:1.6):9,a=ph<1?Math.sin(ph*Math.PI)*1.35:0;for(let m of w)m.rotation.z=m.userData.b+a}
function DoorA_(h,d){if(No(d.id+5)%5!==2)return;let b=new J1(new Ce(.06,.82,1),new De({color:3487029}));b.geometry.translate(0,.62,-.5);let hg=new ve;hg.position.set(-.9,0,-.45),hg.rotation.y=-.75,hg.add(b),h.group.add(hg),jn&&(window.__doors=window.__doors||[]).push([hg,h,d])}
function RlU_(){GlU_(),PgU_(),CkW_()}
"""
rep('function AsW_(u){',RLJS+'function AsW_(u){')
rep('RfU_(),B2&&w2==="high"?','RfU_(),RlU_(),B2&&w2==="high"?')
# водії: власна швидкість і дистанція, затримка рушання на зелений, частина перестроюється різко (короткий покажчик)
rep('x=p.kind==="lane"&&!P?c.v0:Math.min(c.v0,this.cfg.traffic.ringV)','x=p.kind==="lane"&&!P?c.v0*Pf_(c):Math.min(c.v0,this.cfg.traffic.ringV)')
rep('c.v*Vn.T/Math.sqrt(w)','c.v*Vn.T/Pf_(c)/Math.sqrt(w)')
rep('c.acc=c.v<=0&&L<0?0:L','(c.v<.3&&L>.2?(c.rd_==null&&(c.rd_=this.t+.3+No(c.id+17)%100/100*1.3/Pf_(c)),this.t<c.rd_&&(L=0)):c.v>1.5&&(c.rd_=null)),c.acc=c.v<=0&&L<0?0:L')
# пішоходи: з телефоном ідуть повільніше; на кінці зеленого хтось перебігає; частіше переходять не по переходу
rep('this.placeOnLine(d),this.list.push(d)}}spawnJaywalker(e,t,n){','No(d.id)%5===1&&e.kind!=="signal"&&(d.v*=.75),this.placeOnLine(d),this.list.push(d)}}spawnJaywalker(e,t,n){')
rep('this.lastWalk.set(a.id,o)}else{','!o&&this.lastWalk.get(a.id)&&this.rng.next()<.3&&(this.spawn(a,1,0),(q_=>{q_.v=3.1,q_.run_=1})(this.list[this.list.length-1])),this.lastWalk.set(a.id,o)}else{')
rep('if(l.kind==="signal"&&this.net.pedLight(l,e,this.cfg.signals)!=="walk")continue','if(l.kind==="signal"&&!a.run_&&this.net.pedLight(l,e,this.cfg.signals)!=="walk")continue')
rep('jaywalkChance:.5','jaywalkChance:.7')
# кур'єри на самокатах серед пішоходів на тротуарі
rep(',done:!1,u:0,lat:0,line:null};this.list.push(S),this.walkers.set(S.id',',done:!1,u:0,lat:0,line:null};No(S.id)%9===4&&(S.v=S.speed=3.4),this.list.push(S),this.walkers.set(S.id')
# рендер пішоходів: телефон у руці, собака поруч, самокат
rep('this.armR=t(i),this.all=[this.torso,this.head,this.pack,this.legL,this.legR,this.armL,this.armR]}',
 'this.armR=t(i),this.all=[this.torso,this.head,this.pack,this.legL,this.legR,this.armL,this.armR];{let g1=new Ce(.07,.13,.02),g2=new Ce(.2,.22,.56);g2.translate(0,.42,0);let g3=new Ce(.15,.16,.22);g3.translate(0,.56,-.34);let g6=new Ce(.12,.33,.42);g6.translate(0,.16,0);let g4=new Ce(.15,.04,.78);g4.translate(0,.09,0);let g5=new Ce(.04,1.05,.04);g5.translate(0,.6,-.36);this.ph_=t(g1),this.dg_=t(g2),this.dh_=t(g3),this.sd_=t(g4),this.ss_=t(g5),this.dl_=t(g6),this.all.push(this.ph_,this.dg_,this.dh_,this.sd_,this.ss_,this.dl_)}}')
rep('if(P(this.legL,-.1,.85,m),P(this.legR,.1,.85,-m),P(this.armL,-.26,1.5,-m*.8),P(this.armR,.26,1.5,m*.8),this.slot[o]!==h.id){',
 'let cu_=h.kind==="sidewalk"&&c%9===4,ph_=!cu_&&c%5===1,dg_=h.kind==="sidewalk"&&!cu_&&c%6===3;cu_&&(m=0,this.base.elements[13]+=.12,this.torso.setMatrixAt(o,this.base),this.head.setMatrixAt(o,this.base),R&&this.pack.setMatrixAt(o,this.base));'
 'this.ph_.setMatrixAt(o,ph_?this.m.multiplyMatrices(this.base,this.loc.makeRotationX(-.5).setPosition(.2,1.13,-.47)):SeaO_);'
 'this.dg_.setMatrixAt(o,dg_?this.m.multiplyMatrices(this.base,this.loc.makeTranslation(.55,-y,-.35)):SeaO_),this.dh_.setMatrixAt(o,dg_?this.m.multiplyMatrices(this.base,this.loc.makeTranslation(.55,-y,-.35)):SeaO_),this.dl_.setMatrixAt(o,dg_?this.m.multiplyMatrices(this.base,this.loc.makeTranslation(.55,-y,-.35)):SeaO_);'
 'this.sd_.setMatrixAt(o,cu_?this.m.multiplyMatrices(this.base,this.loc.makeTranslation(0,-.12,0)):SeaO_),this.ss_.setMatrixAt(o,cu_?this.m.multiplyMatrices(this.base,this.loc.makeTranslation(0,-.12,0)):SeaO_);'
 'if(P(this.legL,-.1,.85,m),P(this.legR,.1,.85,-m),P(this.armL,-.26,1.5,cu_?.9:-m*.8),P(this.armR,.26,1.5,ph_?.9:cu_?.9:m*.8),this.slot[o]!==h.id){this.ph_.setColorAt(o,this.col.setHex(1315860)),this.dg_.setColorAt(o,this.col.setHex(Pt([9136404,3815994,13804131,6045486],c>>>7))),this.dh_.setColorAt(o,this.col),this.dl_.setColorAt(o,this.col),this.sd_.setColorAt(o,this.col.setHex(2763306)),this.ss_.setColorAt(o,this.col);')
rep('let x=Pt(Lv,c>>>3);this.torso.setColorAt(o,this.col.setHex(x))','let x=h.kind==="sidewalk"&&c%9===4?Pt([16763904,2924343,16748800],c>>>4):Pt(Lv,c>>>3);this.torso.setColorAt(o,this.col.setHex(x))')
# відчинені двері в частини припаркованих авто (з боку дороги)
rep('this.cars.set(d.id,h),this.group.add(h.group)}','this.cars.set(d.id,h),this.group.add(h.group),g&&DoorA_(h,d)}')
# хитавиця камери + удар на лежачому
rep('fe.position.x+=u,fe.position.y+=c*.8,fe.position.z+=u*.5}}','fe.position.x+=u,fe.position.y+=c*.8,fe.position.z+=u*.5}}SwU_(r,e);')
rep('this.lastSig=e.player.sig}silence(){','this.lastSig=e.player.sig,e.mode!==void 0&&BmpC_(e),SnU_(this,e,n)}silence(){')
rep('for(let n of[this.engGain,this.roadGain,this.trafficGain,this.brakeGain,this.rainGain])','for(let n of[this.engGain,this.roadGain,this.trafficGain,this.brakeGain,this.rainGain,...this.__x?[this.__x.city,this.__x.sir]:[]])')
# склоочисники в салоні: обертання від основи (працюють у дощ/сніг/туман)
rep('for(let q_ of[-.3,.34])p(.6,.012,.02,q_,.885,-1,f,this.group,-.12,q_<0?.1:.06)}',
 'window.__ckw=[];for(let q_ of[-.3,.34]){let g_=new Ce(.6,.012,.02);g_.translate(.3,0,0),this.geos.push(g_);let w_=new J1(g_,f);w_.position.set(q_-.3,.885,-1),w_.rotation.set(-.12,0,q_<0?.1:.06),w_.userData.b=q_<0?.1:.06,w_.castShadow=!1,this.group.add(w_),window.__ckw.push(w_)}}')
# ями на асфальті (у дощ — з водою)
rep('float cr=vn_(p*.5)+vn_(p*1.7)*.3;','vec2 hc=floor(p/23.);if(hs_(hc+5.7)>.86){vec2 ho=(hc+.5+(vec2(hs_(hc+1.9),hs_(hc+8.3))-.5)*.6)*23.;float hr=length((p-ho)*vec2(1.,1.35))+(vn_(p*3.)-.5)*.22;if(hr<.55)diffuseColor.rgb*=hr>.44?.58:mix(.5,.68,vn_(p*6.))*mix(1.,.55,uWet);}float cr=vn_(p*.5)+vn_(p*1.7)*.3;')
# 32. несподівані ситуації у випадковому порядку (повільний транспорт, ДТП з аварійним знаком, дитина з м'ячем, ожеледиця/глибока калюжа, авто в «сліпій зоні», мотоцикліст ззаду, сутінки — увімкнути фари), голос інспектора українською, схема проїзду з помилками на екрані результату
LTO=esc("Не ввімкнено ближнє світло фар у темну пору доби")
EVJS=(r"""Un.severity.lightsOff="minor";Xn.lightsOff="%s";var HlOn_=X2!=="day",HlK_=0;
function HlL_(){let b=document.getElementById("lights");b&&(b.textContent="Фари: "+(HlOn_?"Увімк":"Вимк"))}function HlT_(){HlOn_=!HlOn_,HlL_()}
setTimeout(()=>{HlL_();let b=document.getElementById("lights");b&&b.addEventListener("click",HlT_);addEventListener("keydown",e=>{e.code==="KeyL"&&!e.repeat&&!/INPUT|TEXTAREA/.test((e.target&&e.target.tagName)||"")&&HlT_()})},0);
var VoOn_=!0;try{VoOn_=localStorage.getItem("trainer.voice")!=="0"}catch{}
setTimeout(()=>{let b=document.getElementById("voice"),L=()=>{b&&(b.textContent="Голос інспектора: "+(VoOn_?"Увімк":"Вимк"))};L(),b&&b.addEventListener("click",()=>{VoOn_=!VoOn_;try{localStorage.setItem("trainer.voice",VoOn_?"1":"0")}catch{}VoOn_||window.speechSynthesis&&speechSynthesis.cancel(),L()})},0);
var VoS_={m:null,act:"",near:"",nf:0,toast:"",v:null};
// Голос: спершу записані фрази (voice/<fnv>.mp3, Google TTS), інакше — синтез браузера
function VoH_(t){let h=0x811c9dc5;for(let i=0;i<t.length;i++)h=Math.imul(h^t.charCodeAt(i),16777619)>>>0;return("0000000"+h.toString(16)).slice(-8)}
var VoW_,VoIx_=null,VoB_={},VoQ_=[],VoP_=null,VoG_=0;VoW_=[];fetch("voice/index.json").then(r=>r.ok?r.json():null).then(j=>{VoIx_=j&&j.clips||{}}).catch(()=>{VoIx_={}}).then(()=>{let w=VoW_;VoW_=[];w.forEach(a=>VoSay_(...a))});
function VoBuf_(h){let c=D2.ctx;if(!c)return Promise.reject();return VoB_[h]||(VoB_[h]=fetch("voice/"+h+".mp3").then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(a=>new Promise((ok,no)=>c.decodeAudioData(a,ok,no))).catch(e=>{delete VoB_[h];throw e}))}
function VoNext_(){if(VoP_||!VoQ_.length||!D2.ctx)return;let it=VoQ_.shift(),g=VoG_;VoP_=Promise.all(it.map(VoBuf_)).then(bs=>{let c=D2.ctx;if(g!==VoG_||!c||!VoOn_||D2.muted)return;let gn=c.createGain();gn.gain.value=.95,gn.connect(c.destination);let t0=c.currentTime+.03,last=null;for(let b of bs){let n=c.createBufferSource();n.buffer=b,n.connect(gn),n.start(t0),t0+=b.duration+.06,last=n;VoNode_.push(n)}return new Promise(ok=>{last?last.onended=ok:ok()})}).catch(()=>{}).then(()=>{VoP_=null,VoNode_=[],VoNext_()})}
var VoNode_=[];
function VoSay_(t,pr,parts,rec){if(!VoOn_||D2.muted||!t)return;let S=window.speechSynthesis;if(VoIx_===null){VoW_.length<3&&VoW_.push([t,pr,parts,rec]);return}
if(VoIx_){let P=(parts||[t]).map(x=>VoH_(x.trim()));window.__vom&&(parts||[t]).forEach((x,i)=>VoIx_[P[i]]||window.__vom.add(x.trim()));if(P.every(h=>VoIx_[h])){if(pr){VoG_++,VoQ_.length=0;for(let n of VoNode_)try{n.stop()}catch{}VoNode_=[],VoP_=null}VoQ_.length>2&&VoQ_.shift(),VoQ_.push(P),VoNext_();return}if(rec)return}
if(!S)return;let V=VoS_;V.v===null&&(V.v=(S.getVoices()||[]).find(v=>/^uk/i.test(v.lang))||!1);pr&&S.cancel();let u=new SpeechSynthesisUtterance(t);u.lang="uk-UA",V.v&&(u.voice=V.v),u.rate=1.02,u.volume=.9,S.speak(u)}
window.speechSynthesis&&speechSynthesis.addEventListener&&speechSynthesis.addEventListener("voiceschanged",()=>{VoS_.v=null});
function VoU_(){let m=E1,V=VoS_;VoNext_();if(!m||I1)return;if(V.m!==m){VoQ_.length=0;V.m=m,V.act="",V.near="",V.nf=0,V.toast="";return}if(m.result)return;let n=document.getElementById("next"),tx=n?n.textContent.replace(/^Далі:\s*/,""):"",pa=tx.split(" · "),act=pa[0]||"",dm=parseInt((pa[1]||"").replace(/\D/g,""))||0;
if(act&&act!==V.act){V.act=act,V.near="";{let N=Math.round(dm/50)*50;dm>150&&N<=3e3?VoSay_(act+", через "+N+" метрів",!1,[act,"через "+N+" метрів"]):VoSay_(act)}}else if(act&&dm>0&&dm<=110&&V.near!==act){V.near=act;VoSay_("Через сто метрів — "+act.charAt(0).toLowerCase()+act.slice(1),!1,["Через сто метрів",act])}
if(m.faults&&m.faults.length>V.nf){let f=m.faults[m.faults.length-1];V.nf=m.faults.length;{let a=f.severity==="serious"?"Груба помилка.":"Помилка.";VoSay_(a+" "+(f.message||""),!0,f.message?[a,f.message]:[a])}}
let T=document.getElementById("toast"),tt=T&&T.offsetParent!==null?T.textContent:"";tt&&tt!==V.toast&&tt.length<160&&!/^⚠/.test(tt)&&VoSay_(tt,!1,null,1);V.toast=tt}
var PtR_={m:null,p:[],t:-1,done:null};
function MapU_(){let m=E1;if(!m||I1)return;let R=PtR_;R.m!==m&&(R.m=m,R.p=[],R.t=-1,R.done=null);let P=m.player;!m.result&&m.t-R.t>.5&&P&&(R.t=m.t,R.p.push([P.x,P.z]));
let res=document.getElementById("result");if(!m.result||!res||res.hidden||R.done===m.result||R.p.length<3)return;R.done=m.result;let old=document.getElementById("resMap_");old&&old.remove();
let W=300,H=190,c=document.createElement("canvas");c.width=W*2,c.height=H*2,c.id="resMap_",c.style.cssText="width:100%;max-width:"+W+"px;height:auto;display:block;margin:8px auto;border-radius:10px;background:#1b2330";let x=c.getContext("2d");x.scale(2,2);
let F=(m.faults||[]).filter(f=>f.x!=null),xs=R.p.map(q=>q[0]).concat(F.map(f=>f.x)),zs=R.p.map(q=>q[1]).concat(F.map(f=>f.z)),x0=Math.min(...xs),x1_=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs),k=Math.min((W-24)/Math.max(1,x1_-x0),(H-24)/Math.max(1,z1-z0)),ox=(W-(x1_-x0)*k)/2,oz=(H-(z1-z0)*k)/2,pt=(a,b)=>[ox+(a-x0)*k,oz+(b-z0)*k];
x.lineWidth=3,x.lineJoin="round",x.strokeStyle="#5aa9ff",x.beginPath(),R.p.forEach((q,i)=>{let[a,b]=pt(q[0],q[1]);i?x.lineTo(a,b):x.moveTo(a,b)}),x.stroke();let[sa,sb]=pt(R.p[0][0],R.p[0][1]);x.fillStyle="#3ecf6e",x.beginPath(),x.arc(sa,sb,5,0,7),x.fill();
F.forEach((f,i)=>{let[a,b]=pt(f.x,f.z);x.fillStyle=f.severity==="serious"?"#ff4d4d":"#ffb020",x.beginPath(),x.arc(a,b,8,0,7),x.fill(),x.fillStyle="#111",x.font="bold 10px sans-serif",x.textAlign="center",x.textBaseline="middle",x.fillText(String(i+1),a,b+.5)});
x.fillStyle="#cfd6e0",x.font="10px sans-serif",x.textAlign="left",x.fillText("Схема проїзду: ● старт, цифри — помилки за порядком",8,H-6);let L=document.getElementById("resList");L&&L.insertAdjacentElement("afterend",c)}
var EvS_={m:null};
function EvLane_(m,e){return Math.max(0,Math.min(e.n-1,Math.round(m.d/e.W-.5)))}
function EvCar_(m,e,L,s,v){if(s<5||s>e.length-20)return null;let n=m.traffic.cars.length;try{if(!m.traffic.addCar(e,L,s,v,m.body(),3))return null}catch{return null}let c=m.traffic.cars[m.traffic.cars.length-1];return m.traffic.cars.length>n?c:null}
function EvStatic_(m,e,L,s,a0){let d=m.net.laneD(e,L),p=m.net.pose(e,s,d);return{id:8e6+(EvS_.k=(EvS_.k||0)+1),legs:[{path:e.ref,kind:"lane",edge:e,lane:L,s0:0}],leg:0,s,v:0,v0:0,len:4.5,color:Pt(e7,EvS_.k),x:p.x,z:p.z,a:p.a+a0,braking:!1,kind:"broken",hazard:!0,turn:0,off:0,offT:0,lcSig:0,acc:0,leadId:-1,plan:null,commit:!1,home:L,merge:!1}}
var EvBall_=null,EvSlip_=null;
function EvRun_(m,k){let e=m.edge,rem=e.length-m.s,L=EvLane_(m,e),lrn=i4!=="exam",H=(t)=>lrn&&m.hint&&m.hint("ev:"+k+":"+m.t.toFixed(0),t);
if(k==="slow"){if(rem<200)return!1;let c=EvCar_(m,e,L,m.s+75,5);if(!c)return!1;c.v0=5,c.v=5,c.pf_=1,c.hazard=!0;H("Попереду повільний транспорт. Обганяйте лише там, де дозволено, без перетину суцільної.");return!0}
if(k==="acc"){if(e.n<2||rem<220)return!1;let R=e.n-1,s=m.s+120,A=EvStatic_(m,e,R,s,.18),B=EvStatic_(m,e,R,s+5.4,-.12);A.tri_=1,m.traffic.cars.push(A,B),EvS_.acc={e,ids:[A.id,B.id]};H("Попереду ДТП у правому ряду. Завчасно перестройтеся з покажчиком.");return!0}
if(k==="kid"){if(rem<80||!m.peds||!m.peds.spawnJaywalker)return!1;let p;try{p=m.peds.spawnJaywalker(e,m.s+40,null)}catch{return!1}if(!p)return!1;p.child_=1,p.v=p.speed=2.1;EvS_.kid=p;return!0}
if(k==="slip"){let ice=n2==="snow"||n2==="ice"||typeof SeaV_=="function"&&SeaV_()==="winter"&&n2!=="rain",pud=n2==="rain";if(!ice&&!pud||rem<150)return!1;let s0=m.s+70,len=ice?24:12,W=e.n*e.W,g=new ve;for(let t=0;t<len;t+=2){let p=m.net.pose(e,s0+t+1,W/2),q=new J1(new y2(W,2.05),new be({color:ice?14217727:1580062,transparent:!0,opacity:ice?.4:.62,depthWrite:!1}));q.rotation.set(-Math.PI/2,0,-p.a),q.position.set(p.x,.03,p.z),g.add(q)}ge.add(g),EvSlip_={m,e,s0,s1:s0+len,ice,g};H(ice?"Ожеледиця попереду! Без різких дій кермом і гальмом.":"Глибока калюжа — на швидкості можливе аквапланування. Знизьте швидкість.");return!0}
if(k==="blind"||k==="moto"){let ad=[L-1,L+1].filter(x=>x>=0&&x<e.n);if(!ad.length||rem<160)return!1;let A=ad[Math.floor(Math.random()*ad.length)],c=k==="blind"?EvCar_(m,e,A,m.s-7,Math.max(m.v,6)):EvCar_(m,e,A,m.s-45,Math.min(19,m.v+7));if(!c)return!1;c.pf_=1,c.v0=k==="blind"?Math.max(6,m.v*1.04):Math.min(19,m.v+8);if(k==="moto")c.id=19*(4e5+(EvS_.k=(EvS_.k||0)+1))+7;H(k==="blind"?"У «сліпій зоні» "+(A<L?"ліворуч":"праворуч")+" авто — дивіться в дзеркала перед перестроюванням.":"Ззаду швидко наближається мотоцикліст — перевірте дзеркала.");return!0}
if(k==="dusk"){if(X2!=="day"||n2==="fog")return!1;let h=HlOn_;X2="evening",T4(w2),HlOn_=h,HlL_(),EvS_.dusk=m.t;m.hint&&m.hint("ev:dusk","Сутеніє. Увімкніть ближнє світло фар (кнопка «Фари» в налаштуваннях або клавіша L).");return!0}return!1}
/dbg=1/.test(location.search)&&(window.__ev=k=>EvRun_(E1,k),window.__ptr=()=>PtR_,window.__vom=new Set);function EvU_(){let m=E1;if(!m||I1||!m.net||!m.traffic)return;let S=EvS_;if(S.m!==m){S.acc&&S.m&&S.m.traffic&&(S.m.traffic.cars=S.m.traffic.cars.filter(c=>!S.acc.ids.includes(c.id)));EvSlip_&&(ge.remove(EvSlip_.g),EvSlip_=null);S.m=m,S.next=m.t+50+Math.random()*60,S.bag=[],S.acc=null,S.kid=null,S.dusk=null,S.dk=0;return}
let lv=typeof Sit=="object"&&Sit.ev!=null?Sit.ev:1;
if(!m.result&&lv>0&&m.mode==="edge"&&m.edge&&m.t>S.next&&!(m.__em&&m.__em.list&&m.__em.list.length)&&!(m.__bus&&m.__bus.list&&m.__bus.list.length)){S.bag.length||(S.bag=["slow","acc","kid","slip","blind","moto","dusk"].sort(()=>Math.random()-.5));let ok=!1;for(let i=0;i<S.bag.length&&!ok;i++)EvRun_(m,S.bag[i])&&(S.bag.splice(i,1),ok=!0);S.next=m.t+(ok?lv>1?35+Math.random()*35:75+Math.random()*80:12)}
if(S.acc&&m.edge!==S.acc.e){let I=S.acc.ids;m.traffic.cars=m.traffic.cars.filter(c=>!I.includes(c.id)),S.acc=null}
if(EvSlip_){let Z=EvSlip_,on=Z.m===m&&m.mode==="edge"&&m.edge===Z.e&&m.s>Z.s0-2&&m.s<Z.s1+2,g=N5[n2];if(on){let v=Math.abs(m.v);g=Math.min(g,Z.ice?.2:v>12?.32:.75),m.setGrip(g),Z.in=1}else Z.in&&(m.setGrip(g),Z.in=0);(Z.m!==m||m.edge!==Z.e&&!Z.in)&&(ge.remove(Z.g),EvSlip_=null)}
let K=S.kid;if(K&&!K.done&&K.line){EvBall_||(EvBall_=new J1(new y4(.11,10,8),new De({color:15022389})),ge.add(EvBall_));let l=K.line,u=(K.u||0)+1.4;EvBall_.visible=!0,EvBall_.position.set(l.ax+l.ux*u,.11,l.az+l.uz*u),EvBall_.rotation.x+=.2}else EvBall_&&(EvBall_.visible=!1);
let dT=Math.max(0,Math.min(1,m.t-(S.lt??m.t)));S.lt=m.t;if(X2==="evening"||X2==="night"){!HlOn_&&Math.abs(m.v)>2?S.dk+=dT:S.dk=0;S.dk>15&&!S.lf&&!m.result&&(S.lf=1,m.fault("lightsOff"))}else S.lf=0}
""").replace("%s",LTO,1)
rep('function AsW_(u){',EVJS+'function AsW_(u){')
rep('function RlU_(){GlU_(),PgU_(),CkW_()}','function RlU_(){GlU_(),PgU_(),CkW_(),EvU_(),VoU_(),MapU_()}')
# фари учня керуються кнопкою/клавішею L (за замовчуванням увімкнені в темну пору)
rep('this.player.setNight(this.night,!1)','this.player.setNight(HlOn_,!1)')
rep('Ee("tod",()=>{X2=ai[(ai.indexOf(X2)+1)%ai.length],fl(X2),T4(w2)})','Ee("tod",()=>{X2=ai[(ai.indexOf(X2)+1)%ai.length],fl(X2),T4(w2),HlOn_=X2!=="day",HlL_()})')
# дитина менша (масштаб як у дітей)
rep('b=c%11===0,w=b?.7','b=c%11===0||h.child_,w=b?.7')

# ---- 33. Кільце: заїзди/з'їзди без «зубців» — асфальт між смугами, розмітка на дугах, крайова лінія до кільця
RGJS=r"""{let rg=h.rings[0];if(rg&&rg.arms&&rg.arms.length){let G={};for(let c of h.connList){if(c.turn!=="entry"&&c.turn!=="exit")continue;let k=c.id.split(":");if(k.length<3||k[0]!==rg.id)continue;(G[k[1]]=G[k[1]]||[])[c.turn==="entry"?c.data.to.lane:c.data.from.lane]=c}
let Qz=(k,Z,Y,X,e1)=>{let J=Math.hypot(Z.x-k.x,Z.z-k.z)||1,j=-(Z.z-k.z)/J*Y/2,h1=(Z.x-k.x)/J*Y/2;R.quadUp({x:k.x-j,z:k.z-h1},{x:k.x+j,z:k.z+h1},{x:Z.x+j,z:Z.z+h1},{x:Z.x-j,z:Z.z-h1},X,e1)},P=(c,t)=>c.path.pose(Math.max(0,Math.min(c.path.length,t*c.path.length))),N=36,rOut=rg.r+rg.laneWidth;
for(let a in G){let L=G[a];if(!L[0]||!L[1])continue;let A=[],B=[];for(let i=0;i<=N;i++){A.push(P(L[0],i/N)),B.push(P(L[1],i/N))}
// асфальт між смугами — без щілини там, де дуги розходяться
for(let i=0;i<N;i++)m.quadUp({x:A[i].x,z:A[i].z},{x:B[i].x,z:B[i].z},{x:B[i+1].x,z:B[i+1].z},{x:A[i+1].x,z:A[i+1].z},Xe-.004,l.asph);
// переривчаста між смугами (до краю кільця)
let M=[];for(let i=0;i<=N;i++){let x=(A[i].x+B[i].x)/2,z=(A[i].z+B[i].z)/2;M.push({x,z,ii:Math.hypot(x-rg.cx,z-rg.cz)<rOut+.4})}
let acc=0,on=!0,seg=0;for(let i=0;i<N;i++){let q=M[i],w=M[i+1],d=Math.hypot(w.x-q.x,w.z-q.z);acc+=d;on&&!q.ii&&!w.ii&&Qz(q,w,2*Ge,_e,Z1.mark);acc>=(on?3:3)&&(on=!on,acc=0)}
// крайова права лінія вздовж зовнішньої смуги (від дороги до кільця)
for(let i=0;i<N;i++){let q=B[i],w=B[i+1],dx=w.x-q.x,dz=w.z-q.z,d=Math.hypot(dx,dz)||1,ox=-dz/d*(rg.laneWidth/2-.2),oz=dx/d*(rg.laneWidth/2-.2),u={x:q.x+ox,z:q.z+oz},v={x:w.x+ox,z:w.z+oz};Math.hypot(u.x-rg.cx,u.z-rg.cz)>rOut+.3&&Math.hypot(v.x-rg.cx,v.z-rg.cz)>rOut+.3&&Qz(u,v,2*Ge,_e,Z1.mark)}}}}"""
rep('for(let k of h.connList)Dn(m,S1(k.path.pts),1.9,Xe,l.asph);','for(let k of h.connList)Dn(m,S1(k.path.pts),1.9,Xe,l.asph);'+RGJS)
# крайова лінія дороги — до самого кінця смуги, далі її веде дуга
rep('k.ringEntry&&Y.push([k.length-14,k.length]),k.ringExit&&Y.push([0,14]);','k.ringEntry&&Y.push([k.length-1,k.length]),k.ringExit&&Y.push([0,1]);')


# ---- 34. Хвиля 1 реалізму
W1JS=r'''
// ---- 34. Хвиля 1 реалізму: дзеркала, ремінь, клаксон, таймер іспиту, люки
Un.severity.mirrorCheck="minor";Xn.mirrorCheck="Не перевірили дзеркало перед перестроюванням";Un.severity.seatbelt="minor";Xn.seatbelt="Рух без пристебнутого ременя безпеки";
var MrOn_=!0;try{MrOn_=localStorage.getItem("trainer.mir")!=="0"}catch{}
var MrT_={L:-99,R:-99,C:-99},W1S_={m:null,belt:!1,bf:!1,mh:!1,mn:null,t0:0};/dbg=1/.test(location.search)&&(window.__w1=W1S_);
// погляд у дзеркало: дотик до дзеркала або клавіші 1/2/3
function MrG_(k){let m=E1;MrT_[k]=m?m.t:0;let el=document.getElementById(k==="L"?"mirL":k==="R"?"mirR":"mirC");el&&(el.classList.add("mrg_"),clearTimeout(el.__t),el.__t=setTimeout(()=>el.classList.remove("mrg_"),450))}
function MrLn_(d){let m=E1;if(MrOn_&&m&&!I1&&(m.mode==="edge"||m.mode==="ring")&&Math.abs(m.v)>2&&!m.result){let t=m.t,k=d<0?"L":"R";if(t-MrT_[k]>5&&t-MrT_.C>5){i4==="exam"?m.fault("mirrorCheck"):m.hint&&m.hint("mir:"+Math.floor(t/30),"Перед перестроюванням гляньте в дзеркало: торкніться дзеркала або клавіші 1 / 2 / 3.")}}m&&m.changeLane(d)}
function BltT_(){W1S_.belt=!W1S_.belt;BltL_()}
function BltL_(){let b=document.getElementById("belt_");b&&(b.textContent=W1S_.belt?"✅ Ремінь":"🔓 Пристебніть ремінь (K)",b.classList.toggle("on_",W1S_.belt))}
function HrnP_(){let A=D2;if(!A.ctx||A.muted)return;A.tone(392,.45,"square",.07),A.tone(494,.45,"square",.06)}
setTimeout(()=>{for(let[k,id]of[["L","mirL"],["R","mirR"],["C","mirC"]]){let el=document.getElementById(id);el&&el.addEventListener("pointerdown",e=>{e.preventDefault(),MrG_(k)})}
let fl=document.getElementById("faults");if(fl&&!document.getElementById("etm_")){let sp=document.createElement("span");sp.id="etm_",fl.after(sp)}
let b=document.createElement("button");b.id="belt_",b.className="belt_",b.addEventListener("click",BltT_),document.body.appendChild(b),BltL_();
let mb=document.getElementById("mirb");mb&&mb.addEventListener("click",()=>{MrOn_=!MrOn_;try{localStorage.setItem("trainer.mir",MrOn_?"1":"0")}catch{}mb.textContent="Перевірка дзеркал: "+(MrOn_?"Увімк":"Вимк")}),mb&&(mb.textContent="Перевірка дзеркал: "+(MrOn_?"Увімк":"Вимк"));
addEventListener("keydown",e=>{if(e.repeat||/INPUT|TEXTAREA/.test((e.target&&e.target.tagName)||""))return;e.code==="Digit1"?MrG_("L"):e.code==="Digit2"?MrG_("C"):e.code==="Digit3"?MrG_("R"):e.code==="KeyK"?BltT_():e.code==="KeyH"&&HrnP_()})},0);
function W1U_(){let m=E1,S=W1S_,b=document.getElementById("belt_");if(!m||I1){b&&(b.hidden=!0);return}if(S.m!==m||m.t<S.lt-.5||S.cmp&&!m.result){S.m=m,S.belt=!1,S.bf=!1,S.cmp=0,S.cmpT="",S.t0=m.t,MrT_={L:-99,R:-99,C:-99},BltL_()}S.lt=m.t;b&&(b.hidden=!!m.result||S.belt&&m.t-S.t0>8);
S.belt||m.result||Math.abs(m.v)<1.5||S.bf||(S.bf=!0,i4==="exam"?m.fault("seatbelt"):m.hint&&m.hint("belt","Пристебніть ремінь безпеки перед рухом (кнопка або клавіша K)."));
let et=document.getElementById("etm_");if(et){let on=i4==="exam"&&!m.result,sec=Math.max(0,Math.floor(m.t-S.t0));et.hidden=!on,on&&(et.textContent=" ⏱ "+Math.floor(sec/60)+":"+String(sec%60).padStart(2,"0"))}
// порівняння з минулою спробою на цьому маршруті
if(m.result&&!S.cmp&&m.net&&m.net.data){S.cmp=1;let id="trainer.last."+(m.net.data.id||"r")+"."+i4,fs=m.faults||[],cur={n:fs.length,s:fs.filter(f=>f.severity==="serious").length,t:Math.round(m.t-S.t0),ok:!!(m.result&&m.result.ok)},prev=null;try{prev=JSON.parse(localStorage.getItem(id)||"null"),localStorage.setItem(id,JSON.stringify(cur))}catch{}
S.cmpT="";if(prev&&typeof prev.n==="number"){let dn=cur.n-prev.n,ft=x=>Math.floor(x/60)+":"+String(x%60).padStart(2,"0");S.cmpT="Минулого разу: "+prev.n+" помил. · "+ft(prev.t||0)+(dn<0?" — краще на "+-dn+" 👍":dn>0?" — гірше на "+dn:" — так само")}}
if(m.result&&S.cmpT){let L=document.getElementById("resList"),R=document.getElementById("result");if(L&&R&&!R.hidden&&!R.querySelector(".cmp_")){let d=document.createElement("div");d.className="cmp_",d.textContent=S.cmpT,L.before(d)}}
if(S.mn!==m.net&&m.net&&m.net.edgeList){S.mn=m.net,S.mh&&ge.remove(S.mh),S.mh=null;let P=[];for(let e of m.net.edgeList){if(e.kind!=="street"&&e.kind!=="arm")continue;let h=0;for(let i=0;i<e.id.length;i++)h=Math.imul(h^e.id.charCodeAt(i),16777619)>>>0;for(let q=25+h%40;q<e.length-15&&P.length<900;q+=70+(h=Math.imul(h^q|0,2654435761)>>>0)%90){let ln=e.lanes[h%e.n];if(!ln)continue;let o=ln.pose(q),off=(h>>>8)%2?.9:-.9;P.push([o.x+Math.cos(o.a+Math.PI/2)*off*0,o.z,o.a,off])}}
if(P.length){let g=new Ye(.36,.36,.02,14),mt=new De({color:3289650}),im=new k2(g,mt,P.length),M=new T1;P.forEach((q,i)=>{let a=q[2],ox=-Math.sin(a)*q[3],oz=Math.cos(a)*q[3];M.makeTranslation(q[0]+ox,Xe+.012,q[1]+oz),im.setMatrixAt(i,M)}),im.instanceMatrix.needsUpdate=!0,im.frustumCulled=!1,im.receiveShadow=!0,ge.add(im),S.mh=im}}}
'''
rep('function AsW_(u){',W1JS+'function AsW_(u){')
rep('Ee("laneL",()=>E1.changeLane(-1));Ee("laneR",()=>E1.changeLane(1));','Ee("laneL",()=>MrLn_(-1));Ee("laneR",()=>MrLn_(1));')
rep('KeyA:()=>E1.changeLane(-1),KeyD:()=>E1.changeLane(1)','KeyA:()=>MrLn_(-1),KeyD:()=>MrLn_(1)')
rep('function RlU_(){GlU_(),PgU_(),CkW_(),EvU_(),VoU_(),MapU_()}','function RlU_(){GlU_(),PgU_(),CkW_(),EvU_(),VoU_(),MapU_(),W1U_()}')


# 35. Навчальний режим: серйозні помилки не зупиняють проїзд; зіткнення — «мабуть, іспит не складено :)»
LRJS=r"""var LrnTxt_="\u041C\u0430\u0431\u0443\u0442\u044C, \u0456\u0441\u043F\u0438\u0442 \u043D\u0435 \u0441\u043A\u043B\u0430\u0434\u0435\u043D\u043E :)";
// повторне зіткнення з тим самим у навчальному режимі — не частіше ніж раз на 3 с
function LrnD_(m,e){if(m.cfg.mode!=="learn"||m.cfg.severity[e]!=="serious")return!1;m.__lr||(m.__lr={});let t=m.__lr[e];if(t!=null&&m.t-t<3)return!0;m.__lr[e]=m.t;return!1}
function LrnS_(m,n,t){let hit=n.code==="crash"||n.code==="pedestrianHit";if(m.cfg.mode!=="learn"){m.finish(!1,hit?t+" \u2014 "+LrnTxt_.toLowerCase():t);return}
n.learn=1;hit&&(m.v=0,m.hint&&m.hint("lrn:"+m.t.toFixed(1),"\uD83D\uDCA5 "+LrnTxt_))}
"""
rep('function AsW_(u){',LRJS+'function AsW_(u){')
rep('function AsW_(u){','var DbgF_=/dbg=1/.test(location.search);function AsW_(u){')
rep('fault(e,t=Xn[e]){if(this.result)return;let n=','fault(e,t=Xn[e]){if(this.result||LrnD_(this,e))return;let n=',2)
rep('n.severity==="serious"?this.finish(!1,t):','n.severity==="serious"?LrnS_(this,n,t):',2)
rep('finish(e,t){e&&this.minorCount>=','finish(e,t){e&&this.cfg.mode==="learn"&&this.faults.some(f=>f.severity==="serious")&&(e=!1,t="\u0404 \u0441\u0435\u0440\u0439\u043E\u0437\u043D\u0456 \u043F\u043E\u043C\u0438\u043B\u043A\u0438 \u2014 \u043D\u0430 \u0456\u0441\u043F\u0438\u0442\u0456 \u0446\u0435 \u043D\u0435\u0437\u0430\u043B\u0456\u043A");e&&this.minorCount>=',2)

open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok')
# ===== 3. Обмеження швидкості й лежачі поліцейські з OSM =====
import json
X=open(sys.argv[3] if len(sys.argv)>3 else 'extra.json',encoding='utf8').read()
rep('var qa={1:Ya,2:Ea,3:Ha,4:Ka,5:Ja};',
 'var qa={1:Ya,2:Ea,3:Ha,4:Ka,5:Ja};var OsmX='+X+';for(let D of[za,Ya,Ea,Ha,Ka,Ja]){let x=OsmX[D.id];if(!x||D.__osmx)continue;D.__osmx=1;for(let e of D.edges){let q=x.edges[e.id];q&&(q.z&&(e.speedZones=q.z),q.b&&(e.bumps=q.b))}for(let s of x.signs)D.signs.push(s);if(x.ctrlMain)for(let c of D.controllers||[])x.ctrlMain[c.id]&&(c.main=x.ctrlMain[c.id])}'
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
 'if(k.kind==="bump"||k.kind==="kids"){c.fillStyle="#fff";c.strokeStyle="#d21f1f";c.lineWidth=12;c.beginPath();c.moveTo(64,10);c.lineTo(120,112);c.lineTo(8,112);c.closePath();c.fill();c.stroke();c.fillStyle="#111";if(k.kind==="kids"){for(let [x,y,r] of [[50,50,8],[80,58,7]]){c.beginPath();c.arc(x,y,r,0,7);c.fill();c.fillRect(x-r*.8,y+r,r*1.6,r*2.6);c.fillRect(x-r*.8,y+r*3.6,r*.6,r*2.2);c.fillRect(x+r*.2,y+r*3.6,r*.6,r*2.2)}c.fillRect(56,64,18,4)}else{c.beginPath();c.moveTo(30,96);c.quadraticCurveTo(64,52,98,96);c.closePath();c.fill()}}'
 'else{c.fillStyle="#fff";c.beginPath();c.arc(64,64,60,0,7);c.fill();if(k.kind==="speed"){c.strokeStyle="#d21f1f";c.lineWidth=14;c.beginPath();c.arc(64,64,52,0,7);c.stroke()}else{c.strokeStyle="#222";c.lineWidth=3;c.beginPath();c.arc(64,64,58,0,7);c.stroke()}'
 'c.fillStyle="#111";c.font="bold "+(k.kind==="speed"?60:52)+"px Arial,sans-serif";c.textAlign="center";c.textBaseline="middle";c.fillText(String(k.kind==="speed"?k.v:k.was),64,68);'
 'if(k.kind==="speedEnd"){c.strokeStyle="#333";c.lineWidth=6;for(let o of[-14,0,14]){c.beginPath();c.moveTo(24+o,104+o);c.lineTo(104+o,24+o);c.stroke()}}}'
 'let tx=new i3(cv);tx.colorSpace="srgb";SgT[key]=new be({map:tx,transparent:!0,toneMapped:!1})}'
 'let m=new J1(new y2(.75,.75),SgT[key]);m.position.set(k.x-Math.sin(k.a)*.1,2.65,k.z+Math.cos(k.a)*.1),m.rotation.y=-k.a,g.add(m);'
 'let bk=new J1(new y2(.72,.72),new be({color:9474192,side:1}));bk.position.copy(m.position),bk.rotation.y=-k.a,g.add(bk)};'
 'for(let k of f.signs){P.addGeometry(j3,ce(k.x,1.25,k.z,0,.08,2.5,.08),Z1.pole);if(k.kind==="speed"||k.kind==="speedEnd"||k.kind==="bump"||k.kind==="kids"){Sgn(k);continue}let Z=-Math.sin(k.a)*.08,Y=Math.cos(k.a)*.08;')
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
 # машин у 10 разів більше, ніж в оригіналі (100%% = ×10); велосипедисти й пішоходи — як були
'var TrX=10,DnF=1;function DnA(){let f=DnP/100,fc=f*TrX;DnF=fc;Un.traffic.maxCars=Math.max(1,Math.min(140,Math.round(DnB.m*fc))),Un.traffic.streetCarsPerLane=Math.max(1,Math.round(DnB.s*fc)),Un.riders.perDir=DnB.r.map(v=>Math.round(v*f)),Un.peds.sidewalkPerSide=DnB.w.map(v=>Math.round(v*f));typeof Hs<"u"&&Hs&&(Hs[0]=fc>1.5?175:210,Hs[1]=fc>1.5?240:360),typeof gg<"u"&&(gg=fc>1.5?300:470);let b=document.getElementById("dens");b&&(b.textContent="%s"+DnP+"%%")}DnA();'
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
'function EmTx_(t,bg,fg,w,h){let key=t+bg+fg+w;EmTx_.c=EmTx_.c||{};if(EmTx_.c[key])return EmTx_.c[key];let cv=document.createElement("canvas");cv.width=w,cv.height=h;let c=cv.getContext("2d");c.fillStyle=bg,c.fillRect(0,0,w,h),c.fillStyle=fg,c.font="bold "+Math.round(h*.6)+"px Arial,sans-serif",c.textAlign="center",c.textBaseline="middle",c.fillText(t,w/2,h/2+2);let tx=new i3(cv);return tx.colorSpace="srgb",EmTx_.c[key]=new be({map:tx,toneMapped:!1})}'
'function EmMesh(k){let g=new ve,F=k==="fire",Am=k==="amb",L=F?8.4:Am?5.6:4.6,H=F?2.9:Am?2.55:1.45,W=F?2.4:Am?2.05:1.85,Mc={},M=c=>Mc[c]||(Mc[c]=new De({color:c,flatShading:!0,roughness:.5,metalness:.1})),A=(geo,mat,x,y,z)=>{let o=new J1(geo,mat);return o.position.set(x,y,z),g.add(o),o},Bx=(w,h,d,c,x,y,z)=>A(new Ce(w,h,d),typeof c==="number"?M(c):c,x,y,z),dk=0x141a22,Tx=(t,bg,fg,w,h,x,y,z,ry)=>{let m=A(new y2(w,h),EmTx_(t,bg,fg,Math.round(w*90),Math.round(h*90)),x,y,z);m.rotation.y=ry;return m};'
'for(let z of F?[L*.36,-L*.12,-L*.34]:[L*.3,-L*.3])for(let x of[-1,1]){let r=F?.5:Am?.38:.33,w1=A(new Ye(r,r,.3,14),M(0x111111),x*(W/2-.12),r,z);w1.rotation.z=Math.PI/2;let h1=A(new Ye(r*.55,r*.55,.32,10),M(0x9aa0a6),x*(W/2-.12),r,z);h1.rotation.z=Math.PI/2}'
'if(F){let cz=L/2-1.15,ch=H*.86;Bx(W,ch-.45,2.3,0xc81e1e,0,.45+(ch-.45)/2,cz);Bx(W*.9,.75,.05,dk,0,ch-.5,L/2+.01);for(let x of[-1,1])Bx(.03,.6,1.0,dk,x*(W/2+.01),ch-.55,cz+.25);'
'Bx(W,H-.5,L-2.45,0xc81e1e,0,.5+(H-.5)/2,-1.2);for(let x of[-1,1]){for(let q=0;q<3;q++)Bx(.03,H*.55,1.6,0xb9bec4,x*(W/2+.01),.5+H*.38,-L/2+1.1+q*1.9);Bx(.035,.16,L-.1,0xffffff,x*(W/2+.012),.62,0);Tx("\u0414\u0421\u041D\u0421 101","#c81e1e","#ffffff",1.5,.32,x*(W/2+.02),1.05,cz,x*Math.PI/2)}'
'for(let x of[-.38,.38])Bx(.07,.07,L*.8,0xd0d4d8,x,H+.28,-L*.08);for(let q=0;q<9;q++)Bx(.76,.05,.05,0xd0d4d8,0,H+.28,-L*.08-L*.38+q*L*.095);Bx(.8,.14,.8,0x888888,0,H+.12,-L*.08-L*.4)}'
'else if(Am){Bx(W,1.05,1.2,0xf4f4f4,0,.35+.52,L/2-.6);Bx(W,H-.35,L-1.15,0xf4f4f4,0,.35+(H-.35)/2,-.57);let ws=Bx(W*.9,.85,.05,dk,0,1.72,L/2-1.2);ws.rotation.x=-.45;for(let x of[-1,1]){Bx(.03,.6,.8,dk,x*(W/2+.01),1.75,L/2-1.6);Bx(.03,.5,1.6,dk,x*(W/2+.01),1.85,-1.2);Bx(.035,.3,L-.1,0xd62f2f,x*(W/2+.012),.95,0);Tx("\u0428\u0412\u0418\u0414\u041A\u0410 103","#ffffff","#d62f2f",1.9,.36,x*(W/2+.02),1.38,-.6,x*Math.PI/2);Bx(.04,.5,.14,0xd62f2f,x*(W/2+.015),1.85,.25);Bx(.04,.14,.5,0xd62f2f,x*(W/2+.015),1.85,.25)}Bx(.5,.14,.04,0xd62f2f,0,1.9,-L/2-.02);Bx(.14,.5,.04,0xd62f2f,0,1.9,-L/2-.02)}'
'else{Bx(W,.62,L,0xf2f2f2,0,.33+.31,0);Bx(W*.86,.5,L*.5,0xf2f2f2,0,.95+.25,-.15);Bx(W*.8,.4,.05,dk,0,1.2,L*.1+.01);for(let x of[-1,1]){Bx(.03,.36,L*.44,dk,x*(W*.43+.01),1.2,-.15);Bx(.035,.16,L*.96,0x1e3a8a,x*(W/2+.012),.62,0);Tx("\u041F\u041E\u041B\u0406\u0426\u0406\u042F","#f2f2f2","#1e3a8a",1.4,.26,x*(W/2+.02),.82,.1,x*Math.PI/2)}}'
'let hb=new be({color:0xfffbe8}),tb=new be({color:0xd01010});for(let x of[-1,1])A(new Ce(.32,.16,.05),hb,x*(W/2-.3),F?.95:Am?.85:.62,L/2+.02),A(new Ce(.26,.2,.05),tb,x*(W/2-.25),F?.9:Am?1.0:.7,-L/2-.02);Bx(W*1.01,.22,.18,0x2a2d33,0,F?.55:.4,L/2+.02);Bx(W*1.01,.22,.18,0x2a2d33,0,F?.55:.4,-L/2-.02);'
'let ly=F?H*.86+.09:H+.09,lz=F?L/2-1.1:L*.25,l1=A(new Ce(W*.36,.18,.3),new be({color:F?0x2f6bff:0x2f6bff}),-W*.22,ly,lz),l2=A(new Ce(W*.36,.18,.3),new be({color:k==="police"?0xff2a2a:0x2f6bff}),W*.22,ly,lz);g.traverse(o=>{o.isMesh&&(o.castShadow=!0)});return{g,l1,l2,seen:0}}'
)%(EMY,EMH,EMC)
rep('var DnK="traffic.density"',EMSTEP+'var DnK="traffic.density"')
rep('this.cars.forEach(this.dropCar);for(let d of e.riders.list)',
 'this.cars.forEach(this.dropCar);{let L=e.__em?e.__em.list:[];this.emM||(this.emM=new Map);for(let v of L){let m=this.emM.get(v.id);m||(m=EmMesh(v.kind),this.emM.set(v.id,m),this.group.add(m.g)),m.seen=this.frame,m.g.position.set(v.x,0,v.z),m.g.rotation.y=-v.a;let on=Math.floor(t*6)%%2===0;m.l1.visible=on,m.l2.visible=!on}this.emM.forEach((m,k)=>{m.seen!==this.frame&&(this.group.remove(m.g),this.emM.delete(k))})}for(let d of e.riders.list)'.replace('%%','%'))
# сирена
rep('let r=E1.next;!window.__kb',
 'let r=E1.next;{let E=E1.__em,L=E&&E.list;if(L&&L.length&&D2.ctx&&!D2.muted){let v=L[0],dd=Math.hypot(v.x-E1.x,v.z-E1.z),g=.16*Math.max(0,1-dd/220),n=performance.now();g>.005&&n>(window.__sir||0)&&(window.__sirP=!window.__sirP,D2.tone(window.__sirP?720:980,.42,"sawtooth",g),window.__sir=n+450)}}!window.__kb')
# автопілот: при спецтранспорті позаду — з лівої смуги праворуч
rep('baseLane(e){let t=this.sim,n=t.where,','baseLane(e){let r_=this.baseLane0(e),E_=this.sim.__em;return E_&&E_.list.length&&E_.edge===e&&e.n>1&&r_===0?1:r_}baseLane0(e){let t=this.sim,n=t.where,')
# ---- 9. Знаки пріоритету, непрацюючий світлофор, регулювальник ----
# «Головна дорога» (2.3): жовтий ромб у білій рамці
rep('Y=Math.cos(k.a)*.08;if(k.kind==="giveWay")',
 'Y=Math.cos(k.a)*.08;if(k.kind==="main"){let M=new T1().makeTranslation(k.x+Z,2.7,k.z+Y).multiply(new T1().makeRotationY(-k.a)).multiply(new T1().makeRotationZ(Math.PI/4));'
 'P.addGeometry(We,M.clone().multiply(new T1().makeScale(.5,.5,.04)),Z1.white),P.addGeometry(We,M.clone().multiply(new T1().makeTranslation(0,0,.03)).multiply(new T1().makeScale(.33,.33,.03)),F1.color(16106496));continue}if(k.kind==="giveWay")')
# світлофор у режимі «не працює, головна» — фіксовані сигнали для ШІ
rep('pedLight(e,t,n){var s,i,a;return e.kind!=="signal"||!e.ctrl?"walk":','pedLight(e,t,n){var s,i,a;{let c_=e.ctrl&&this.controllers.get(e.ctrl);if(c_&&c_.__noPed)return"stop"}return e.kind!=="signal"||!e.ctrl?"walk":')
rep('light(e,t,n,s){var i,a;return Na(n,','light(e,t,n,s){var i,a;{let c_=this.controllers.get(e);if(c_&&c_.__f)return c_.__f[t]||"red"}return Na(n,')
CT=('Un.severity.giveWayMain="serious";Xn.giveWayMain="%s";'
'function CtInit(m){if(m.__ctl!==void 0)return m.__ctl;let N=m.net;if(!N||!N.controllers||!m.steps||!N.edge)return m.__ctl=null;for(let c of N.controllers.values())c.__f=null,c.__noPed=0;'
'let pg={},mv={};m.steps.forEach((st,i)=>{if(!st||st.kind!=="edge")return;let e=N.edge(st.edge);if(!e)return;for(let f of e.features)if(f.kind==="signal"&&f.ctrl){if(pg[f.ctrl]){pg[f.ctrl].g!==f.group&&(pg[f.ctrl].x=1);continue}pg[f.ctrl]={g:f.group,e,f};let nx=m.steps[i+1];mv[f.ctrl]=nx&&nx.kind==="turn"&&N.conn?(N.conn(nx.conn)||{}).turn:"straight"}});'
'let cand=Object.keys(pg).filter(id=>{let c=N.controllers.get(id);return c&&c.groups&&c.groups.length>1&&c.main&&pg[id].f.stop>60&&!pg[id].x}),C={};'
# тестовий хук: window.__ctForce={id,mode}
'let F=window.__ctForce;if(F&&pg[F.id]){let c=N.controllers.get(F.id),P=pg[F.id],mn=P.g===c.main;C[F.id]={mode:F.mode,pg:P.g,main:mn,f:P.f,e:P.e};if(F.mode==="off"&&mn){c.__f={};for(let g of c.groups)c.__f[g]=g===P.g?"green":"red"}cand=[]}'
# не працює — у 40%% заїздів, один світлофор на маршруті
'if(!F&&cand.length&&Math.random()<.4){let id=cand.splice(Math.floor(Math.random()*cand.length),1)[0],c=N.controllers.get(id),P=pg[id],mn=P.g===c.main;C[id]={mode:"off",pg:P.g,main:mn,f:P.f,e:P.e};if(mn){c.__f={};for(let g of c.groups)c.__f[g]=g===P.g?"green":"red"}}'
# регулювальник — у 30%%, лише де учень їде прямо чи праворуч (жест «руки в сторони»)
'let rc=F?[]:cand.filter(id=>mv[id]==="straight"||mv[id]==="right");if(rc.length&&Math.random()<.3){let id=rc[Math.floor(Math.random()*rc.length)];C[id]={mode:"reg",pg:pg[id].g,f:pg[id].f,e:pg[id].e}}'
# пішохідні світлофори впритул до перехрестя вимикаються разом з ним
'for(let id in Object.assign({},C)){let q=C[id];for(let f of q.e.features)f.kind==="signal"&&f.ctrl&&f.ctrl!==id&&!C[f.ctrl]&&Math.abs(f.stop-q.f.stop)<25&&(C[f.ctrl]={mode:"dark",e:q.e,f})}'
# при непрацюючому/вимкненому світлофорі пішоходи не отримують «зелений» (щоб ШІ не наїжджав)
'for(let id in C)C[id].mode!=="reg"&&N.controllers.get(id)&&(N.controllers.get(id).__noPed=1);'
'return m.__ctl=C}'
'function CtM(m,id){let C=CtInit(m);return C&&C[id]?C[id].mode:null}'
# учень на другорядній: помилка, якщо виїхав, коли поперечний рух іде (у нього «внутрішній» зелений) і є близькі машини
'function CtY(m,l){let C=CtInit(m),q=C&&C[l.ctrl];if(!q||q.main)return;let h=m.light(l.ctrl,l.group);if(!f2(h)&&h!=="yellow")return;'
'let busy=m.traffic&&m.traffic.cars.some(c=>{if(c.kind!=="car"||c.v<1.2||!c.legs)return!1;let L=c.legs[c.leg];if(!L)return!1;let ed=L.kind==="lane"?L.edge:null,s=ed?L.s0+c.s:1/0;if(!ed){let P=c.legs[c.leg-1];ed=P&&P.kind==="lane"?P.edge:null}if(!ed||!ed.features)return!1;'
'let f=ed.features.find(x=>x.kind==="signal"&&x.ctrl===l.ctrl&&x.group!==l.group);if(!f)return!1;return s===1/0?Math.hypot(c.x-m.x,c.z-m.z)<30:f.stop-s>-2&&f.stop-s<40});busy&&m.fault("giveWayMain")}'
'function CtStep(m){let C=CtInit(m);if(!C||m.mode!=="edge"||!m.edge)return;for(let id in C){let q=C[id];if(q.mode==="dark"||q.e!==m.edge)continue;let d=q.f.stop-m.s;if(d<0||d>130)continue;'
'm.hint("ct:"+id,q.mode==="reg"?"%s":q.main?"%s":"%s")}}'
# лампи: «не працює» — миготливий жовтий (пішохідні вимкнені), регулювальник — усе вимкнено
'function CtL(Z,e1,X,s1){let M=Z.__ctl;if(!M)return!1;let cm;if(e1.ped){let c=Z.net&&Z.net.crossings&&Z.net.crossings.get(e1.crossing);cm=c&&M[c.ctrl]}else cm=M[e1.ctrl];if(!cm)return!1;let fy=cm.mode==="off"&&!e1.ped,J=fy?"fy"+X:"off";J!==e1.state&&(e1.state=J,s1(e1,!1,fy&&X,!1));return!0}'
# фігура регулювальника: жилет, кашкет, жезл; руки на шарнірах у плечах
'function CtMesh(){let g=new ve,M=c=>new De({color:c,flatShading:!0}),A=(p,geo,mat,x,y,z)=>{let o=new J1(geo,mat);return o.position.set(x,y,z),o.castShadow=!0,p.add(o),o},dk=M(0x1f2a44);'
'A(g,new Ce(.17,.85,.2),dk,-.11,.43,0),A(g,new Ce(.17,.85,.2),dk,.11,.43,0),A(g,new Ce(.46,.62,.26),M(0xc8f000),0,1.16,0),A(g,new Ce(.47,.08,.27),M(0xd8d8d8),0,1.1,0),A(g,new Ce(.24,.26,.24),M(0xe0b090),0,1.62,0),A(g,new Ce(.3,.1,.32),M(0xffffff),0,1.79,.02);'
'let arm=x=>{let pv=new ve;pv.position.set(x,1.43,0),g.add(pv),A(pv,new Ce(.12,.62,.13),dk,0,-.3,0);return pv},la=arm(-.29),ra=arm(.29);A(ra,new Ce(.05,.5,.05),M(0xffffff),0,-.75,0);return{g,la,ra,seen:0}}'
)%(esc("Не надано дорогу транспорту, що рухається головною дорогою (світлофор не працює, ПДР 16.11)"),
 esc("Попереду регулювальник: його сигнали мають перевагу над світлофором і знаками. Боком до вас — можна прямо й праворуч; грудьми чи спиною — стоп; рука вгору — стоп усім."),
 esc("Світлофор не працює (миготливий жовтий) — ви на головній дорозі, але будьте уважні."),
 esc("Світлофор не працює (миготливий жовтий) — знак «Дати дорогу»: пропустіть транспорт на головній дорозі."))
rep('var DnK="traffic.density"',CT+'var DnK="traffic.density"')
rep('EmStep(this,t)','EmStep(this,t),CtStep(this)')
rep('let h=this.light(l.ctrl,l.group);if(f2(h))this.fault("redLight");else if(h==="yellow"){',
 'let h=this.light(l.ctrl,l.group),cm_=CtM(this,l.ctrl);if(cm_==="off"||cm_==="dark")cm_==="off"&&CtY(this,l);else if(f2(h))this.fault("redLight",cm_==="reg"?"%s":void 0);else if(h==="yellow"){'%esc("Проїзд на заборонний сигнал регулювальника (ПДР 8.8)"))
rep('for(let e1 of G)if(e1.ped){let n1=Z.pedLight(e1.crossing)==="walk"','for(let e1 of G){if(CtL(Z,e1,X,s1))continue;if(e1.ped){let n1=Z.pedLight(e1.crossing)==="walk"')
rep('n1==="green"||n1==="greenBlink"&&X)}}}}function nS(','n1==="green"||n1==="greenBlink"&&X)}}}}}function nS(')
# рендер регулювальника: зелений для учня — боком, червоний — грудьми, жовтий — рука вгору
rep('this.cars.forEach(this.dropCar);{let L=e.__em',
 'this.cars.forEach(this.dropCar);{let C=e.__ctl;if(C)for(let id in C){let q=C[id];if(q.mode!=="reg")continue;if(!this.ctM){this.ctM=CtMesh(),this.group.add(this.ctM.g);let ed=q.e,p=e.net.pose(ed,Math.max(0,q.f.stop-1),ed.n*ed.W+1.9);this.ctM.g.position.set(p.x,.14,p.z),this.ctM.a=p.a}'
 'let h=e.light(id,q.pg),R=this.ctM,ga=h==="green"||h==="greenBlink",up=h==="yellow"||h==="redYellow";R.g.rotation.y=-R.a+(ga?Math.PI/2:0);R.la.rotation.z=ga?-Math.PI/2:0;R.ra.rotation.z=up?Math.PI:ga?Math.PI/2:0;R.seen=1}'
 'this.ctM&&(!C||!Object.values(C).some(q=>q.mode==="reg"))&&(this.group.remove(this.ctM.g),this.ctM=null)}{let L=e.__em')
# ---- 10. Ситуації в меню (ні/інколи/завжди) і пояснення помилок ----
import os
INC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'explain.inc'),encoding='utf8').read()
rep('var DnK="traffic.density"','\n'+esc(INC)+'\nvar DnK="traffic.density"')
rep('E||(E=m.__em={next:m.t+40+Math.random()*140,','E||(E=m.__em={next:m.t+(Sit.em>1?15+Math.random()*20:40+Math.random()*140),')
rep('if(!E.list.length){if(E.cnt>=2||','if(!E.list.length){if(!Sit.em||E.cnt>=(Sit.em>1?3:2)||')
rep('E.next=m.t+120+Math.random()*120','E.next=m.t+(Sit.em>1?60+Math.random()*40:120+Math.random()*120)')
rep('if(!F&&cand.length&&Math.random()<.4)','if(!F&&cand.length&&Sit.off&&(Sit.off>1||Math.random()<.4))')
rep('if(rc.length&&Math.random()<.3)','if(rc.length&&Sit.reg&&(Sit.reg>1||Math.random()<.3))')
rep('for(let t of r.faults){let n=document.createElement("li");n.textContent=`${g0(t.t)} \\u2014 ${t.message}${t.severity==="serious"?" (\\u0433\\u0440\\u0443\\u0431\\u0430)":""}`,e.appendChild(n)}',
 'ExSeen=new Set;for(let t of r.faults){let n=document.createElement("li");ExF(n,t),e.appendChild(n)}')
rep('DnA(),K5()})}','DnA(),K5()})}DnA();SitUI();')
# зона симуляції машин при густому трафіку: поява 175–240 м (поза видимістю ≤170 м), зникнення далі 300 м — щоб не гальмував телефон
# ---- 11. Справжні ×10: знімаємо обмеження спавну (відстань між машинами, кількість спроб, бічні виїзди) ----
rep('for(let l of this.cars)if(Math.hypot(l.x-a.x,l.z-a.z)<(l.kind==="car"?16:25))return!1','for(let l of this.cars)if(Math.hypot(l.x-a.x,l.z-a.z)<(l.kind==="car"?Math.max(7,16/Math.sqrt(Math.max(1,DnF))):25))return!1')
rep('for(let n=0;n<6;n++){let s=this.rng.pick(this.streetEdges)','for(let n=0,N_=Math.round(6*Math.max(1,DnF));n<N_;n++){let s=this.rng.pick(this.streetEdges)')
rep('this.sideT=this.rng.range(this.cfg.turners.sideSpawnInterval[0],this.cfg.turners.sideSpawnInterval[1])*.6','this.sideT=this.rng.range(this.cfg.turners.sideSpawnInterval[0],this.cfg.turners.sideSpawnInterval[1])*.6/Math.sqrt(Math.max(1,DnF))')
# продуктивність при густому трафіку: машини позаду не можуть бути «лідером»; лідер перераховується через кадр (між кадрами — екстраполяція)
rep('b=(a3+10)*(a3+10);for(let P of n){if(P.id===e.id)continue;let x=P.box.x-e.x,_=P.box.z-e.z;if(x*x+_*_>b)continue;','b=(a3+10)*(a3+10),fw_=DnF>1.5,sa_=Math.sin(e.a),ca_=Math.cos(e.a);for(let P of n){if(P.id===e.id)continue;let x=P.box.x-e.x,_=P.box.z-e.z;if(x*x+_*_>b||fw_&&x*sa_-_*ca_<-10)continue;')
rep('step(e,t,n,s,i=[],a=null,o=()=>!1){var u;this.t=e,this.extra=i,this.playerStops=o,this.spawn(t,n);','step(e,t,n,s,i=[],a=null,o=()=>!1){var u;this.fr_=(this.fr_|0)+1,this.t=e,this.extra=i,this.playerStops=o,this.spawn(t,n);')
rep('let g=this.leader(c,e,l,n,s),S=c.v-g.v','let g=DnF>1.5&&c.__lg&&(c.id+this.fr_)%2?(c.__lg.gap=Math.max(.1,c.__lg.gap-(c.v-c.__lg.v)*t),c.__lg):c.__lg=this.leader(c,e,l,n,s),S=c.v-g.v')
# лише в новому (графовому) движку — друге входження; старий (маршрут 7) має іншу систему кутів
_o='inLane(e,t,n,s,i,a){let o=e.legs[e.leg],l=null,d=1/0;for(let h of t){if(h.id===e.id||!a(h)||Math.abs(h.box.z-e.z)>i+20||Math.abs(h.box.x-e.x)>i+20)continue;'
assert s.count(_o)==2
_k=s.find(_o,s.find(_o)+1)
s=s[:_k]+'inLane(e,t,n,s,i,a){let o=e.legs[e.leg],l=null,d=1/0,fw_=DnF>1.5,sa_=Math.sin(e.a),ca_=Math.cos(e.a),bk_=Math.min(0,s)-15;for(let h of t){if(h.id===e.id||!a(h)||Math.abs(h.box.z-e.z)>i+20||Math.abs(h.box.x-e.x)>i+20||fw_&&(h.box.x-e.x)*sa_-(h.box.z-e.z)*ca_<bk_)continue;'+s[_k+len(_o):]
# рішення про перестроювання — через кадр (лише рішення; сам рух лишається щокадровим)
rep('if(c.kind!=="car")continue;this.laneLogic(c,t,l,d);','if(c.kind!=="car")continue;(!(DnF>1.5)||(c.id+this.fr_)%2===0)&&this.laneLogic(c,DnF>1.5?2*t:t,l,d);')
# dbg: доступ до моделей для скріншотів
rep('{let L=e.__em?e.__em.list','DbgF_&&!window.__tg&&(window.__tg=this.group,window.__mdl={EmMesh,BusM_});{let L=e.__em?e.__em.list')

# 36. Хвиля 2: зони «Діти» 30 км/год, повтор небезпечного моменту, парктронік
W2JS=r"""function KdH_(t){let h=2166136261;for(let i=0;i<t.length;i++)h=Math.imul(h^t.charCodeAt(i),16777619);return(h>>>0)/4294967296}
// точка й курс на осьовій ребра на відстані s
function KdP_(e,s){let P=e.ref&&(e.ref.pts||e.ref);if(!Array.isArray(P)||P.length<2)return null;let acc=0;for(let i=1;i<P.length;i++){let a=P[i-1],b=P[i],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(acc+L>=s||i===P.length-1){let u=L?Math.min(1,Math.max(0,(s-acc)/L)):0,dx=(b[0]-a[0])/(L||1),dz=(b[1]-a[1])/(L||1),w=(e.median||0)+(e.lanes||1)*(e.laneWidth||3.5)+.7;return{x:a[0]+dx*L*u-dz*w,z:a[1]+dz*L*u+dx*w,a:Math.atan2(dx,-dz)}}acc+=L}return null}
// зони біля шкіл/дитсадків: детерміновано 1–2 на маршрут, на довгих вулицях без власних обмежень
function KdZ_(D){if(!D||D.__kd||!D.edges)return;D.__kd=1;let C=D.edges.filter(e=>e.kind==="street"&&e.length>=600&&!(e.speedZones&&e.speedZones.length)&&(e.speedKmh||50)>30).sort((a,b)=>KdH_(D.id+a.id)-KdH_(D.id+b.id)).slice(0,2);
for(let e of C){let s0=Math.round(e.length*(.3+KdH_(e.id)*.3)),s1=s0+220;if(s1>e.length-40)continue;let near=(e.features||[]).some(f=>f.s>s0-35&&f.s<s0+5||f.s>s1-5&&f.s<s1+25);if(near)continue;
e.speedZones=(e.speedZones||[]).concat([[s0,s1,30]]),e.kidsZ=[s0,s1];let p1=KdP_(e,s0-6),p2=KdP_(e,s0),p3=KdP_(e,s1);p1&&D.signs.push({kind:"kids",edge:e.id,s:s0-6,x:p1.x,z:p1.z,a:p1.a}),p2&&D.signs.push({kind:"speed",v:30,was:e.speedKmh||50,edge:e.id,s:s0,x:p2.x,z:p2.z,a:p2.a}),p3&&D.signs.push({kind:"speedEnd",v:e.speedKmh||50,was:30,edge:e.id,s:s1,x:p3.x,z:p3.z,a:p3.a})}}
var RpS_={m:null,fr:[],acc:0,last:null,nf:0,on:!1,bt:0};
function RpRec_(m,dt){let R=RpS_;if(R.m!==m||m.t<R.lt-.5)R.m=m,R.fr=[],R.last=null,R.nf=0,R.acc=0;R.lt=m.t;if(R.on||m.result&&R.nf===m.faults.length)return;R.acc+=dt;if(R.acc>=.1&&!m.result){R.acc=0;let c=[];for(let o of m.traffic.cars)c.push([o,o.x,o.z,o.a]);R.fr.push({x:m.x,z:m.z,a:m.a,v:m.v,c});R.fr.length>80&&R.fr.shift()}
if(m.faults.length>R.nf){for(let i=R.nf;i<m.faults.length;i++){let f=m.faults[i];(f.severity==="serious"||f.code==="crash"||f.code==="pedestrianHit"||f.code==="oncomingYield"||f.code==="busYield"||f.code==="emergencyYield")&&(R.last={fr:R.fr.slice(-60),msg:f.message,t:m.t},R.bt=performance.now()+9e3)}R.nf=m.faults.length}}
// програвання: пауза, позиції з запису, потім відновлення стану
function RpPlay_(){let R=RpS_,m=E1;if(!m||!R.last||R.on||!R.last.fr.length)return;let F=R.last.fr,sv={x:m.x,z:m.z,a:m.a,v:m.v,c:m.traffic.cars.map(o=>[o,o.x,o.z,o.a])},ph=h3,res=document.getElementById("result"),rh=res&&res.hidden;R.on=!0,h3=!0,res&&(res.hidden=!0);let lb=document.createElement("div");lb.className="rpl_",lb.textContent="\u23EA "+R.last.msg;document.body.appendChild(lb);let i=0,t0=performance.now();
let st=()=>{let k=Math.min(F.length-1,Math.floor((performance.now()-t0)/1e3*10*.6));let f=F[k];m.x=f.x,m.z=f.z,m.a=f.a,m.v=f.v;for(let q of f.c)q[0].x=q[1],q[0].z=q[2],q[0].a=q[3];if(k<F.length-1&&R.on)requestAnimationFrame(st);else setTimeout(()=>{m.x=sv.x,m.z=sv.z,m.a=sv.a,m.v=sv.v;for(let q of sv.c)q[0].x=q[1],q[0].z=q[2],q[0].a=q[3];h3=ph,res&&(res.hidden=rh),lb.remove(),R.on=!1},700)};st()}
var PkT_=0;
var W2T_=0;function W2U_(){let m=E1;if(!m||I1)return;let n_=performance.now(),dt_=W2T_?Math.min(.25,(n_-W2T_)/1e3):0;W2T_=n_;h3||RpRec_(m,dt_);
let b=document.getElementById("rpb_");if(b){let sh=!!RpS_.last&&!RpS_.on&&(m.result?!document.getElementById("result").hidden:performance.now()<RpS_.bt);b.hidden=!sh;b.classList.toggle("inres_",!!m.result)}
if(m.mode==="edge"&&m.edge&&m.edge.data&&m.edge.data.kidsZ){let z=m.edge.data.kidsZ,d=z[0]-m.s;d>0&&d<70&&m.hint("kids:"+m.edge.id+":"+z[0],"\u041E\u0431\u0435\u0440\u0435\u0436\u043D\u043E, \u0434\u0456\u0442\u0438! \u041F\u043E\u043F\u0435\u0440\u0435\u0434\u0443 \u0437\u043E\u043D\u0430 30 \u043A\u043C/\u0433\u043E\u0434.")}
// парктронік: на малій швидкості — сигнал, частішає ближче до перешкоди
if(!m.result&&!h3&&Math.abs(m.v)<3&&D2.ctx&&!D2.muted&&localStorage.getItem("trainer.park")!=="0"){let fx=Math.sin(m.a),fz=-Math.cos(m.a),hl=(m.cfg.car.length||4.4)/2,best=9;for(let o of m.traffic.cars){let dx=o.x-m.x,dz=o.z-m.z,al=dx*fx+dz*fz,lat=Math.abs(-dx*fz+dz*fx);if(lat>2.2||Math.abs(al)>12)continue;let gap=Math.abs(al)-hl-(o.len||4.4)/2;(m.v>=-.05?al>0:al<0)&&gap<best&&(best=gap)}
if(best<1.6){let n=performance.now(),iv=best<.35?120:150+best*260;n>PkT_&&(D2.tone(best<.35?2400:2000,.07,"square",.05),PkT_=n+iv)}}}
setTimeout(function(){let st=document.getElementById("stage")||document.body;if(!document.getElementById("rpb_")){let b=document.createElement("button");b.id="rpb_",b.className="rpb_",b.hidden=!0,b.textContent="\u23EA \u041F\u043E\u0432\u0442\u043E\u0440 \u043C\u043E\u043C\u0435\u043D\u0442\u0443",b.setAttribute("data-testid","replay"),b.addEventListener("click",RpPlay_),document.body.appendChild(b)}window.addEventListener("keydown",e=>{e.code==="KeyR"&&!e.repeat&&RpPlay_()});DbgF_&&(window.__rp=RpS_)},0);
"""
rep('function AsW_(u){',W2JS+'function AsW_(u){')
rep('for(let s of x.signs)D.signs.push(s);','for(let s of x.signs)D.signs.push(s);KdZ_(D);')
rep('W1U_()}','W1U_(),W2U_()}')


# 37. Хвиля 3: таксі (шашка на даху, зупинки з аварійкою), аварійка й клаксон для учня
W3JS=r"""var HzOn_=!1;
function TxA_(h,d,g,S,mo){if(g||S||mo||d.bus||d.kind!=="car"||d.id%9!==4)return;try{let b=new m3().setFromObject(h.group),sy=h.group.scale.y||1,y=(b.max.y-h.group.position.y)/sy,cap=new J1(new Ce(.62,.2,.32),new be({color:16764928})),t1=new J1(new y2(.56,.16),EmTx_("TAXI","#ffc800","#111111",112,32)),t2=t1.clone();cap.position.set(0,y+.1/sy,-.15/sy),cap.scale.set(1/(h.group.scale.x||1),1/sy,1/(h.group.scale.z||1)),t1.position.set(0,0,.165),t2.position.set(0,0,-.165),t2.rotation.y=Math.PI,cap.add(t1,t2),h.group.add(cap),d.taxi=1}catch(z){}}
// таксі іноді зупиняється в правому ряду з аварійкою (посадка пасажира)
function TxStep_(m,dt){if(m.result||!m.traffic||!m.traffic.cars)return;let T=m.__tx||(m.__tx={next:m.t+15+Math.random()*30,car:null});if(T.car){let c=T.car;if(!m.traffic.cars.includes(c)){T.car=null;return}c.v=0,c.braking=!0,c.hazard=!0;if(m.t>T.end)c.hazard=!1,c.braking=!1,T.car=null,T.next=m.t+40+Math.random()*60;return}
if(m.t<T.next)return;for(let c of m.traffic.cars){if(!c.taxi||c.kind!=="car")continue;let lg=c.legs&&c.legs[c.leg];if(!lg||lg.kind!=="lane"||!lg.edge||lg.lane!==lg.edge.n-1)continue;let dx=c.x-m.x,dz=c.z-m.z,ds=Math.hypot(dx,dz),fw=dx*Math.sin(m.a)-dz*Math.cos(m.a);if(ds<35||ds>110||fw<20)continue;let rem=lg.edge.length-c.s;if(rem<60||c.s<30)continue;T.car=c,T.end=m.t+7+Math.random()*6;break}T.car||(T.next=m.t+5)}
function HzT_(){HzOn_=!HzOn_;let b=document.getElementById("hz_");b&&b.classList.toggle("armed",HzOn_)}
setTimeout(function(){let r=document.getElementById("faults");if(r&&!document.getElementById("hz_")){let mk=(id,t,l,f)=>{let b=document.createElement("button");b.className="mini",b.id=id,b.textContent=t,b.setAttribute("aria-label",l),b.setAttribute("data-testid",id),b.addEventListener("click",f);return b};let s=document.getElementById("sound");s&&s.before(mk("hz_","\u26A0\uFE0E","\u0410\u0432\u0430\u0440\u0456\u0439\u043A\u0430 (Z)",HzT_),mk("hrn_","\uD83D\uDCEF","\u041A\u043B\u0430\u043A\u0441\u043E\u043D (H)",HrnP_))}window.addEventListener("keydown",e=>{e.code==="KeyZ"&&!e.repeat&&HzT_()})},0);
"""
rep('function AsW_(u){',W3JS+'function AsW_(u){')
rep('g&&DoorA_(h,d)}','g&&DoorA_(h,d),TxA_(h,d,g,S,mo_)}')
rep('this.player.setSig(l.sig,Math.floor(l.sigT*3)%2===0)','HzOn_?this.player.setSig(0,Math.floor(performance.now()/333)%2===0,!0):this.player.setSig(l.sig,Math.floor(l.sigT*3)%2===0)')
rep('BusStep(this,t)','BusStep(this,t),TxStep_(this,t)')


# 38. Хвиля 4: дальнє світло (помилка, якщо засліпити зустрічного), авто виїжджає з парковки, пішоходи з собаками й візками
W4JS=r"""var HbOn_=!1,W4S_={m:null};Un.severity.highBeam="minor";Xn.highBeam="\u041D\u0435 \u043F\u0435\u0440\u0435\u043C\u043A\u043D\u0443\u043B\u0438 \u0434\u0430\u043B\u044C\u043D\u0454 \u0441\u0432\u0456\u0442\u043B\u043E \u043D\u0430 \u0431\u043B\u0438\u0436\u043D\u0454 \u043F\u0435\u0440\u0435\u0434 \u0437\u0443\u0441\u0442\u0440\u0456\u0447\u043D\u0438\u043C";
function HbL_(){let b=document.getElementById("hib_");b&&(b.textContent="\u0414\u0430\u043B\u044C\u043D\u0454: "+(HbOn_?"\u0423\u0432\u0456\u043C\u043A":"\u0412\u0438\u043C\u043A"),b.classList.toggle("armed",HbOn_))}
function HbT_(){HbOn_=!HbOn_,HbOn_&&!HlOn_&&(HlOn_=!0,HlL_()),HbL_()}
// світлова пляма фар: дальнє — довша й ширша
function HbV_(pl){let pm=pl&&pl.poolM;if(!pm)return;pm.__z0==null&&(pm.__z0=pm.position.z,pm.__L=pm.geometry&&pm.geometry.parameters&&pm.geometry.parameters.height||10);let on=HbOn_&&HlOn_;pm.scale.set(on?1.2:1,on?2:1,1),pm.position.z=on?pm.__z0-pm.__L*.5:pm.__z0}
function W4U_(){let m=E1;if(!m||I1)return;let S=W4S_;if(S.m!==m)S.m=m,S.hbT=-99,S.po=null,S.poN=m.t+30+Math.random()*40;
// дальнє: зустрічне авто попереду ближче 250 м уночі/в сутінках
if(HbOn_&&HlOn_&&(X2==="evening"||X2==="night")&&!m.result&&m.t-S.hbT>20){let fx=Math.sin(m.a),fz=-Math.cos(m.a);for(let c of m.traffic.cars){if(c.kind!=="car"&&c.kind!=="bus")continue;let dx=c.x-m.x,dz=c.z-m.z,al=dx*fx+dz*fz,lat=Math.abs(-dx*fz+dz*fx),da=Math.abs(((c.a-m.a)%(2*Math.PI)+3*Math.PI)%(2*Math.PI)-Math.PI);if(al>8&&al<250&&lat<14&&da<.6){S.hbT=m.t;i4==="exam"?m.fault("highBeam"):m.hint("hb:"+Math.floor(m.t/20),"\u0417\u0443\u0441\u0442\u0440\u0456\u0447\u043D\u0435 \u0430\u0432\u0442\u043E \u2014 \u043F\u0435\u0440\u0435\u043C\u043A\u043D\u0456\u0442\u044C\u0441\u044F \u043D\u0430 \u0431\u043B\u0438\u0436\u043D\u0454 \u0441\u0432\u0456\u0442\u043B\u043E (\u043A\u043B\u0430\u0432\u0456\u0448\u0430 B).");break}}}
// припарковане авто вмикає лівий покажчик і трохи виїжджає
let P=S.po;if(P){let c=P.c,fx=Math.sin(m.a),fz=-Math.cos(m.a),al=(c.x-m.x)*fx+(c.z-m.z)*fz;if(!m.traffic.cars.includes(c)||m.result){S.po=null;return}P.k=Math.min(1,P.k+1/120);c.x=P.x0+P.ox*P.k*.6,c.z=P.z0+P.oz*P.k*.6,c.turn=al>-6?-1:0;if(al<-25)S.po=null,S.poN=m.t+60+Math.random()*60}
else if(m.t>S.poN&&m.mode==="edge"&&!m.result){let fx=Math.sin(m.a),fz=-Math.cos(m.a),rx=Math.cos(m.a),rz=Math.sin(m.a),best=null;for(let c of m.traffic.cars){if(c.kind!=="parked")continue;let dx=c.x-m.x,dz=c.z-m.z,al=dx*fx+dz*fz,lat=dx*rx+dz*rz,da=Math.abs(((c.a-m.a)%(2*Math.PI)+3*Math.PI)%(2*Math.PI)-Math.PI);if(al>35&&al<75&&lat>2.2&&lat<6&&(da<.35||da>Math.PI-.35)&&(!best||al<best.al))best={c,al}}
if(best){let c=best.c;c.po_=1,S.po={c,k:0,x0:c.x,z0:c.z,ox:-rx,oz:-rz},m.hint("po:"+Math.floor(m.t),"\u041F\u0440\u0438\u043F\u0430\u0440\u043A\u043E\u0432\u0430\u043D\u0435 \u0430\u0432\u0442\u043E \u0432\u0438\u0457\u0436\u0434\u0436\u0430\u0454 \u2014 \u0431\u0443\u0434\u044C\u0442\u0435 \u0443\u0432\u0430\u0436\u043D\u0456, \u0437\u0431\u0430\u0432\u0442\u0435 \u0448\u0432\u0438\u0434\u043A\u0456\u0441\u0442\u044C.")}else S.poN=m.t+6}}
// собаки на повідку й дитячі візки біля частини пішоходів
var PdX_S={};function PdX_(R,e,rad){let S=PdX_S;if(!S.d){let mk=(geo,col)=>{let q=new k2(geo,new De({color:col,flatShading:!0}),60);return q.frustumCulled=!1,q.count=0,R.group.add(q),q};S.d=mk(new Ce(.2,.24,.55),9127187),S.h=mk(new Ce(.16,.17,.2),7032873),S.s=mk(new Ce(.48,.42,.72),2771562),S.w=mk(new Ce(.5,.18,.62),1118481),S.b=mk(new Ce(.46,.04,.04),2236962),S.m=new T1}
let i=e.player,r2=rad*rad,n=0,k=0,M=S.m,put=(q,j,x,y,z,a)=>{M.makeRotationY(-a),M.setPosition(x,y,z),q.setMatrixAt(j,M)};for(let h of e.peds.list){if(!(h.speed>.05))continue;let dx=h.x-i.x,dz=h.z-i.z;if(dx*dx+dz*dz>r2)continue;let id=typeof h.id==="number"?h.id:0,fx=Math.sin(h.a),fz=-Math.cos(h.a),rx=Math.cos(h.a),rz=Math.sin(h.a);
if(id%7===3&&n<60){let x=h.x+fx*.7+rx*.45,z=h.z+fz*.7+rz*.45,b=Math.sin(e.t*12+id)*.03;put(S.d,n,x,.32+b,z,h.a),put(S.h,n,x+fx*.33,.5+b,z+fz*.33,h.a),n++}
else if(id%11===5&&k<60){let x=h.x+fx*.75,z=h.z+fz*.75;put(S.s,k,x,.62,z,h.a),put(S.w,k,x,.2,z,h.a),put(S.b,k,h.x+fx*.4,1,h.z+fz*.4,h.a),k++}}
for(let q of[S.d,S.h])q.count=n,q.instanceMatrix.needsUpdate=!0;for(let q of[S.s,S.w,S.b])q.count=k,q.instanceMatrix.needsUpdate=!0;DbgF_&&(window.__pdx=[n,k])}
setTimeout(function(){let l=document.getElementById("lights");if(l&&!document.getElementById("hib_")){let b=document.createElement("button");b.className="mini",b.id="hib_",b.setAttribute("aria-label","\u0414\u0430\u043B\u044C\u043D\u0454 \u0441\u0432\u0456\u0442\u043B\u043E (B)"),b.addEventListener("click",HbT_),l.after(b),HbL_()}window.addEventListener("keydown",e=>{e.code==="KeyB"&&!e.repeat&&HbT_()})},0);
"""
rep('function AsW_(u){',W4JS+'function AsW_(u){')
rep('d.kind!=="parked"&&h.setSig(d.turn,s,d.hazard)','(d.kind!=="parked"||d.po_)&&h.setSig(d.turn,s,d.hazard)')
rep('this.crowd.update(e,i.ped)','this.crowd.update(e,i.ped),PdX_(this,e,i.ped)')
rep('this.player.setNight(HlOn_,!1),','this.player.setNight(HlOn_,!1),HbV_(this.player),')
rep('W1U_(),W2U_()}','W1U_(),W2U_(),W4U_()}')


# 39. Хвиля 5: ремонт дороги (конуси, знак 1.25, закрита права смуга), двірники в кабіні під час дощу/снігу
W5JS=r"""var RwS_=null,RwM_=null;
function RwTx_(){if(RwTx_.t)return RwTx_.t;let cv=document.createElement("canvas");cv.width=cv.height=128;let c=cv.getContext("2d");c.lineJoin="round",c.fillStyle="#fff",c.strokeStyle="#d21f1f",c.lineWidth=12,c.beginPath(),c.moveTo(64,10),c.lineTo(120,112),c.lineTo(8,112),c.closePath(),c.fill(),c.stroke(),c.fillStyle="#111",c.beginPath(),c.arc(58,52,7,0,7),c.fill(),c.save(),c.translate(58,62),c.rotate(.35),c.fillRect(-5,0,10,26),c.restore(),c.fillRect(70,70,6,26),c.beginPath(),c.moveTo(40,98),c.lineTo(86,98),c.lineTo(74,86),c.closePath(),c.fill();let t=new i3(cv);return t.colorSpace="srgb",RwTx_.t=new be({map:t,transparent:!0,toneMapped:!1})}
function RwRun_(m,e,rem,H){if(e.n<2||rem<300)return!1;let R=e.n-1,s=m.s+150,len=18,O=EvStatic_(m,e,R,s,0);O.len=len,O.rw_=1,O.hazard=!1,m.traffic.cars.push(O);let g=new ve,dR=m.net.laneD(e,R),W=e.W||3.5,cm=new De({color:16737826,flatShading:!0}),wm=new be({color:15790320}),cg=new Ye(.03,.17,.55,10),wg=new Ye(.1,.13,.09,10),cone=(ss,dd)=>{let p=m.net.pose(e,ss,dd),c=new J1(cg,cm);c.position.set(p.x,.3,p.z),g.add(c);let w=new J1(wg,wm);w.position.set(p.x,.36,p.z),g.add(w)};
// звуження: конуси навскіс від краю смуги до її лівої межі, далі вздовж
for(let k=0;k<=6;k++){let u=k/6;cone(s-len/2-24+u*24,dR+W*.5-u*W*.9)}for(let t=0;t<=len+4;t+=3)cone(s-len/2+t,dR-W*.42);
{let p=m.net.pose(e,s-2,dR),b=new J1(new Ce(W*.8,.5,.12),new De({color:16777215})),b2=new J1(new Ce(W*.8,.14,.13),new De({color:14031391}));b.position.set(p.x,.5,p.z),b.rotation.y=-p.a,b2.position.set(p.x,.55,p.z),b2.rotation.y=-p.a,g.add(b,b2);let k1=new J1(new Ce(1.2,.25,1.8),new De({color:4210752}));let p2=m.net.pose(e,s+3,dR);k1.position.set(p2.x,.15,p2.z),k1.rotation.y=-p2.a,g.add(k1)}
{let p=m.net.pose(e,s-len/2-70,e.n*W+.9),pl=new J1(new Ce(.08,2.4,.08),new De({color:9474192}));pl.position.set(p.x,1.2,p.z),g.add(pl);let sg=new J1(new y2(.8,.8),RwTx_());sg.position.set(p.x,2.2,p.z),sg.rotation.y=-p.a+Math.PI,g.add(sg)}
ge.add(g),RwS_={m,e,id:O.id,g,s0:s-len/2-30,s1:s+len/2+2};H("\u041F\u043E\u043F\u0435\u0440\u0435\u0434\u0443 \u0434\u043E\u0440\u043E\u0436\u043D\u0456 \u0440\u043E\u0431\u043E\u0442\u0438 \u2014 \u043F\u0440\u0430\u0432\u0430 \u0441\u043C\u0443\u0433\u0430 \u0437\u0430\u043A\u0440\u0438\u0442\u0430. \u0417\u0430\u0432\u0447\u0430\u0441\u043D\u043E \u043F\u0435\u0440\u0435\u0441\u0442\u0440\u043E\u0439\u0442\u0435\u0441\u044F \u043B\u0456\u0432\u043E\u0440\u0443\u0447.");return!0}
// двірники: накладка лише в кабіні під час дощу чи снігу
var WpT_=0;function W5U_(){let m=E1,Z=RwS_;if(Z&&(Z.m!==m||!m||m.edge!==Z.e&&m.mode==="edge"&&(m.edge?.id!==Z.e.id))){ge.remove(Z.g),Z.m&&Z.m.traffic&&(Z.m.traffic.cars=Z.m.traffic.cars.filter(c=>c.id!==Z.id)),RwS_=null}
let w=document.getElementById("wip_");if(!w){w=document.createElement("div"),w.id="wip_",w.innerHTML='<i class="wb_ l_"></i><i class="wb_ r_"></i>',(document.getElementById("stage")||document.body).appendChild(w)}let on=!!m&&!I1&&j2==="cockpit"&&(n2==="rain"||n2==="snow");w.classList.toggle("on_",on)}
"""
rep('function AsW_(u){',W5JS+'function AsW_(u){')
rep('if(k==="acc"){','if(k==="work")return RwRun_(m,e,rem,H);if(k==="acc"){')
rep('"slow","acc","kid","slip","blind","moto","dusk"','"slow","acc","kid","slip","blind","moto","dusk","work"')
rep('h.group.visible=f*f+u*u<i.car*i.car','h.group.visible=!d.rw_&&f*f+u*u<i.car*i.car')
rep('W1U_(),W2U_(),W4U_()}','W1U_(),W2U_(),W4U_(),W5U_()}')


# 40. Антизатор: голова черги, що стоїть понад 60 с (будь-яке авто — понад 120 с), тихо зникає подалі від учня
JAMJS=r"""function JamStep_(m,dt){if(m.result||!m.traffic||!m.traffic.cars||!(dt>0))return;let rm=null;for(let c of m.traffic.cars){if(c.kind==="parked"||c.kind==="broken"||c.bus||c.rw_||c.tri_)continue;if(Math.abs(c.v||0)<.1){c.jt_=(c.jt_||0)+dt;let lim=c.leadId<0?60:120;if(c.jt_>lim&&Math.hypot(c.x-m.x,c.z-m.z)>25)(rm||(rm=new Set)).add(c.id)}else c.jt_=0}
rm&&(m.traffic.cars=m.traffic.cars.filter(c=>!rm.has(c.id)),DbgF_&&(window.__jam=(window.__jam||0)+rm.size))}
"""
rep('function AsW_(u){',JAMJS+'function AsW_(u){')
rep('BusStep(this,t),TxStep_(this,t)','BusStep(this,t),TxStep_(this,t),JamStep_(this,t)')


# 41. Хвиля 6: камери контролю швидкості (1–2 на маршрут): знак за 150 м, стовп з камерою, спалах при перевищенні
W6JS=r"""function CamZ_(D,m){let R=[],ids=new Set((m.steps||[]).filter(x=>x.kind==="edge"&&x.edge).map(x=>typeof x.edge==="object"?x.edge.id:x.edge));D.__cams=R;let C=D.edges.filter(e=>ids.has(e.id)&&e.kind==="street"&&e.length>=500).sort((a,b)=>KdH_("cam"+D.id+a.id)-KdH_("cam"+D.id+b.id));
for(let e of C){if(D.__cams.length>=2)break;let s=Math.round(e.length*(.55+KdH_("c"+e.id)*.25));if(s>e.length-30||s<170)continue;let z=e.kidsZ;if(z&&s>z[0]-30&&s<z[1]+30)continue;if((e.features||[]).some(f=>Math.abs(f.s-s)<25||Math.abs(f.s-(s-150))<12))continue;D.__cams.push({e:e.id,s})}return R}
function CamLim_(e,s){for(let z of e.speedZones||[])if(s>=z[0]&&s<z[1])return z[2];return e.speedKmh||50}
function CamTx_(){if(CamTx_.t)return CamTx_.t;let cv=document.createElement("canvas");cv.width=cv.height=128;let c=cv.getContext("2d");c.fillStyle="#fff",c.fillRect(0,0,128,128),c.fillStyle="#1f5fbf",c.fillRect(6,6,116,116),c.fillStyle="#fff",c.fillRect(22,46,64,40),c.beginPath(),c.moveTo(86,58),c.lineTo(108,46),c.lineTo(108,86),c.lineTo(86,74),c.fill(),c.fillStyle="#1f5fbf",c.beginPath(),c.arc(54,66,12,0,7),c.fill(),c.fillStyle="#fff",c.fillRect(34,90,28,8);let t=new i3(cv);return t.colorSpace="srgb",CamTx_.t=new be({map:t,toneMapped:!1})}
var CamS_={m:null};DbgF_&&(window.__cam=CamS_);function W6U_(){let m=E1;if(!m||I1||!m.net||!m.net.data)return;let D=m.net.data,S=CamS_;if(S.m!==m){S.g&&ge.remove(S.g);S.m=m,S.g=new ve,S.done={},S.cams=CamZ_(D,m);let pm=new De({color:9474192}),bx=new De({color:15132390}),lens=new be({color:1118481});for(let c of S.cams){let e=D.edges.find(x=>x.id===c.e);if(!e)continue;let p=KdP_(e,c.s);if(!p)continue;let pl=new J1(new Ce(.14,5.2,.14),pm);pl.position.set(p.x,2.6,p.z);let h=new ve;h.position.set(p.x,5,p.z),h.rotation.y=-p.a+Math.PI;let b=new J1(new Ce(.5,.38,.7),bx),l=new J1(new Ye(.11,.11,.06,10),lens);l.rotation.x=Math.PI/2,l.position.set(0,0,.36),h.add(b,l),S.g.add(pl,h);let q=KdP_(e,c.s-150);if(q){let sp=new J1(new Ce(.07,2.3,.07),pm);sp.position.set(q.x,1.15,q.z);let sg=new J1(new y2(.7,.7),CamTx_());sg.position.set(q.x,2.1,q.z),sg.rotation.y=-q.a+Math.PI,S.g.add(sp,sg)}}ge.add(S.g)}
if(m.mode!=="edge"||!m.edge||m.result)return;let ed=m.edge.data||m.edge;for(let c of S.cams){if(c.e!==m.edge.id)continue;let d=c.s-m.s,k=m.edge.id+":"+c.s;d>60&&d<150&&m.hint("cam:"+k,"\u041F\u043E\u043F\u0435\u0440\u0435\u0434\u0443 \u043A\u0430\u043C\u0435\u0440\u0430 \u043A\u043E\u043D\u0442\u0440\u043E\u043B\u044E \u0448\u0432\u0438\u0434\u043A\u043E\u0441\u0442\u0456.");if(d<0&&d>-30&&!S.done[k]){S.done[k]=1;let v=Math.round(Math.abs(m.v)*3.6),L=CamLim_(ed,c.s);if(v>L){let f=document.getElementById("camf_");f||(f=document.createElement("div"),f.id="camf_",document.body.appendChild(f));f.classList.remove("on_"),void f.offsetWidth,f.classList.add("on_");D2.tone&&D2.tone(1800,.05,"square",.12);m.hint("camv:"+k,"\uD83D\uDCF8 \u041A\u0430\u043C\u0435\u0440\u0430 \u0437\u0430\u0444\u0456\u043A\u0441\u0443\u0432\u0430\u043B\u0430 "+v+" \u043A\u043C/\u0433\u043E\u0434 \u043F\u0440\u0438 \u043E\u0431\u043C\u0435\u0436\u0435\u043D\u043D\u0456 "+L+".")}}}}
"""
rep('function AsW_(u){',W6JS+'function AsW_(u){')
rep('W1U_(),W2U_(),W4U_(),W5U_()}','W1U_(),W2U_(),W4U_(),W5U_(),W6U_()}')


# 42. Хвиля 7: ділянка з ямами (знак 1.11 «Нерівна дорога» за 60 м); на швидкості понад 40 км/год — трясе і підказка
W7JS=r"""var PhS_={m:null};DbgF_&&(window.__ph=PhS_);function PhTx_(){if(PhTx_.t)return PhTx_.t;let cv=document.createElement("canvas");cv.width=cv.height=128;let c=cv.getContext("2d");c.lineJoin="round",c.fillStyle="#fff",c.strokeStyle="#d21f1f",c.lineWidth=12,c.beginPath(),c.moveTo(64,10),c.lineTo(120,112),c.lineTo(8,112),c.closePath(),c.fill(),c.stroke(),c.strokeStyle="#111",c.lineWidth=7,c.beginPath(),c.moveTo(30,92);for(let x=30;x<=98;x+=2)c.lineTo(x,92-Math.abs(Math.sin((x-30)/68*Math.PI*2))*16);c.stroke();let t=new i3(cv);return t.colorSpace="srgb",PhTx_.t=new be({map:t,transparent:!0,toneMapped:!1})}
function W7U_(){let m=E1;if(!m||I1||!m.net||!m.net.data)return;let D=m.net.data,S=PhS_;if(S.m!==m){S.g&&ge.remove(S.g);S.m=m,S.g=new ve,S.z=null;let ids=new Set((m.steps||[]).filter(x=>x.kind==="edge"&&x.edge).map(x=>typeof x.edge==="object"?x.edge.id:x.edge)),cams=CamS_.m===m&&CamS_.cams||[];
let C=D.edges.filter(e=>ids.has(e.id)&&e.kind==="street"&&e.length>=400).sort((a,b)=>KdH_("ph"+D.id+a.id)-KdH_("ph"+D.id+b.id));for(let e of C){let s0=Math.round(e.length*(.25+KdH_("p"+e.id)*.4)),s1=s0+40;if(s0<90||s1>e.length-40)continue;let z=e.kidsZ;if(z&&s1>z[0]-20&&s0<z[1]+20)continue;if(cams.some(c=>c.e===e.id&&c.s>s0-170&&c.s<s1+20))continue;if((e.features||[]).some(f=>f.s>s0-70&&f.s<s1+10))continue;S.z={e:e.id,s0,s1};break}
if(S.z){let e=D.edges.find(x=>x.id===S.z.e),mm=new be({color:1184274,polygonOffset:!0,polygonOffsetFactor:-2}),rm=new be({color:7631988,polygonOffset:!0,polygonOffsetFactor:-1}),gg=new y4(1,10,6);for(let i=0;i<14;i++){let s=S.z.s0+KdH_("h"+i+e.id)*40,p=null;try{let E=m.net.edge(e.id);p=m.net.pose(E,s,.3+KdH_("d"+i+e.id)*(E.n*E.W-.6))}catch{}if(!p)continue;let h=new J1(gg,mm),r=.4+KdH_("r"+i+e.id)*.5,k=.7+KdH_("q"+i)*.6;h.scale.set(r,.02,r*k),h.position.set(p.x,.05,p.z),h.rotation.y=KdH_("a"+i)*3;let w=new J1(gg,rm);w.scale.set(r*1.18,.015,r*k*1.18),w.position.set(p.x,.045,p.z),w.rotation.y=h.rotation.y,S.g.add(w,h)}let q=KdP_(e,S.z.s0-60);if(q){let sp=new J1(new Ce(.07,2.3,.07),new De({color:9474192}));sp.position.set(q.x,1.15,q.z);let sg=new J1(new y2(.8,.8),PhTx_());sg.position.set(q.x,2.15,q.z),sg.rotation.y=-q.a+Math.PI,S.g.add(sp,sg)}}ge.add(S.g)}
let cv=S.cv||(S.cv=document.querySelector("canvas")),Z=S.z,on=!1;if(Z&&m.mode==="edge"&&m.edge&&m.edge.id===Z.e&&!m.result){let d=Z.s0-m.s;d>20&&d<60&&m.hint("ph:"+Z.e,"\u041D\u0435\u0440\u0456\u0432\u043D\u0430 \u0434\u043E\u0440\u043E\u0433\u0430 \u2014 \u0437\u043D\u0438\u0437\u044C\u0442\u0435 \u0448\u0432\u0438\u0434\u043A\u0456\u0441\u0442\u044C.");if(m.s>Z.s0&&m.s<Z.s1){let v=Math.abs(m.v)*3.6;on=v>12;v>40&&m.hint("phv:"+Z.e,"\u042F\u043C\u0438! \u041D\u0430 \u043D\u0435\u0440\u0456\u0432\u043D\u0456\u0439 \u0434\u043E\u0440\u043E\u0437\u0456 \u0457\u0434\u044C\u0442\u0435 \u043F\u043E\u0432\u0456\u043B\u044C\u043D\u0456\u0448\u0435 \u2014 \u043C\u043E\u0436\u043D\u0430 \u043F\u043E\u0448\u043A\u043E\u0434\u0438\u0442\u0438 \u043F\u0456\u0434\u0432\u0456\u0441\u043A\u0443.");if(on&&cv){let a=Math.min(5,v/12);cv.style.transform="translate("+((Math.random()-.5)*a).toFixed(1)+"px,"+((Math.random()-.5)*a).toFixed(1)+"px)"}}}
!on&&cv&&cv.style.transform&&(cv.style.transform="")}
"""
rep('function AsW_(u){',W7JS+'function AsW_(u){')
rep('W5U_(),W6U_()}','W5U_(),W6U_(),W7U_()}')


# 43. Хвиля 8: якщо учень стоїть на зеленому понад 3 с, а позаду авто — йому сигналять
W8JS=r"""var GhS_={m:null};function GhX_(S,n,r){S.r=r;S.bad||(S.bad=n);n-S.bad>.6&&(S.g0=0)}DbgF_&&(window.__gh=GhS_);function W8U_(){let m=E1;if(!m||I1||h3)return;let S=GhS_,n=performance.now()/1e3;if(S.m!==m)S.m=m,S.g0=0,S.nx=0;if(m.result||m.mode!=="edge"||!m.edge||Math.abs(m.v)>.3||typeof m.light!="function"){GhX_(S,n,1);return}
let hl=m.cfg.car.length/2,f=(m.edge.features||[]).find(x=>x.kind==="signal"&&x.stop-(m.s+hl)>-1&&x.stop-(m.s+hl)<22),st=null;try{st=f&&m.light(f.ctrl,f.group)}catch{}if(st!=="green"){GhX_(S,n,2);return}
let fx=Math.sin(m.a),fz=-Math.cos(m.a),rx=Math.cos(m.a),rz=Math.sin(m.a),ah=!1,bh=!1;for(let c of m.traffic.cars){if(c.kind==="parked")continue;let dx=c.x-m.x,dz=c.z-m.z,al=dx*fx+dz*fz,lt=Math.abs(dx*rx+dz*rz);if(lt<1.6){al>0&&al<14&&(ah=!0);al<0&&al>-14&&Math.abs(c.v||0)<.5&&(bh=!0)}}if(ah||!bh){GhX_(S,n,ah?3:4);return}S.r=5,S.bad=0;
S.g0||(S.g0=n);if(n-S.g0>3&&n>S.nx){S.nx=n+6;if(D2.tone&&!D2.muted){D2.tone(415,.18,"square",.09);setTimeout(()=>D2.tone(415,.32,"square",.09),240)}m.hint("gh:"+Math.floor(m.t/6),"\u0417\u0435\u043B\u0435\u043D\u0438\u0439! \u0412\u0430\u043C \u0441\u0438\u0433\u043D\u0430\u043B\u044F\u0442\u044C \u2014 \u0440\u0443\u0448\u0430\u0439\u0442\u0435.")}}
"""
rep('function AsW_(u){',W8JS+'function AsW_(u){')
rep('W6U_(),W7U_()}','W6U_(),W7U_(),W8U_()}')

# 50. Інтерфейс: аварійка на F (Z — поворот ліворуч в оригіналі), R не запускає повтор у маневрах, результат відкривається з початку,
# ремінь не лягає на дзеркала (і зсуває підказку), «Повтор моменту» не перекриває пульт, двірники — на склі над панеллю
rep('window.addEventListener("keydown",e=>{e.code==="KeyZ"&&!e.repeat&&HzT_()})','window.addEventListener("keydown",e=>{e.code==="KeyF"&&!e.repeat&&HzT_()})')
rep('"\\u0410\\u0432\\u0430\\u0440\\u0456\\u0439\\u043A\\u0430 (Z)"','"\\u0410\\u0432\\u0430\\u0440\\u0456\\u0439\\u043A\\u0430 (F)"')
rep('window.addEventListener("keydown",e=>{e.code==="KeyR"&&!e.repeat&&RpPlay_()})','window.addEventListener("keydown",e=>{e.code==="KeyR"&&!e.repeat&&!I1&&RpPlay_()})')
rep('x1("result").hidden=!1,vS(r)}','x1("result").hidden=!1,UiRs_(),vS(r)}')
rep('b.hidden=!sh;b.classList.toggle("inres_",!!m.result)}','b.hidden=!sh;b.classList.toggle("inres_",!!m.result);UiRp_(b,sh&&!m.result)}')
rep('b&&(b.hidden=!!m.result||S.belt&&m.t-S.t0>8);','b&&(b.hidden=!!m.result||S.belt&&m.t-S.t0>8,UiBl_(b));')
rep('if(!m||I1){b&&(b.hidden=!0);return}','if(!m||I1){b&&(b.hidden=!0,UiBl_(b));return}')
rep('(document.getElementById("stage")||document.body).appendChild(w)}let on=','(c_=>c_&&c_.parentNode?c_.after(w):document.body.appendChild(w))(document.getElementById("c"))}let on=')
UIJS=r"""// картка результату: щоразу з початку (інакше лишається прокрутка з минулої спроби й не видно заголовка)
function UiRs_(){let c=document.querySelector("#result .card");c&&(c.scrollTop=0)}
// «Повтор моменту» під час їзди — над нижнім краєм сцени (вище ряду «Налаштування / Маршрут», якщо він унизу), а не поверх кнопок пульта
function UiRp_(b,on){if(!on){b.style.bottom&&(b.style.bottom="");return}let st=document.getElementById("stage");if(!st)return;let r=st.getBoundingClientRect(),c=document.getElementById("cfg"),q=c&&c.getBoundingClientRect(),lo=q&&q.top>r.top+r.height/2;b.style.bottom=Math.max(8,Math.round(innerHeight-r.bottom+(lo?40:12)))+"px"}
// ремінь: під дзеркалами, що над ним; підказку зсуваємо нижче, якщо ремінь її перекриває
function UiBl_(b){let t=document.getElementById("toast");if(b.hidden){t&&t.style.marginTop&&(t.style.marginTop="");return}let r=b.getBoundingClientRect(),y=0;for(let id of["mirL","mirC","mirR"]){let e=document.getElementById(id);if(!e)continue;let q=e.getBoundingClientRect();q.width&&q.height&&q.right>r.left&&q.left<r.right&&(y=Math.max(y,q.bottom))}
let tp=y?Math.round(y+6)+"px":"";b.style.top!==tp&&(b.style.top=tp,r=b.getBoundingClientRect());if(!t)return;let tr=t.getBoundingClientRect(),m0=parseFloat(t.style.marginTop)||0,need=Math.round(r.bottom+6-(tr.top-m0));let mt=need>0&&tr.right>r.left&&tr.left<r.right?need+"px":"";t.style.marginTop!==mt&&(t.style.marginTop=mt)}
"""
rep('function AsW_(u){',UIJS+'function AsW_(u){')

# 51. «Кінець обмеження 20» (3.30) на початку головних вулиць: gen.js брав мінімум по всіх з'їздах на ребро, зокрема з дворів (20 км/год),
# тож знак стояв після кожного перехрестя. Лишаємо його на початку ребра, лише якщо попереднє ребро того ж ланцюга (prev) справді закінчується цим обмеженням
rep('for(let s of x.signs)D.signs.push(s);KdZ_(D);',
 'for(let s of x.signs)(g=>{if(g.kind!=="speedEnd"||!(g.s<=3.5))return!0;let e=D.edges.find(q=>q.id===g.edge);return!e||(e.prev||[]).some(id=>{let p=D.edges.find(q=>q.id===id);if(!p)return!1;let z=p.speedZones;return(z&&z.length?z[z.length-1][2]:p.speedKmh)===g.was})})(s)&&D.signs.push(s);KdZ_(D);')

# 52. Камери швидкості й ями — лише на тій частині ребра, яку маршрут справді проїжджає (від заїзду на ребро до повороту з нього):
# інакше камера стояла посеред розвороту, а ями/знак — за поворотом, і учень їх не бачив
IVJS=r"""function RtIv_(m){let S=m.steps||[],R={};for(let i=0;i<S.length;i++){let x=S[i];if(x.kind!=="edge"||!x.edge)continue;let id=typeof x.edge==="object"?x.edge.id:x.edge,E=null;try{E=m.net.edge(id)}catch(z){}if(!E)continue;let a=0,b=E.length,p=S[i-1],n=S[i+1];try{p&&p.kind==="turn"&&p.conn&&(a=m.net.conn(p.conn).toS||0),n&&n.kind==="turn"&&n.conn&&(b=m.net.conn(n.conn).fromS),n&&n.kind==="finish"&&typeof n.s==="number"&&(b=n.s)}catch(z){}let o=R[id];(!o||b-a>o[1]-o[0])&&(R[id]=[a,b])}return R}
// чи немає поруч іншого знака на тому ж ребрі (стовпи не зливаються)
function SgNear_(D,e,s,r){return(D.signs||[]).some(g=>g.edge===e&&Math.abs(g.s-s)<r)}
"""
rep('function AsW_(u){',IVJS+'function AsW_(u){')
rep('function CamZ_(D,m){let R=[],','function CamZ_(D,m){let IV=RtIv_(m),R=[],')
rep('let s=Math.round(e.length*(.55+KdH_("c"+e.id)*.25));if(s>e.length-30||s<170)continue;',
 'let I=IV[e.id]||[0,e.length],s=Math.round(I[0]+(I[1]-I[0])*(.55+KdH_("c"+e.id)*.25));if(s>I[1]-30||s<I[0]+170||SgNear_(D,e.id,s,6)||SgNear_(D,e.id,s-150,6))continue;')
rep('cams=CamS_.m===m&&CamS_.cams||[];','cams=CamS_.m===m&&CamS_.cams||[],IV=RtIv_(m);')
# кілька спроб на ребро (перша — як раніше), щоб ділянка знайшлась і на маршрутах з короткими проїжджими відрізками
rep('for(let e of C){let s0=Math.round(e.length*(.25+KdH_("p"+e.id)*.4)),s1=s0+40;if(s0<90||s1>e.length-40)continue;',
 'for(let e of C)for(let k_=0;k_<5&&!S.z;k_++){let I=IV[e.id]||[0,e.length],s0=Math.round(I[0]+(I[1]-I[0])*((.2+KdH_("p"+e.id)*.4+k_*.17)%.8+.05)),s1=s0+40;if(s0<I[0]+90||s1>I[1]-40||SgNear_(D,e.id,s0-60,6))continue;')

# 53. Підказки «Через N м: …», «Попереду: …», «далі: …» — з малої лише першу літеру, а не всю назву (було «вул. ігоря турчина»)
rep('${t.text.toLowerCase()}','${t.text.charAt(0).toLowerCase()+t.text.slice(1)}')
rep('void 0:e.toLowerCase())!=null?t:""','void 0:e.charAt(0).toLowerCase()+e.slice(1))!=null?t:""')
rep('void 0:n.toLowerCase())!=null?s:""','void 0:n.charAt(0).toLowerCase()+n.slice(1))!=null?s:""')

# 54. Ремонт дороги й ДТП не ставимо на пішохідний перехід / стоп-лінію і впритул до повороту маршруту (конуси й бар'єр лягали на «зебру»)
RWG=r"""function EvFree_(m,e,a,b){if((e.features||[]).some(f=>(f.kind==="crossing"||f.kind==="signal"||f.kind==="yield")&&(f.zone?f.zone[1]>a&&f.zone[0]<b:f.s>a&&f.s<b)))return!1;let x=null;try{x=m.expectedConn&&m.expectedConn()}catch(z){}return!(x&&typeof x.fromS==="number"&&x.fromS>m.s&&x.fromS<b+40)}
"""
rep('function AsW_(u){',RWG+'function AsW_(u){')
rep('function RwRun_(m,e,rem,H){if(e.n<2||rem<300)return!1;let R=e.n-1,s=m.s+150,len=18,',
 'function RwRun_(m,e,rem,H){if(e.n<2||rem<300||!EvFree_(m,e,m.s+150-9-35,m.s+150+9+8))return!1;let R=e.n-1,s=m.s+150,len=18,')
rep('if(k==="acc"){if(e.n<2||rem<220)return!1;','if(k==="acc"){if(e.n<2||rem<220||!EvFree_(m,e,m.s+120-12,m.s+120+14))return!1;')


# 55. Ремонт дороги: перешкода закритої смуги — від початку звуження конусів (AI не зупиняється серед конусів); авто, що зʼявилося всередині зони, — прибирається.
# «Застібка» перед будь-якою нерухомою перешкодою в смузі (аварійне авто, ДТП, ремонт) і там, де смуга закінчується (злиття): авто в сусідній смузі пропускає того, хто стоїть з покажчиком (AI чи учня) — інакше в густому потоці черга стоїть вічно
rep('let R=e.n-1,s=m.s+150,len=18,O=EvStatic_(m,e,R,s,0);O.len=len,','let R=e.n-1,s=m.s+150,len=18,O=EvStatic_(m,e,R,s-7.5,0);O.len=len+19,')
rep(',s0:s-len/2-30,s1:s+len/2+2};',',s0:s-len/2-30,s1:s+len/2+2,sc:s,R};')
RWJS=r"""function RwStep_(m,dt){if(m.result||!m.traffic||!m.traffic.cars||!(dt>0))return;let Z=RwS_&&RwS_.m===m?RwS_:null,cs=m.traffic.cars,es=(c,e)=>{let l=c.legs&&c.legs[c.leg];return l&&l.kind==="lane"&&l.edge&&l.edge.id===e?(l.s0||0)+c.s:null},rm=null,W=[],St=new Map;
for(let c of cs)if(c.kind==="broken"){let l=c.legs&&c.legs[c.leg];l&&l.kind==="lane"&&l.edge&&St.set(c.id,c)}
// авто, що зʼявилося всередині закритої зони ремонту (далеко від учня), — прибираємо
if(Z){let a0=Z.sc-26;for(let c of cs){if(c.kind!=="car"||c.rw_)continue;let x=es(c,Z.e.id);x!=null&&c.legs[c.leg].lane===Z.R&&x>a0-2&&x<Z.sc+13&&Math.hypot(c.x-m.x,c.z-m.z)>60&&(rm||(rm=new Set)).add(c.id)}}
{
// хто стоїть перед нерухомою перешкодою (аварійне авто, ДТП, ремонт) з покажчиком: AI-авто чи учень
for(let c of cs){if(c.kind!=="car"||c.bus||!(c.v<2)||c.off!==c.offT||!c.turn)continue;let l=c.legs[c.leg];if(!l||l.kind!=="lane"||!l.edge||!(St.has(c.leadId)||c.merge&&c.leadId<0&&c.v<.5&&l.path.length-c.s<30))continue;let t=l.lane+(c.turn<0?-1:1);t>=0&&t<l.edge.n&&W.push([l.edge.id,t,(l.s0||0)+c.s,c.len])}
if(m.mode==="edge"&&m.edge&&!m.change&&m.sig&&Math.abs(m.v)<2){let t=m.lane+(m.sig<0?-1:1);if(t>=0&&t<m.edge.n){let nx=m.steps&&m.steps[m.stepIdx+1];if(nx&&nx.kind==="edge"&&m.edge.length-m.s<40&&Math.abs(m.v)<.5)W.push([m.edge.id,t,m.s,m.cfg.car.length]);else for(let o of St.values()){let x=es(o,m.edge.id);if(x!=null&&o.legs[o.leg].lane===m.lane&&x-m.s>0&&x-m.s<(o.len||4.5)/2+40){W.push([m.edge.id,t,m.s,m.cfg.car.length]);break}}}}
// перший позаду в сусідній смузі плавно зупиняється й пропускає («застібка»)
for(let [e,t,x,L] of W){let F=null,fx=-1e9;for(let c of cs){if(c.kind!=="car"||c.bus||c.off!==c.offT)continue;let y=es(c,e);if(y==null||c.legs[c.leg].lane!==t)continue;y<x-(L+c.len)/2-4&&y>x-45&&y>fx&&(F=c,fx=y)}F&&(F.v=Math.max(0,F.v-6*dt),F.braking=!0)}}
rm&&(m.traffic.cars=cs.filter(c=>!rm.has(c.id)))}
"""
rep('function AsW_(u){',RWJS+'function AsW_(u){')
rep('TxStep_(this,t),JamStep_(this,t)','TxStep_(this,t),JamStep_(this,t),RwStep_(this,t)')
# зіткнення з огородженням ремонту — окремий текст (а не «авто на аварійці»)
rep('t.kind==="broken"?"\\u0417\\u0456\\u0442\\u043A\\u043D\\u0435\\u043D\\u043D\\u044F \\u0437 \\u0430\\u0432\\u0442\\u043E\\u043C\\u043E\\u0431\\u0456\\u043B\\u0435\\u043C \\u043D\\u0430 \\u0430\\u0432\\u0430\\u0440\\u0456\\u0439\\u0446\\u0456"','t.rw_?"Наїзд на огородження дорожніх робіт":t.kind==="broken"?"\\u0417\\u0456\\u0442\\u043A\\u043D\\u0435\\u043D\\u043D\\u044F \\u0437 \\u0430\\u0432\\u0442\\u043E\\u043C\\u043E\\u0431\\u0456\\u043B\\u0435\\u043C \\u043D\\u0430 \\u0430\\u0432\\u0430\\u0440\\u0456\\u0439\\u0446\\u0456"',2)

# 56. Несподіванки (ДТП, ремонт, повільне авто…) — лише до точки повороту маршруту на цьому ребрі, а не до кінця ребра (інакше конуси/ДТП стоять за поворотом, а підказка просить перестроїтись)
rep('function EvRun_(m,k){let e=m.edge,rem=e.length-m.s,','function EvRun_(m,k){let e=m.edge,xc=m.expectedConn&&m.expectedConn(),rem=(xc&&xc.fromEdge&&xc.fromEdge.id===e.id&&xc.fromS<e.length?xc.fromS:e.length)-m.s,')

# 57. Таксі зупиняється з аварійкою плавно (~4,5 м/с²), а не миттєво з будь-якої швидкості
rep('c.v=0,c.braking=!0,c.hazard=!0;if(m.t>T.end)','T.vv=Math.max(0,(T.vv??c.v)-4.5*dt),c.v=Math.min(c.v,T.vv),c.braking=!0,c.hazard=!0;if(m.t>T.end)')
rep('T.car=c,T.end=m.t+7+Math.random()*6;break}','T.car=c,T.vv=null,T.end=m.t+7+Math.random()*6;break}')

# 58. Спецтранспорт не проїжджає крізь авто, велосипедистів і пішоходів: гальмує перед ними; AI-авто бачать його (не перестроюються під нього) і звільняють ліву смугу
EMXJS=r"""function EmB_(m,L){let E=m.__em;if(!E||!E.list||!E.list.length)return L;for(let v of E.list)L.push({id:v.id,box:{x:v.x,z:v.z,a:v.a,hl:v.len/2,hw:1.1},v:v.v,kind:"car"});return L}
function EmObs_(m,e,v,d0){let best=null,ck=(x,z,hl,sp,lat,c)=>{if(Math.abs(x-v.x)>75||Math.abs(z-v.z)>75)return;let q=e.ref.project(x,z),ds=q.s-v.s;if(ds<=0||ds>70||Math.abs(q.d-d0)>lat)return;
// авто попереду в лівій смузі поступається — повертається праворуч
if(c&&c.kind==="car"&&!c.bus&&e.n>1&&c.home===0&&ds<60){let l_=c.legs[c.leg];l_&&l_.kind==="lane"&&l_.edge&&l_.edge.id===e.id&&l_.lane===0&&(c.home=1)}let g=ds-v.len/2-hl-2;(!best||g<best[0])&&(best=[g,sp])};
for(let c of m.traffic.cars)ck(c.x,c.z,(c.len||4.4)/2,c.kind==="car"||c.bus?Math.max(0,c.v||0):0,1.1+(c.hw||.9)+.2,c);
for(let h of(m.riders&&m.riders.list||[]))ck(h.x,h.z,(h.len||1.8)/2,Math.max(0,h.v||0),1.1+(h.width||.6)/2+.2,null);
for(let h of(m.peds&&m.peds.list||[]))ck(h.x,h.z,.3,0,1.7,null);return best}
"""
rep('function AsW_(u){',EMXJS+'function AsW_(u){')
rep('this.riders.bodies(),this.ghost()','EmB_(this,this.riders.bodies()),this.ghost()',2)
# повернення в «свою» смугу — лише якщо така смуга є на поточному ребрі
rep('else if(e.home!==l&&!u){let _=(e.home>l?1:-1)*d;','else if(e.home!==l&&e.home<o.n&&!u){let _=(e.home>l?1:-1)*d;')
rep('for(let v of E.list){let lim=1/0,pv=17;prev&&(lim=prev.s-prev.len/2-v.len/2-4,pv=prev.v);','for(let v of E.list){let lim=1/0,pv=17;prev&&(lim=prev.s-prev.len/2-v.len/2-4,pv=prev.v);{let o_=EmObs_(m,e,v,d0);o_&&o_[0]<lim&&(lim=o_[0],pv=o_[1])}')

# 59. Автобус не проїжджає крізь припарковані/аварійні авто у правому ряду: обʼїжджає їх лівою смугою (якщо вона вільна), інакше зупиняється перед ними
BOXJS=r"""function BusOx_(m,o,b,e,dt){b.ox=b.ox||0,b.oxT=b.oxT||0,b.capS=null;if(b.st!=="run"&&b.st!=="go")return b.ox;let W=e.W||3.5,dL=b.dR-W,need=!1,stN=1/0,
cl=(d,a0,a1)=>{if(m.mode==="edge"&&m.edge===e&&Math.abs(m.d-d)<2.3){let ds=m.s-o.s;if(ds>a0&&ds<a1)return!1}for(let c of m.traffic.cars){if(c===o||c.kind==="parked"||c.kind==="broken"||Math.abs(c.x-o.x)>40||Math.abs(c.z-o.z)>40)continue;let q=e.ref.project(c.x,c.z),ds=q.s-o.s;if(ds>a0&&ds<a1&&Math.abs(q.d-d)<2.3)return!1}return!0};
for(let c of m.traffic.cars){if(c.kind!=="parked"&&c.kind!=="broken"||Math.abs(c.x-o.x)>50||Math.abs(c.z-o.z)>50)continue;let q=e.ref.project(c.x,c.z),ds=q.s-o.s,L1=(c.len||4.4)/2;if(Math.abs(q.d-b.dR)<2.2&&ds>-(6+L1+3)&&ds<40)need=!0,ds>0&&(stN=Math.min(stN,ds-6-L1))}
// перешкода попереду: перестроїтись ліворуч, якщо смуга вільна, — інакше чекати перед нею
if(need){b.oxT===0&&(e.n>1&&cl(dL,-16,24)?(b.oxT=-W,o.turn=-1):stN<1/0&&(b.capS=Math.max(0,(stN-3)*.5)))}else b.oxT!==0&&cl(b.dR,-14,10)&&(b.oxT=0,o.turn=1);
let d=b.oxT-b.ox,rt=Math.min(1.1,.15+.3*o.v);b.oxv=d?Math.sign(d)*rt:0,b.ox+=Math.sign(d)*Math.min(Math.abs(d),rt*dt);Math.abs(b.oxT-b.ox)<1e-3&&(b.ox=b.oxT,b.oxv=0,b.st==="run"&&(o.turn=0));return b.ox}
"""
rep('function BusStep(m,dt){',BOXJS+'function BusStep(m,dt){')
rep('dd=b.d0+(b.dR-b.d0)*sm,','dd=b.d0+(b.dR-b.d0)*sm+BusOx_(m,o,b,e,dt),')
rep('q=m.net.pose(e,o.s+1.5,b.d0+(b.dR-b.d0)*s2);','q=m.net.pose(e,o.s+1.5,b.d0+(b.dR-b.d0)*s2+b.ox+b.oxv*1.5/Math.max(o.v,2));')
rep('nb(m.x,m.z,m.v,2.2,.95);','nb(m.x,m.z,m.v,2.2,.95);b.capS!=null&&(cap=Math.min(cap,b.capS));')
rep('dd0=b.d0+(b.dR-b.d0)*Math.min(1,Math.max(0,(o.s-b.s0)/24)),','dd0=b.d0+(b.dR-b.d0)*Math.min(1,Math.max(0,(o.s-b.s0)/24))+(b.ox||0),')

# 60. Пішохід/велосипедист на середині переходу не йде крізь авто, що стоїть (у заторі) просто на «зебрі»: стоячі авто ігноруються, лише якщо вони не на самому переході
rep('carNear(e,t,n,s=!1){let i=-e.uz,a=e.ux,o=(l,d,h,f)=>{if(s&&f<.5)return!1;let u=l-e.ax,c=d-e.az,g=u*e.ux+c*e.uz;if(g<t-1.5||g>n+1.5)return!1;let S=u*i+c*a,p=',
    'carNear(e,t,n,s=!1){let i=-e.uz,a=e.ux,o=(l,d,h,f)=>{let u=l-e.ax,c=d-e.az,g=u*e.ux+c*e.uz;if(g<t-1.5||g>n+1.5)return!1;let S=u*i+c*a;if(s&&f<.5&&Math.abs(S)>4)return!1;let p=')

# 61. Автобус пропускає пішоходів, що йдуть через дорогу перед ним (раніше бачив лише авто й учня); тих, що стоять і чекають, — не чекає (інакше взаємне очікування)
rep('nb(c.x,c.z,c.v||0,(c.len||4.4)/2,c.hw||.95,lg&&lg.kind!=="lane")}}','nb(c.x,c.z,c.v||0,(c.len||4.4)/2,c.hw||.95,lg&&lg.kind!=="lane")}}for(let h of m.peds&&m.peds.list||[])(h.kind==="crossing"||h.kind==="jaywalker")&&h.started&&!h.done&&h.speed>.05&&Math.abs(h.x-o.x)<50&&Math.abs(h.z-o.z)<50&&nb(h.x,h.z,0,.3,.3);')

# 62. Спецтранспорт: помилка «не дали дорогу» лише коли учень їде лівою смугою (а не стоїть, пропускаючи пішохода чи в заторі); не зʼявляється на ребрі, де права смуга закрита (ремонт/ДТП) — інакше учневі нікуди звільнити смугу
rep('ld&&inL&&rf&&m.s>ld.s&&m.s-ld.s<40?(E.blockT+=dt,','ld&&inL&&rf&&m.s>ld.s&&m.s-ld.s<40?(E.blockT+=Math.abs(m.v)>1.5?dt:0,')
rep('if(rem<230||m.s<60)return;','if(rem<230||m.s<60)return;if(typeof RwS_!=="undefined"&&RwS_&&RwS_.m===m&&RwS_.e.id===m.edge.id||typeof EvS_!=="undefined"&&EvS_.acc&&EvS_.m===m&&EvS_.acc.e===m.edge)return;')

# 63. Хвиля 9: пішохід із телефоном (не дивиться на дорогу, виходить на «зебру», коли учень ще далеко) і
# заборона виїжджати на перехрестя при заторі (ПДР 16.9): учень стоїть на перехресті понад 3 с, бо авто попереду вже стоїть за ним
W9JS=r"""var W9S_={m:null};Un.severity.junctionJam="minor";Xn.junctionJam="\u0412\u0438\u0457\u0445\u0430\u043B\u0438 \u043D\u0430 \u043F\u0435\u0440\u0435\u0445\u0440\u0435\u0441\u0442\u044F \u043F\u0440\u0438 \u0437\u0430\u0442\u043E\u0440\u0456 \u0439 \u0437\u0443\u043F\u0438\u043D\u0438\u043B\u0438\u0441\u044F \u043D\u0430 \u043D\u044C\u043E\u043C\u0443";DbgF_&&(window.__w9=W9S_,window.__w9u=()=>W9U_());
function W9U_(){let m=E1;if(!m||I1||h3)return;let S=W9S_;if(S.m!==m)S.m=m,S.jt=0,S.jc=null,S.lt=m.t,S.seen=new Set,S.phN=m.t+20;let dt=Math.max(0,Math.min(.5,m.t-S.lt));S.lt=m.t;if(m.result||!m.traffic)return;
let fx=Math.sin(m.a),fz=-Math.cos(m.a),rx=Math.cos(m.a),rz=Math.sin(m.a);
// затор на перехресті
if(m.mode==="path"&&m.conn&&Math.abs(m.v)<.3&&S.jc!==m.conn.id){let ah=!1;for(let c of m.traffic.cars){if(c.kind!=="car"&&c.kind!=="bus")continue;let L=c.legs&&c.legs[c.leg];if(!L||L.kind!=="lane"||Math.abs(c.v||0)>.5)continue;let dx=c.x-m.x,dz=c.z-m.z,al=dx*fx+dz*fz;if(al>0&&al<12&&Math.abs(dx*rx+dz*rz)<1.8){ah=!0;break}}S.jt=ah?S.jt+dt:0;if(S.jt>3){S.jc=m.conn.id,S.jt=0;m.fault("junctionJam");m.hint("jj:"+m.conn.id,"\u041D\u0435 \u0432\u0438\u0457\u0436\u0434\u0436\u0430\u0439\u0442\u0435 \u043D\u0430 \u043F\u0435\u0440\u0435\u0445\u0440\u0435\u0441\u0442\u044F, \u044F\u043A\u0449\u043E \u0437\u0430 \u043D\u0438\u043C \u0437\u0430\u0442\u043E\u0440 \u2014 \u0447\u0435\u043A\u0430\u0439\u0442\u0435 \u043F\u0435\u0440\u0435\u0434 \u0441\u0442\u043E\u043F-\u043B\u0456\u043D\u0456\u0454\u044E.")}}else if(m.mode!=="path")S.jt=0,S.jc=null;
// пішохід із телефоном: лише «зебра», лише коли учень встигає спокійно зупинитися
if(m.mode!=="edge"||!m.peds||m.t<S.phN)return;let v=Math.max(0,m.v),need=v*v/9+8;for(let h of m.peds.list){if(h.kind!=="crossing"||h.bike||h.started||h.ph_||!h.line||h.line.kind!=="zebra"||S.seen.has(h.id))continue;let dx=h.x-m.x,dz=h.z-m.z,al=dx*fx+dz*fz,lt=Math.abs(dx*rx+dz*rz);if(al<need||al>70||lt>14)continue;S.seen.add(h.id);if(Math.random()<.6)continue;h.ph_=1,h.delay=0,h.v=Math.min(h.v,1.05);S.phN=m.t+90;m.hint("ph:"+h.id,"\u041F\u0456\u0448\u043E\u0445\u0456\u0434 \u0434\u0438\u0432\u0438\u0442\u044C\u0441\u044F \u0432 \u0442\u0435\u043B\u0435\u0444\u043E\u043D \u0456 \u043D\u0435 \u0431\u0430\u0447\u0438\u0442\u044C \u0432\u0430\u0441 \u2014 \u0437\u0431\u0430\u0432\u0442\u0435 \u0448\u0432\u0438\u0434\u043A\u0456\u0441\u0442\u044C \u0456 \u043F\u0440\u043E\u043F\u0443\u0441\u0442\u0456\u0442\u044C \u0439\u043E\u0433\u043E.");break}}
// телефон у руці (світлий екран): у «неуважних» і в частини пішоходів на тротуарі
var PhX_S={};function PhX_(R,e,rad){let S=PhX_S;if(!S.q){S.q=new k2(new Ce(.075,.14,.02),new be({color:10474751}),40),S.q.frustumCulled=!1,S.q.count=0,R.group.add(S.q),S.m=new T1}let i=e.player,r2=rad*rad,n=0,M=S.m;for(let h of e.peds.list){if(n>=40)break;let id=typeof h.id==="number"?h.id:0;if(!h.ph_&&!(h.kind==="sidewalk"&&id%13===6))continue;let dx=h.x-i.x,dz=h.z-i.z;if(dx*dx+dz*dz>r2)continue;let fx=Math.sin(h.a),fz=-Math.cos(h.a);M.makeRotationY(-h.a),M.setPosition(h.x+fx*.3,1.22,h.z+fz*.3),S.q.setMatrixAt(n++,M)}S.q.count=n,S.q.instanceMatrix.needsUpdate=!0}
"""
rep('function AsW_(u){',W9JS+'function AsW_(u){')
rep('W6U_(),W7U_(),W8U_()}','W6U_(),W7U_(),W8U_(),W9U_()}')
rep('PdX_(this,e,i.ped)}','PdX_(this,e,i.ped),PhX_(this,e,i.ped)}')
rep('if(d&&n(o,d.u0,d.u1))continue','if(d&&n(o,d.u0,d.u1)&&!a.ph_)continue')
# 64. Хвиля 10: мокра дорога після дощу (у ясну погоду, ~25% заїздів, не взимку): блиск асфальту, зчеплення 80%, підказка;
# пішохід біжить до автобуса через дорогу поза переходом (автобус стоїть на зупинці попереду, учень встигає зупинитися)
W10JS=r"""var WtR_=0,W10S_={m:null};DbgF_&&(window.__w10=W10S_,window.__w10u=()=>W10U_(),window.__wtr=v=>{WtR_=v,N5.clear=v?.8:1,E1.setGrip(N5[n2]),W10S_.wh=0});
function W10b_(m,S){if(m.mode!=="edge"||!m.edge||!m.peds||!m.traffic||m.t<S.jwN||m.v<2)return;let hl=m.cfg.car.length/2,v=m.v,need=v*v/9+12,fx=Math.sin(m.a),fz=-Math.cos(m.a),rx=Math.cos(m.a),rz=Math.sin(m.a);
for(let c of m.traffic.cars){if(c.kind!=="bus"||Math.abs(c.v||0)>.5||S.bs.has(c.id))continue;let dx=c.x-m.x,dz=c.z-m.z,al=dx*fx+dz*fz,lat=dx*rx+dz*rz;if(al<need+8||al>90||Math.abs(lat)>14)continue;S.bs.add(c.id);if(Math.random()<.5)continue;
let t=m.s+hl+al-8;if(t>m.edge.length-12||!EvFree_(m,m.edge,t-15,t+15))continue;let tw=null;try{tw=m.twinOf(m.edge,t)}catch(z){}if(!tw)continue;let p=null;
try{if(lat<0)p=m.peds.spawnJaywalker(m.edge,t,tw);else{let q=m.net.pose(m.edge,t,0),ts=tw.ref.project(q.x,q.z).s;p=m.peds.spawnJaywalker(tw,ts,m.edge)}}catch(z){p=null}if(!p)continue;
p.v=p.speed=3.3,p.rb_=1,S.jwN=m.t+120;m.hint("rb:"+p.id,"\u041F\u0456\u0448\u043E\u0445\u0456\u0434 \u0431\u0456\u0436\u0438\u0442\u044C \u0434\u043E \u0430\u0432\u0442\u043E\u0431\u0443\u0441\u0430 \u0447\u0435\u0440\u0435\u0437 \u0434\u043E\u0440\u043E\u0433\u0443 \u2014 \u0431\u0443\u0434\u044C\u0442\u0435 \u0433\u043E\u0442\u043E\u0432\u0456 \u0437\u0443\u043F\u0438\u043D\u0438\u0442\u0438\u0441\u044F.");break}}
function W10U_(){let m=E1;if(!m||I1)return;let S=W10S_;if(S.m!==m){S.m=m,S.bs=new Set,S.jwN=m.t+30,S.wh=0;let w=typeof SeaV_=="function"&&SeaV_()==="winter";WtR_=n2==="clear"&&!w&&Math.random()<.25?1:0;N5.clear=WtR_?.8:1;try{m.setGrip(N5[n2])}catch(z){}}
WtR_&&n2==="clear"&&WetU_.value<.55&&(WetU_.value=.55);if(h3||m.result)return;
if(WtR_&&n2==="clear"&&!S.wh&&m.t>4){S.wh=1;m.hint("wet","\u041F\u0456\u0441\u043B\u044F \u0434\u043E\u0449\u0443 \u0434\u043E\u0440\u043E\u0433\u0430 \u043C\u043E\u043A\u0440\u0430 \u2014 \u0433\u0430\u043B\u044C\u043C\u0456\u0432\u043D\u0438\u0439 \u0448\u043B\u044F\u0445 \u0434\u043E\u0432\u0448\u0438\u0439, \u0442\u0440\u0438\u043C\u0430\u0439\u0442\u0435 \u0431\u0456\u043B\u044C\u0448\u0443 \u0434\u0438\u0441\u0442\u0430\u043D\u0446\u0456\u044E.")}W10b_(m,S)}
"""
rep('function AsW_(u){',W10JS+'function AsW_(u){')
rep('W8U_(),W9U_()}','W8U_(),W9U_(),W10U_()}')
# 65. Хвиля 11: безпечний інтервал при обʼїзді велосипедиста й на маршрутах (раніше перевірявся лише в режимі «вулиця»);
# сліпа зона: увімкнено покажчик, а в сусідній смузі з того боку позаду-збоку авто, якого не видно в дзеркалі — підказка озирнутися
W11JS=r"""var W11S_={m:null};DbgF_&&(window.__w11u=()=>W11U_());
function W11U_(){let m=E1;if(!m||I1||h3)return;let S=W11S_;if(S.m!==m)S.m=m,S.bs=new Set;if(m.result||m.mode!=="edge"||!m.edge)return;
let cw=m.cfg.car.width/2,hl=m.cfg.car.length/2,clr=m.cfg.rules&&m.cfg.rules.closeOvertakeClear||1;
if(m.riders&&m.riders.list)for(let o of m.riders.list){if(o.done||m.closePassed.has(o.id))continue;let oe=o.edge&&o.edge.id||o.edge;if(oe!==m.edge.id||typeof o.s!="number"||typeof o.d!="number")continue;if(Math.abs(o.s-m.s)>hl+(o.len||1.8)/2||m.v<(o.v||0)+.3)continue;if(Math.abs(o.d-m.d)-cw-(o.width||.6)/2<clr){m.closePassed.add(o.id),m.fault("closeOvertake");break}}
let sg=m.change?m.change.sign:m.sig;if(!sg||!m.traffic||m.v<4||m.t<(S.bn||0))return;let fx=Math.sin(m.a),fz=-Math.cos(m.a),rx=Math.cos(m.a),rz=Math.sin(m.a);for(let c of m.traffic.cars){if(c.kind==="parked"||c.kind==="broken"||S.bs.has(c.id))continue;let dx=c.x-m.x,dz=c.z-m.z,al=dx*fx+dz*fz,lt=(dx*rx+dz*rz)*sg,da=Math.abs(((c.a-m.a)%(2*Math.PI)+3*Math.PI)%(2*Math.PI)-Math.PI);if(da<.4&&al>-hl-5&&al<-hl+2.5&&lt>2&&lt<5.2){S.bs.add(c.id);S.bn=m.t+90;m.hint("bs:"+c.id,sg<0?"\u041B\u0456\u0432\u043E\u0440\u0443\u0447 \u0443 \u0441\u043B\u0456\u043F\u0456\u0439 \u0437\u043E\u043D\u0456 \u0430\u0432\u0442\u043E \u2014 \u0443 \u0434\u0437\u0435\u0440\u043A\u0430\u043B\u0456 \u0439\u043E\u0433\u043E \u043C\u0430\u0439\u0436\u0435 \u043D\u0435 \u0432\u0438\u0434\u043D\u043E. \u041E\u0437\u0438\u0440\u043D\u0456\u0442\u044C\u0441\u044F \u043F\u0435\u0440\u0435\u0434 \u043F\u0435\u0440\u0435\u0441\u0442\u0440\u043E\u044E\u0432\u0430\u043D\u043D\u044F\u043C.":"\u041F\u0440\u0430\u0432\u043E\u0440\u0443\u0447 \u0443 \u0441\u043B\u0456\u043F\u0456\u0439 \u0437\u043E\u043D\u0456 \u0430\u0432\u0442\u043E \u2014 \u0443 \u0434\u0437\u0435\u0440\u043A\u0430\u043B\u0456 \u0439\u043E\u0433\u043E \u043C\u0430\u0439\u0436\u0435 \u043D\u0435 \u0432\u0438\u0434\u043D\u043E. \u041E\u0437\u0438\u0440\u043D\u0456\u0442\u044C\u0441\u044F \u043F\u0435\u0440\u0435\u0434 \u043F\u0435\u0440\u0435\u0441\u0442\u0440\u043E\u044E\u0432\u0430\u043D\u043D\u044F\u043C.");break}}}
"""
rep('function AsW_(u){',W11JS+'function AsW_(u){')
rep('W9U_(),W10U_()}','W9U_(),W10U_(),W11U_()}')
# 66. Графіка: трава з плямами (світліша/темніша, підсохлі ділянки, дрібні купинки) + тіні хмар; листя на кронах дерев
# (нерівна світлотінь замість гладких куль); темніша панель приладів у салоні (менше відблисків, як у справжньому ID.4)
GXJS=r"""var NzH_="float hs_(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float vn_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs_(i),hs_(i+vec2(1,0)),f.x),mix(hs_(i+vec2(0,1)),hs_(i+vec2(1,1)),f.x),f.y);}",
GrB_="vec2 p=vWp_.xz;float n=vn_(p*.035)*.55+vn_(p*.12)*.3+vn_(p*.45)*.15;diffuseColor.rgb*=mix(vec3(.8,.86,.8),vec3(1.08,1.05,.96),n);float dr=smoothstep(.5,.78,vn_(p*.018+vec2(7.3,2.1)));diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.14,1.04,.7),dr*.5);diffuseColor.rgb*=.9+.2*vn_(p*2.7);diffuseColor.rgb*=1.-uCl*.3*smoothstep(.42,.68,vn_(vWp_.xz*.007+vec2(uTm*.015,uTm*.006)));",
TrB_="vec3 q=vWp_;float n=vn_(q.xz*2.4+q.y*1.9)*.55+vn_(vec2(q.x+q.y,q.z-q.y)*5.5)*.45;diffuseColor.rgb*=.56+.66*n;";
function NzW_(m,k,body){if(!m)return 0;m.customProgramCacheKey=()=>k,m.onBeforeCompile=sh=>{sh.uniforms.uTm=CldT_,sh.uniforms.uCl=CldA_,sh.vertexShader="varying vec3 vWp_;\n"+sh.vertexShader.replace("#include <project_vertex>","#include <project_vertex>\nvec4 wq_=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq_=instanceMatrix*wq_;\n#endif\nvWp_=(modelMatrix*wq_).xyz;"),sh.fragmentShader="varying vec3 vWp_;uniform float uTm;uniform float uCl;\n"+NzH_+"\n"+sh.fragmentShader.replace("#include <map_fragment>","#include <map_fragment>\n{"+body+"}")},m.needsUpdate=!0;return 0}
"""
rep('function AsW_(u){',GXJS+'function AsW_(u){')
rep('k.receiveShadow=!0,k.frustumCulled=!1,u1.__cl&&u1.__cl(k.material),g.add(k)','k.receiveShadow=!0,k.frustumCulled=!1,e!=="low"?NzW_(k.material,"grw",GrB_):u1.__cl&&u1.__cl(k.material),g.add(k)')
rep('V=d?3:1,F=d?d.blob:new A3(1,0),$=[...S.cells.values()]','V=(d&&NzW_(he,"trw",TrB_),d?3:1),F=d?d.blob:new A3(1,0),$=[...S.cells.values()]')
rep('t=zl([112,116,124],36),n=zl([86,89,96],30)','t=zl([74,77,84],32),n=zl([58,60,66],28)')
rep('h=e(9211539,.95)','h=e(5395546,.95)')
# 67. Графіка 2: берези (білий стовбур, світліша вузька крона, ~1/8 дерев); мʼяка тінь під кожною машиною (контактна, і на середній/високій);
# бордюр із швами, плямами й брудом знизу; вечірнє й нічне небо — градієнт (з заходом сонця / зорями) замість суцільного кольору, менше серпанку; хмари повільно пливуть
GX2JS=r"""var TrBW_=new b1(15263962),TrBB_=new b1(8017205);function TrBr_(X,e1,Z,Y,V,n1,d){let br=!X.p&&!X.b&&!SeaB_&&((Math.floor(X.x*7)^Math.floor(X.z*13))&7)===0;Z.setColorAt(e1,br?TrBW_:TrBB_);if(!br||!d)return;Z.setMatrixAt(e1,ce(X.x,X.y0+1.3*X.s,X.z,0,.17*X.s,2.6*X.s,.17*X.s));let lc=n1.clone().offsetHSL(.035,.05,.07);for(let J=0;J<V;J++){let j=e1*V+J;Y.setMatrixAt(j,ce(X.x+(J===1?.35:J===2?-.3:0)*X.s,X.y0+(3+.55*J)*X.s,X.z+(J===2?.3:0)*X.s,J*2.1,(.9-.12*J)*X.s,(1.45-.2*J)*X.s,(.9-.12*J)*X.s)),Y.setColorAt(j,J?lc.clone().offsetHSL(0,0,.03*J):lc)}}
var CbB_="vec3 q=vWp_;float sm=step(.965,fract(q.x*.92))+step(.965,fract(q.z*.92));diffuseColor.rgb*=1.-.32*min(sm,1.);float n=vn_(q.xz*2.6)*.5+vn_(q.xz*9.)*.5;diffuseColor.rgb*=.84+.22*n;diffuseColor.rgb*=mix(.7,1.,smoothstep(.01,.15,q.y));";
var SkT_=[null,null];function SkMk_(nt){let W=1024,H=512,c=document.createElement("canvas");c.width=W,c.height=H;let g=c.getContext("2d"),G=g.createLinearGradient(0,0,0,H/2);if(nt)G.addColorStop(0,"#03060f"),G.addColorStop(.6,"#0a1330"),G.addColorStop(1,"#1a2540");else G.addColorStop(0,"#26375f"),G.addColorStop(.45,"#7a6a98"),G.addColorStop(.8,"#e0977a"),G.addColorStop(1,"#f2b27a");g.fillStyle=G,g.fillRect(0,0,W,H/2),g.fillStyle=nt?"#1a2540":"#f2b27a",g.fillRect(0,H/2,W,H/2);
if(nt){let r=12345,R=()=>(r=r*1664525+1013904223>>>0)/4294967296;for(let i=0;i<700;i++){let y=R()*H*.46,a=.25+R()*.75*(1-y/(H*.5));g.fillStyle="rgba(255,255,240,"+a.toFixed(2)+")",g.fillRect(R()*W,y,R()<.06?2:1,R()<.06?2:1)}}else{let x=W*.583,y=H*.44,S=g.createRadialGradient(x,y,2,x,y,150);S.addColorStop(0,"rgba(255,236,190,1)"),S.addColorStop(.08,"rgba(255,206,140,.85)"),S.addColorStop(.4,"rgba(255,160,110,.28)"),S.addColorStop(1,"rgba(255,140,100,0)"),g.fillStyle=S,g.fillRect(0,0,W,H)}
let T=new i3(c);return T.mapping=hn,T.colorSpace=Je,T}
function SkG_(nt){if(n2!=="clear"||w2==="low"||X2==="morning")return;let k=nt?1:0,T=SkT_[k]||(SkT_[k]=SkMk_(nt));ge.background=T;let hc=new b1(nt?1713472:15905402),f=ge.fog;ge.fog=new q3(hc,nt?6:30,nt?f&&f.far||95:Math.min(fe.far||260,215))}
function W12U_(){Kn&&(Kn.opacity=w2==="low"?1:.6);ge.backgroundRotation&&ge.background&&ge.background.isTexture&&(ge.backgroundRotation.y=performance.now()*6e-7%(Math.PI*2))}
"""
rep('function AsW_(u){',GX2JS+'function AsW_(u){')
rep('W10U_(),W11U_()}','W10U_(),W11U_(),W12U_()}')
rep('SeaB_&&Y.setMatrixAt(j,SeaO_)}});for(let X of[Z,Y])','SeaB_&&Y.setMatrixAt(j,SeaO_)}TrBr_(X,e1,Z,Y,V,n1,d)});for(let X of[Z,Y])')
rep('(8017205),he=d?','(16777215),he=d?')
rep('setBlob(this.quality==="low")','setBlob(!0)',2)
rep('V=(d&&NzW_(he,"trw",TrB_),d?3:1)','V=(d&&(NzW_(he,"trw",TrB_),NzW_(u1.edge,"cbw",CbB_)),d?3:1)')
rep('fe.far=Math.min(fe.far,260);if(X2==="morning")','fe.far=Math.min(fe.far,260);SkG_(r);if(X2==="morning")')
rep('curb:F1.color(15131612)','curb:F1.color(13618114)')
# 68. Графіка 3: сніг на газонах узимку (плямами, з проталинами) і пожовкла трава восени; калюжі й мокрі плями на тротуарах у дощ / після дощу;
# деталі фасадів: кондиціонери біля частини вікон, речі на балконах, вивіски магазинів на першому поверсі
GX3JS=r"""var SnwU_={value:0},AuU_={value:0};
GrB_+="if(uAu>.01)diffuseColor.rgb*=mix(vec3(1.),vec3(1.12,.98,.68),uAu*(.45+.55*vn_(p*.05)));if(uSn>.01){vec3 tq=vec3(1.);\n#ifdef USE_COLOR\ntq=max(vColor,vec3(.05));\n#endif\nvec3 cs=diffuseColor.rgb*tq;cs=mix(cs,vec3(dot(cs,vec3(.33)))*vec3(1.08,1.,.8),uSn*.65);cs=mix(cs,vec3(.95,.95,.96)*(.93+.08*vn_(p*.8)),uSn*smoothstep(.22,.5,vn_(p*.07)*.6+vn_(p*.6)*.4));diffuseColor.rgb=cs/tq;}";
var SPd_="if(uWet>.01){float pd=smoothstep(.64,.74,vn_(vWp_.xz*.11)*.7+vn_(vWp_.xz*.5)*.3);diffuseColor.rgb*=mix(1.,mix(.74,.5,pd),uWet);}",SPr_="if(uWet>.01){float pd2=smoothstep(.64,.74,vn_(vWp_.xz*.11)*.7+vn_(vWp_.xz*.5)*.3);roughnessFactor=mix(roughnessFactor,mix(.5,.08,pd2),uWet);}";
function W13U_(){let v=typeof SeaV_=="function"?SeaV_():"summer";SnwU_.value=n2==="snow"||v==="winter"&&n2!=="rain"?1:0;AuU_.value=v==="autumn"&&n2!=="snow"?1:0}
"""
rep('function AsW_(u){',GX3JS+'function AsW_(u){')
rep('W11U_(),W12U_()}','W11U_(),W12U_(),W13U_()}')
rep('sh.uniforms.uTm=CldT_,sh.uniforms.uCl=CldA_,sh.vertexShader="varying vec3 vWp_;\\n"+sh.vertexShader.replace("#include <project_vertex>","#include <project_vertex>\\nvec4 wq_','sh.uniforms.uTm=CldT_,sh.uniforms.uCl=CldA_,sh.uniforms.uSn=SnwU_,sh.uniforms.uAu=AuU_,sh.vertexShader="varying vec3 vWp_;\\n"+sh.vertexShader.replace("#include <project_vertex>","#include <project_vertex>\\nvec4 wq_')
rep('sh.fragmentShader="varying vec3 vWp_;uniform float uTm;uniform float uCl;\\n"+NzH_','sh.fragmentShader="varying vec3 vWp_;uniform float uTm;uniform float uCl;uniform float uSn;uniform float uAu;\\n"+NzH_')
rep('W(u.side,"cld",CL)','W(u.side,"cdw",CL+SPd_,SPr_)')
FAC=" if (w.a < 0.5) { float ha = fract(hq * 13.7); if (ha < 0.18 && fq.x > 0.72 && fq.x < 0.93 && fq.y > 0.1 && fq.y < 0.3) { float gr = step(0.5, fract(fq.y * 40.0)) * step(0.76, fq.x) * step(fq.x, 0.9); diffuseColor.rgb = mix(vec3(0.80, 0.81, 0.83), vec3(0.58, 0.6, 0.63), gr); if (fq.y < 0.125) diffuseColor.rgb *= 0.72; } } if (hq > 0.7 && fq.y > 0.04 && fq.y < 0.17 && fq.x > 0.1 && fq.x < 0.9) { float hs = fract(sin(floor(fq.x * 9.0) * 7.1 + hq * 91.3) * 437.5); if (hs > 0.62) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(hs, fract(hs * 3.3), fract(hs * 7.7)) * 0.8, 0.55); } if (cq.y < 0.5) { float hb = fract(sin(cq.x * 17.3 + floor(vWUv.y) * 5.1 + 3.7) * 9137.1); if (hb > 0.8 && fq.x > 0.1 && fq.x < 0.9 && fq.y > 0.8 && fq.y < 0.95) { float hc = fract(hb * 31.7); vec3 sc = hc > 0.66 ? vec3(0.72, 0.1, 0.1) : hc > 0.33 ? vec3(0.08, 0.3, 0.62) : vec3(0.12, 0.5, 0.26); float tx = step(0.35, fract(fq.x * 4.0)) * step(0.85, fq.y) * step(fq.y, 0.9) * step(0.2, fq.x) * step(fq.x, 0.8); diffuseColor.rgb = mix(sc, vec3(0.95), tx * 0.85); } }"
rep('diffuseColor.rgb *= 1.18; } }`)},i.customProgramCacheKey=()=>"facade-win"','diffuseColor.rgb *= 1.18; }'+FAC+' }`)},i.customProgramCacheKey=()=>"facade-win2"')
# 69. Сніг на дахах будинків, кіосків і зупинок узимку (горизонтальні грані вище 2,3 м; середня й висока якість)
RFJS=r"""var RfB_="vec3 fx_=dFdx(vWp_),fy_=dFdy(vWp_);if(uSn>.01&&vWp_.y>2.3){vec3 nq=cross(fx_,fy_);float up=abs(nq.y)/max(length(nq),1e-9);if(up>.8){vec3 tq=vec3(1.);\n#ifdef USE_COLOR\ntq=max(vColor,vec3(.02));\n#endif\nfloat n=vn_(vWp_.xz*.5)*.6+vn_(vWp_.xz*2.1)*.4;vec3 cs=mix(diffuseColor.rgb*tq,vec3(.93,.94,.96)*(.92+.1*n),uSn*smoothstep(.1,.28,n));diffuseColor.rgb=cs/tq;}}";
"""
rep('function AsW_(u){',RFJS+'function AsW_(u){')
rep('NzW_(u1.edge,"cbw",CbB_)','NzW_(u1.edge,"cbw",CbB_),NzW_(u1.props,"rfw",RfB_)')
# 70. Автоматична якість: чіткість уже мінімальна, а кадрів мало — «Висока» сама стає «Середньою»
# Лише якщо учень не вибирав якість сам. Памʼятаємо 14 днів, потім знову пробуємо «Високу»
AQJS=r"""var AqN_=0,AqT_=0,AqK_="trainer.qualityAuto2";function AqUser_(){try{let q=new URLSearchParams(location.search).get("q");return ii.includes(q)||ii.includes(localStorage.getItem($o))}catch{return!0}}
function AqU_(){if(AqT_&&yi<=0)AqT_=0,Mt("Графіку спрощено, щоб їхало плавніше. Змінити: Налаштування → Якість","hint");if(w2!=="high"||C2>.71||Si<1/30||AqUser_()){AqN_=0;return!1}if(++AqN_<2)return!1;AqN_=0;try{localStorage.setItem(AqK_,String(Date.now()))}catch{}T4("mid"),C2=Math.min(J5,1),L2.setPixelRatio(C2),Si=1/45,AqT_=1;return!0}
"""
rep('function AsW_(u){',AQJS+'function AsW_(u){')
rep('return e}catch{}return"high"}function tl(r)','return e;let a=+localStorage.getItem("trainer.qualityAuto2");if(a&&Date.now()-a<12096e5)return"mid"}catch{}return"high"}function tl(r)')
rep('++PS%90!==0))return;let e=C2;','++PS%90!==0)||AqU_())return;let e=C2;')
# 71. Дуже повільний пристрій (менше 15 кадрів/с понад 4 с) — «Середня» одразу, не чекаючи зниження чіткості
rep('T4("mid"),C2=Math.min(J5,1),L2.setPixelRatio(C2),Si=1/45,AqT_=1;return!0}','AqD_();return!0}')
rep('try{localStorage.setItem(AqK_,String(Date.now()))}catch{}AqD_()','AqD_()')
rep('function AqU_(){','function AqD_(){try{localStorage.setItem(AqK_,String(Date.now()))}catch{}T4("mid"),C2=Math.min(J5,1),L2.setPixelRatio(C2),Si=1/45,AqT_=1}\n'
 'var AqS_=0,AqL_=0;function AqF_(){let n=performance.now(),g=n-AqL_;AqL_=n;if(w2!=="high"||Si<1/15||g>3e3){AqS_=0;return}if(!AqS_){AqS_=n;return}n-AqS_>4e3&&(AqS_=0,AqUser_()||AqD_())}\n'
 'function AqU_(){')
rep('(Si+=(Math.min(r,.1)-Si)*.05,++PS%90!==0)','(Si+=(Math.min(r,.1)-Si)*.05,AqF_(),++PS%90!==0)')
# 72. Сніг на припаркованих авто: дах, капот, багажник (їдучі машини чисті)
rep('sh.uniforms.uFrost=CarU_.uFrost;','sh.uniforms.uFrost=CarU_.uFrost,sh.uniforms.uSn=CarU_.uSn,sh.uniforms.uPk={value:0};')
rep('uFrost:{value:0}}','uFrost:{value:0},uSn:{value:0}}')
rep(',W13U_()}',',W13U_(),CarU_.uSn.value=w2==="low"?0:SnwU_.value}')
rep('varying float vCy_;varying vec3 vOn_;")','varying float vCy_;varying vec3 vOn_;varying vec2 vOq_;")')
rep('vCy_=position.y;vOn_=normal;','vCy_=position.y;vOn_=normal;vOq_=position.xz;')
rep('varying float vCy_;varying vec3 vOn_;uniform float uDirt;uniform float uFrost;")','varying float vCy_;varying vec3 vOn_;varying vec2 vOq_;uniform float uDirt;uniform float uFrost;uniform float uSn;uniform float uPk;\\n"+NzH_)')
rep('vec3(.82,.88,.94),uFrost*gq_*.7);")','vec3(.82,.88,.94),uFrost*gq_*.7);float sk_=0.;if(uSn*uPk>.01){sk_=uSn*uPk*smoothstep(.68,.86,normalize(vOn_).y+(vn_(vOq_*5.)-.5)*.22)*step(.35,vCy_);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.94,.96)*(.92+.1*vn_(vOq_*9.)),sk_);}")')
rep('mix(.34,.75,uDirt*smoothstep(.42,.12,vCy_));','mix(.34,.75,uDirt*smoothstep(.42,.12,vCy_));roughnessFactor=mix(roughnessFactor,.95,sk_);')
rep('metalnessFactor=gq_>.5?.45:.18;','metalnessFactor=(gq_>.5?.45:.18)*(1.-sk_);')
rep('g?{key:c,color:d.color}','g?{key:"p:"+c,color:d.color}')
rep('l.customProgramCacheKey=o.customProgramCacheKey),(d=l.color)','l.customProgramCacheKey=o.customProgramCacheKey,e.slice(0,2)==="p:"&&(l.onBeforeCompile=(sh,g)=>{o.onBeforeCompile(sh,g),sh.uniforms.uPk={value:1}})),(d=l.color)')
# 73. Швидкість: без повторного малювання сцени заради фонового затінення (GTAO), чіткість за розміром екрана, менша карта тіней на телефонах,
# невидимі машини не перераховуються, дзеркала беруть уже готові позиції
rep('let e=new In(ge,fe,100,100);return e.updateGtaoMaterial({radius:.8,distanceExponent:1.4,thickness:1,scale:1}),r.addPass(e),r.addPass(new P5(','return r.addPass(new P5(')
rep(',J5=Math.min(window.devicePixelRatio||1,2),',',TchD_=!!(window.matchMedia&&matchMedia("(pointer:coarse)").matches),J5=Math.max(.75,Math.min(window.devicePixelRatio||1,TchD_?1.5:2,Math.sqrt(22e5/Math.max(1,innerWidth*innerHeight)))),')
rep('n=e?42:34,s=e?2048:1024','n=e?42:34,s=e&&!TchD_?2048:1024')
rep('o.render(this.scene,u.cam),','this.scene.matrixWorldAutoUpdate=!1,o.render(this.scene,u.cam),this.scene.matrixWorldAutoUpdate=!0,')
rep('u.cam.far=Math.min(n,180)','u.cam.far=Math.min(n,140)')
rep('this.group.add(d),this.body=d,CarX_(','this.group.updateMatrixWorld=CuM_,this.group.add(d),this.body=d,CarX_(')
rep('function AsW_(u){','function CuM_(f){this.visible&&ve.prototype.updateMatrixWorld.call(this,f)}function AsW_(u){')
# 74. Швидкість-2: спершу малюємо ближнє (машини, будинки), потім дорогу, траву — останньою: закриті точки не рахуються двічі.
# На телефонах «Висока» без окремого буфера світіння; дрібні знаки далі 100 м не малюються; спільний матеріал зворотів знаків
rep('Z==="glass"&&(X.renderOrder=2)','Z==="glass"?X.renderOrder=2:(Z==="asph"||Z==="side"||Z==="fil")&&(X.renderOrder=1)')
rep('k.receiveShadow=!0,k.frustumCulled=!1,e!=="low"?','k.receiveShadow=!0,k.frustumCulled=!1,k.renderOrder=2,e!=="low"?')
rep('if(!B2&&w2!=="high")return;let t=iS()','if(TchD_||!B2&&w2!=="high")return;let t=iS()')
rep('new y2(.75,.75),SgT[key])','SgG1_,SgT[key])')
rep('new J1(new y2(.72,.72),new be({color:9474192,side:1}))','new J1(SgG2_,SgB_)')
rep('bk.rotation.y=-k.a,g.add(bk)}','bk.rotation.y=-k.a,g.add(bk),(g.userData.sg=g.userData.sg||[]).push([m,bk]);for(let q of[m,bk])q.updateMatrix(),q.matrixAutoUpdate=!1}')
rep('function AsW_(u){','var SgG1_=new y2(.75,.75),SgG2_=new y2(.72,.72),SgB_=new be({color:9474192,side:1}),SgK_=0;for(let q of[SgG1_,SgG2_,SgB_])q.userData.shared=!0;'
 'function SgU_(){if(SgK_++%15||!p2)return;let L=p2.group.userData.sg;if(!L)return;let c=fe.position;for(let[m,b]of L){let x=m.position.x-c.x,z=m.position.z-c.z;m.visible=b.visible=x*x+z*z<1e4}}function AsW_(u){')
rep('W12U_(),W13U_(),','W12U_(),W13U_(),SgU_(),')
# 75. Телефони: відбиття в дощ — через кадр, без карт рельєфу, легша фільтрація текстур
rep('RfOn_.value=on?1:0;if(!on)return;','RfOn_.value=on?1:0;if(!on||TchD_&&RfRT_&&RfT_.value===RfRT_.texture&&(RfK_^=1))return;')
rep('RfT_={value:null},','RfT_={value:null},RfK_=0,')
rep('e==="high"&&(Z!=null&&Z.normal)','e==="high"&&!TchD_&&(Z!=null&&Z.normal)')
rep('n0(i.concrete,Zl(),e==="high")','n0(i.concrete,Zl(),e==="high"&&!TchD_)')
rep('Do(Math.min(8,','Do(Math.min(TchD_?4:8,')
# 76. Графіка 4: крони тримаються на стовбурах, взимку гілки замість «стовпів» і сніг на кронах, відбиття неба й штори у вікнах,
# світліші тіньові стіни, сірі ліхтарі, холодніший асфальт. Усе без нових проходів малювання
GX4JS=r"""var TrG_=null;function TrGe_(){if(TrG_)return TrG_;let b=new F1,W=F1.color(16777215),q=new h2,up=new K(0,1,0),d=new K,one=new K(1,1,1),add=(x,y,z,dx,dy,dz,L,r)=>{d.set(dx,dy,dz).normalize(),q.setFromUnitVectors(up,d);let g=new Ye(r*.35,r,L,3,1,!0);g.translate(0,L/2,0);b.addGeometry(g,new T1().compose(new K(x,y,z),q,one),W);return[x+d.x*L,y+d.y*L,z+d.z*L]};
b.addGeometry(new Ye(.03,.13,3.9,5,1,!0),new T1().makeTranslation(0,1.95,0),W);for(let i=0;i<10;i++){let a=i*2.4,y=1.25+i*.24,L=1.45-i*.09,c=Math.cos(a),n=Math.sin(a),k=.55;add(0,y,0,c,.75,n,L,.05);let m=[c*L*k*.8,y+.6*L*k,n*L*k*.8];add(m[0],m[1],m[2],Math.cos(a+.9),.8,Math.sin(a+.9),L*.6,.03),add(m[0],m[1],m[2],Math.cos(a-.8),1,Math.sin(a-.8),L*.5,.025)}
let g=b.build();g.translate(0,-1.95,0),g.scale(5,1/3.9,5),g.userData.shared=!0;return TrG_=g}
function LmM_(m){m.onBeforeCompile=sh=>{sh.fragmentShader=sh.fragmentShader.replace("#include <map_fragment>","#include <map_fragment>\ndiffuseColor.rgb=vec3(dot(diffuseColor.rgb,vec3(.3,.5,.2)))*vec3(.96,1.,1.03);")},m.customProgramCacheKey=()=>"lampg",m.needsUpdate=!0}
TrB_+="float ny=(vec4(normalize(vNormal),0.)*viewMatrix).y;diffuseColor.rgb*=mix(.62,1.18,ny*.5+.5);if(uSn>.01){vec3 tq=vec3(1.);\n#ifdef USE_COLOR\ntq=max(vColor,vec3(.02));\n#endif\ndiffuseColor.rgb=mix(diffuseColor.rgb*tq,vec3(.92,.94,.97),uSn*smoothstep(.15,.55,ny+(n-.5)*.9))/tq;}";
"""
rep('function AsW_(u){',GX4JS+'function AsW_(u){')
rep('k.trees.length){let Z=new k2(j3,A1,k.trees.length)','k.trees.length){let Z=new k2(SeaV_()==="winter"?TrGe_():j3,A1,k.trees.length)')
rep('ce(X.x,X.y0+.7*X.s,X.z,0,.3*X.s,1.4*X.s,.3*X.s));let n1=SeaC_(c)','ce(X.x,X.y0+1.35*X.s,X.z,0,.24*X.s,2.7*X.s,.24*X.s));let n1=SeaC_(c)')
rep('ce(X.x,X.y0+1.9*X.s,X.z,0,.2*X.s,3.8*X.s,.2*X.s)','ce(X.x,X.y0+1.95*X.s,X.z,X.x,.24*X.s,3.9*X.s,.24*X.s)')
rep('i.forEach((h,f)=>{d[h]=o[f]})','i.forEach((h,f)=>{d[h]=o[f],h.startsWith("light")&&[].concat(o[f].mat).forEach(LmM_)})')
rep('s4.intensity=e?.35:.8','s4.intensity=e?.8:1')
rep('asph:F1.color(12633292)','asph:F1.color(13423326)',2)
rep('{ vec4 w = texture2D(tWin, vWUv);','float gw_ = 0.; { vec4 w = texture2D(tWin, vWUv); gw_ = w.a;')
rep('if (w.a > 0.5) diffuseColor.rgb *= mix(vec3(0.78, 0.82, 0.9), vec3(1.12, 1.05, 0.95), hz);',
 'if (w.a > 0.5) { diffuseColor.rgb *= mix(vec3(0.78, 0.82, 0.9), vec3(1.12, 1.05, 0.95), hz) * mix(0.7, 1.35, smoothstep(0.2, 0.8, fq.y)); float cu = hz < 0.42 ? step(fq.x, 0.31) + step(0.69, fq.x) : hz > 0.88 ? step(0.45, fq.y) : 0.; if (cu > 0.5 && w.a > 0.5) { diffuseColor.rgb = mix(vec3(0.62, 0.58, 0.5), vec3(0.5, 0.56, 0.6), fract(hq * 3.7)) * (0.94 + 0.06 * sin(fq.x * 110.)) / tint; gw_ = 0.; } }')
rep('i.customProgramCacheKey=()=>"facade-win2"','(()=>{let o=i.onBeforeCompile;i.onBeforeCompile=a=>{o(a),a.fragmentShader=a.fragmentShader.replace("#include <roughnessmap_fragment>","#include <roughnessmap_fragment>\\nroughnessFactor=mix(roughnessFactor,.1,gw_);").replace("#include <metalnessmap_fragment>","#include <metalnessmap_fragment>\\nmetalnessFactor=mix(metalnessFactor,.0,gw_);")}})(),i.customProgramCacheKey=()=>"facade-win3"')
# 77. Люди: округлі фігури, коліна, взуття, волосся, кисті, частина — у довгому пальті (ті самі InstancedMesh, +5 викликів)
PPL_JS=r"""function PplG_(){let W=F1.color(16777215),D=F1.color(3158064),H=F1.color(4868682),M=(x,y,z,a,b,c,rx)=>{let m=new T1().makeRotationX(rx||0);m.scale(new K(a,b,c)),m.setPosition(x,y,z);return m},hs=new y4(1,9,6),sp=new y4(1,6,4),ey=new y4(1,4,2),cy=(t,b,h)=>new Ye(t,b,h,7,1,!0),mk=f=>{let b=new F1;f(b);return b.build()};
let arm=b=>{b.addGeometry(sp,M(0,-.01,0,.066,.07,.066),W),b.addGeometry(cy(.06,.047,.3),M(0,-.15,0,1,1,1),W),b.addGeometry(sp,M(0,-.29,0,.048,.05,.048),W),b.addGeometry(cy(.047,.036,.26),M(0,-.29-.125,-.035,1,1,1,.28),W)};
return{torso:mk(b=>{b.addGeometry(cy(.165,.16,.2),M(0,.93,0,1,1,.72),W),b.addGeometry(cy(.205,.16,.38),M(0,1.2,0,1,1,.64),W),b.addGeometry(sp,M(0,1.385,0,.215,.085,.13),W),b.addGeometry(cy(.07,.09,.06),M(0,1.455,.005,1,1,1),W),b.addGeometry(sp,M(0,.84,0,.158,.07,.115),D)}),
head:mk(b=>{b.addGeometry(cy(.05,.055,.12),M(0,1.5,.005,1,1,1),W),b.addGeometry(hs,M(0,1.65,0,.1,.128,.113),W),b.addGeometry(ey,M(0,1.64,-.112,.016,.024,.018),W),b.addGeometry(hs,M(0,1.688,.022,.109,.108,.112),H);for(let x of[-.04,.04])b.addGeometry(ey,M(x,1.668,-.098,.013,.011,.01),D)}),
thigh:mk(b=>{b.addGeometry(sp,M(0,0,0,.088,.08,.09),W),b.addGeometry(cy(.088,.062,.42),M(0,-.21,0,1,1,1),W)}),
shin:mk(b=>{b.addGeometry(sp,M(0,0,0,.062,.062,.062),W),b.addGeometry(cy(.061,.045,.36),M(0,-.18,0,1,1,1),W),b.addGeometry(sp,M(0,-.395,-.045,.05,.045,.13),D)}),
arm:mk(arm),hand:mk(b=>b.addGeometry(sp,M(0,-.575,-.08,.036,.052,.042),W)),coat:mk(b=>b.addGeometry(cy(.163,.235,.5),M(0,.7,0,1,1,.78),W))}}
"""
rep('function AsW_(u){',PPL_JS+'function AsW_(u){')
rep('let e=new De({flatShading:!0}),t=l=>{let d=new k2(l,e,J7)','let G_=PplG_(),e=new De({vertexColors:!0}),e3=new De({vertexColors:!0,side:2}),e2=new De({flatShading:!0}),t=l=>{let d=new k2(l,l.attributes.color?e:e2,J7)')
rep('this.legL=t(s),this.legR=t(s),this.armL=t(i),this.armR=t(i),this.all=[this.torso,this.head,this.pack,this.legL,this.legR,this.armL,this.armR]',
 'this.legL=t(G_.thigh),this.legR=t(G_.thigh),this.armL=t(G_.arm),this.armR=t(G_.arm),this.shL=t(G_.shin),this.shR=t(G_.shin),this.hdL=t(G_.hand),this.hdR=t(G_.hand),this.coat=t(G_.coat),this.coat.material=e3,this.hdL.castShadow=this.hdR.castShadow=this.coat.castShadow=!1,this.all=[this.torso,this.head,this.pack,this.legL,this.legR,this.armL,this.armR,this.shL,this.shR,this.hdL,this.hdR,this.coat]')
rep('this.torso=t(n),this.head=t(a)','this.torso=t(G_.torso),this.head=t(G_.head)')
rep('new Ce(.3,.4,.14);o.translate(0,1.2,.24)','new Ce(.27,.36,.13);o.translate(0,1.2,.19)')
rep('if(P(this.legL,-.1,.85,m),P(this.legR,.1,.85,-m),P(this.armL,-.26,1.5,cu_?.9:-m*.8),P(this.armR,.26,1.5,ph_?.9:cu_?.9:m*.8)',
 'let kn=(x,_,L,q)=>{this.loc.makeRotationX(L).setPosition(_,.85,0),this.m.multiplyMatrices(this.base,this.loc),this.loc.makeRotationX(q).setPosition(0,-.42,0),this.m.multiply(this.loc),x.setMatrixAt(o,this.m)},cs=cu_?0:Math.cos(S)*p,co=c%4===1&&!cu_&&!h.child_;if(P(this.legL,-.09,.85,m),kn(this.shL,-.09,m,-.06-1.5*Math.max(0,cs)),P(this.legR,.09,.85,-m),kn(this.shR,.09,-m,-.06-1.5*Math.max(0,-cs)),P(this.armL,-.225,1.39,cu_?.9:-m*.8),this.hdL.setMatrixAt(o,this.m),P(this.armR,.225,1.39,ph_?.9:cu_?.9:m*.8),this.hdR.setMatrixAt(o,this.m),this.coat.setMatrixAt(o,co?this.base:SeaO_)')
rep('setPosition(.2,1.13,-.47)','setPosition(.235,1.16,-.54)')
rep('this.armR.setColorAt(o,this.col),this.head.setColorAt(o,this.col.setHex(Pt(Xo,c>>>9)))','this.armR.setColorAt(o,this.col),this.coat.setColorAt(o,this.col),this.head.setColorAt(o,this.col.setHex(Pt(Xo,c>>>9))),this.hdL.setColorAt(o,this.col),this.hdR.setColorAt(o,this.col)')
rep('this.legR.setColorAt(o,this.col);for(let v of this.all)','this.legR.setColorAt(o,this.col),this.shL.setColorAt(o,this.col),this.shR.setColorAt(o,this.col);for(let v of this.all)')

# 78. Захід сонця: тепле лише біля сонця, решта неба бузкова, тіні холодні
rep('G.addColorStop(0,"#26375f"),G.addColorStop(.45,"#7a6a98"),G.addColorStop(.8,"#e0977a"),G.addColorStop(1,"#f2b27a")','G.addColorStop(0,"#1d2f5c"),G.addColorStop(.45,"#4f5f92"),G.addColorStop(.75,"#8d7fa6"),G.addColorStop(.93,"#c49aa0"),G.addColorStop(1,"#d0a49c")')
rep('g.fillStyle=nt?"#1a2540":"#f2b27a"','g.fillStyle=nt?"#1a2540":"#d0a49c"')
rep('let x=W*.583,y=H*.44,S=g.createRadialGradient','let x=W*.583,y=H*.44;g.save(),g.translate(x,H*.49),g.scale(1,.3);let w=g.createRadialGradient(0,0,10,0,0,330);w.addColorStop(0,"rgba(255,150,70,.95)"),w.addColorStop(.45,"rgba(248,140,90,.55)"),w.addColorStop(1,"rgba(230,130,110,0)"),g.fillStyle=w,g.fillRect(-W,-H*2,W*2,H*4),g.restore();let S=g.createRadialGradient')
rep('new b1(nt?1713472:15905402)','new b1(nt?1713472:12623772)')
rep('s4.color.set(r?2833771:16764838),s4.groundColor.set(r?724760:5917248),s4.intensity=r?1.1:.9','s4.color.set(r?2833771:9414100),s4.groundColor.set(r?724760:5522256),s4.intensity=r?1.1:1.05')
rep('u2.color.set(r?8361944:16751181),u2.intensity=r?.3:1.8','u2.color.set(r?8361944:16750158),u2.intensity=r?.3:2.3')

# 79. Аварії: кузов мнеться в місці удару, уламки, дим, розбиті ліхтарі, камера показує удар, картка результату — після неї
CRS_JS=r"""var CrL_=[],CrE_=null,CrC_=null,CrP_=null,CrS_=null,CrO_=null;
// ділить трикутники біля удару навпіл по найдовшому ребру: рішення залежить лише від ребра, тож щілин нема
function CrTes_(G,T,hp,R,L){let g=G.clone(),ix=G.index,names=Object.keys(G.attributes),n=ix?ix.count:G.attributes.position.count,A=names.map(k=>G.attributes[k]),sz=A.map(a=>a.itemSize),pi=names.indexOf("position"),out=names.map(()=>[]),cnt=0,rd=i=>A.map((a,q)=>{let r=[];for(let c=0;c<sz[q];c++)r.push(a.getComponent(i,c));return r}),
ed=(a,b)=>{let p=T(a[pi]),q=T(b[pi]),dx=q[0]-p[0],dy=q[1]-p[1],dz=q[2]-p[2],l=Math.hypot(dx,dy,dz);if(l<=L)return 0;let t=Math.max(0,Math.min(1,((hp[0]-p[0])*dx+(hp[1]-p[1])*dy+(hp[2]-p[2])*dz)/(l*l)));return Math.hypot(p[0]+dx*t-hp[0],p[1]+dy*t-hp[1],p[2]+dz*t-hp[2])<R?l:0},
mid=(a,b)=>a.map((v,q)=>v.map((x,c)=>(x+b[q][c])/2)),st=[];
let GR=G.groups.length?G.groups:[{start:0,count:n,materialIndex:0}],gr=[];for(let q of GR){let c0=cnt;for(let i=q.start;i<Math.min(n,q.start+q.count);i+=3)st.push([rd(ix?ix.getX(i):i),rd(ix?ix.getX(i+1):i+1),rd(ix?ix.getX(i+2):i+2)]);
while(st.length){let t=st.pop(),e=[ed(t[0],t[1]),ed(t[1],t[2]),ed(t[2],t[0])],m=Math.max(e[0],e[1],e[2]);if(m>0&&cnt+st.length<4e4){let k=e.indexOf(m),a=t[k],b=t[(k+1)%3],c=t[(k+2)%3],h=mid(a,b);st.push([a,h,c],[h,b,c]);continue}for(let v of t)for(let q=0;q<v.length;q++)for(let x of v[q])out[q].push(x);cnt++}gr.push([c0*3,(cnt-c0)*3,q.materialIndex])}
let F=new y2(1,1).attributes.position.constructor;g.index=null,g.clearGroups();G.groups.length&&gr.forEach(q=>g.addGroup(...q));names.forEach((k,q)=>g.setAttribute(k,new F(out[q],sz[q])));return g}
// зсув точки (метри, система авто): удар у грань f (0 — вздовж, 1 — збоку), знак sg
function CrFn_(H){return p=>{let a=H.f?0:2,t=H.f?2:0,dp=H.sg*(H.p[a]-p[a]);dp<0&&(dp=0);let dt=p[t]-H.p[t],w=Math.exp(-dt*dt/(H.R*H.R))*Math.exp(-dp/.85)*(p[1]>1.25?Math.max(.12,1-(p[1]-1.25)*2.2):1);if(w<.02)return[0,0,0];
let n=Math.sin(p[0]*9.1+p[2]*7.3+H.k)*.5+Math.sin(p[1]*13.7-p[t]*11.9+H.k*2)*.35+Math.sin(p[0]*23+p[1]*19+p[2]*21)*.15,r=[0,0,0];r[a]=-H.sg*H.D*w*(.86+.3*n),r[t]=H.D*w*n*.22,r[1]=H.D*w*(p[1]>.62?.32*Math.max(0,n+.35)*(H.f?0:1):-.1*n);return r}}
function CrGeo_(G,s,o,H,tes){let T=p=>[p[0]*s[0]+o[0],p[1]*s[1]+o[1],p[2]*s[2]+o[2]],g=tes?CrTes_(G,T,H.p,H.R+.75,.24):G.clone(),P=g.attributes.position,N=g.attributes.normal,fn=CrFn_(H),n=P.count,mv=new Uint8Array(n);
for(let i=0;i<n;i++){let d=fn(T([P.getX(i),P.getY(i),P.getZ(i)]));if(d[0]||d[1]||d[2])mv[i]=1,P.setXYZ(i,P.getX(i)+d[0]/s[0],P.getY(i)+d[1]/s[1],P.getZ(i)+d[2]/s[2])}
if(tes&&N){let a=new K,b=new K,c=new K;for(let i=0;i<n;i+=3){if(!mv[i]&&!mv[i+1]&&!mv[i+2])continue;a.fromBufferAttribute(P,i),b.fromBufferAttribute(P,i+1),c.fromBufferAttribute(P,i+2),b.sub(a),c.sub(a),b.cross(c);if(b.lengthSq()<1e-14)continue;b.normalize();for(let j=0;j<3;j++)N.setXYZ(i+j,b.x,b.y,b.z)}}
P.needsUpdate=!0,g.boundingSphere=null,g.boundingBox=null;return g}
function CrDent_(c,H){if(!c||!c.body)return null;let b=c.body,s=b.scale.toArray(),o=[b.position.x,b.position.y,b.position.z],same=b.geometry===c.gB,E=CrL_.find(q=>q.c===c);E||(E={c,g0:b.geometry,B0:c.gB,F0:c.gF,x0:c.ext&&c.ext.geometry,li:[]},CrL_.push(E));
let old=[E.g1,E.B1,E.F1,E.x1];if(c.gB)E.B1=CrGeo_(E.B1||c.gB,s,o,H,!0),E.F1=E.F1?CrGeo_(E.F1,s,o,H,!0):CrGeo_(c.gF,s,o,H,!0);else E.g1=CrGeo_(E.g1||b.geometry,s,o,H,!0);
if(c.ext)E.x1=CrGeo_(E.x1||c.ext.geometry,[1,1,1],[0,0,0],H,!1);for(let g of old)g&&g.dispose();
let fn=CrFn_(H);for(let L of[c.tail,c.sigL,c.sigR,c.head,c.dim])for(let m of L){let d=fn(m.position.toArray()),l=Math.hypot(d[0],d[1],d[2]);if(l>.03)E.li.push([m,m.position.clone(),m.scale.clone()]),l>.16?m.scale.setScalar(0):m.position.set(m.position.x+d[0],m.position.y+d[1],m.position.z+d[2])}
for(let w of c.wh||[]){let d=fn(w.position.toArray()),k=H.f?0:2;if(Math.abs(d[k])>.05)E.li.push([w,w.position.clone(),w.scale.clone()]),w.position.setComponent(k,w.position.getComponent(k)+d[k]*.45)}
E.near=same,CrSw_(E,!0);return E}
function CrSw_(E,on){let c=E.c;if(E.on===on)return on&&CrAp_(E);E.on=on,CrAp_(E)}
function CrAp_(E){let c=E.c,on=E.on;if(E.B0){c.gB=on?E.B1:E.B0,c.gF=on?E.F1:E.F0,c.body.geometry=c.nr?c.gB:c.gF}else c.body.geometry=on?E.g1:E.g0;c.ext&&E.x0&&(c.ext.geometry=on?E.x1:E.x0)}
function CrClr_(){for(let E of CrL_){E.on=!1,CrAp_(E);for(let i=E.li.length-1;i>=0;i--){let[m,p,s]=E.li[i];m.position.copy(p),m.scale.copy(s)}for(let g of[E.g1,E.B1,E.F1,E.x1])g&&g.dispose()}CrL_=[],CrC_=null,CrP_&&(CrP_.visible=!1,CrP_.L=[]),CrS_&&CrS_.forEach(q=>q.visible=!1);CrS_&&(CrS_.t=null)}
function CrLoc_(b,x,z,vx,vz){let s=Math.sin(b.a),c=Math.cos(b.a),dx=x-b.x,dz=z-b.z,lx=dx*c+dz*s,lz=-(dx*s-dz*c),rv=Math.hypot(vx,vz)||1,f=(b.hw-Math.abs(lx)+.1)/(Math.abs(vx*c+vz*s)/rv+.12)<(b.hl-Math.abs(lz)+.1)/(Math.abs(vx*s-vz*c)/rv+.12)?1:0,sg=(f?lx:lz)<0?-1:1;return{f,sg,p:[f?sg*b.hw:Math.max(-b.hw,Math.min(b.hw,lx)),.62,f?Math.max(-b.hl,Math.min(b.hl,lz)):sg*b.hl]}}
function CrPt_(A,B){let X=0,Z=0,n=0,ins=(b,x,z)=>{let s=Math.sin(b.a),c=Math.cos(b.a),dx=x-b.x,dz=z-b.z;return Math.abs(dx*c+dz*s)<=b.hw+.02&&Math.abs(dx*s-dz*c)<=b.hl+.02};for(let[p,q]of[[A,B],[B,A]]){let s=Math.sin(p.a),c=Math.cos(p.a);for(let i of[-1,1])for(let j of[-1,1]){let x=p.x+s*p.hl*i+c*p.hw*j,z=p.z-c*p.hl*i+s*p.hw*j;ins(q,x,z)&&(X+=x,Z+=z,n++)}}
return n?[X/n,Z/n]:[(A.x*B.hl+B.x*A.hl)/(A.hl+B.hl),(A.z*B.hl+B.z*A.hl)/(A.hl+B.hl)]}
function CrHit_(m,t,bx){try{if(m!==E1||!o2||m.result||t.rw_)return;let T=performance.now();if(t.__cr&&m.t-t.__cr<3)return;let pv=m.v,tv=t.v||0,vx=Math.sin(m.a)*pv-Math.sin(t.a)*tv,vz=-Math.cos(m.a)*pv+Math.cos(t.a)*tv,rv=Math.hypot(vx,vz);if(rv<1)return;t.__cr=m.t;CrE_=m;
let A=m.box(),q=CrPt_(A,bx),D=Math.max(.14,Math.min(.85,.12+rv*.055)),R=.75+Math.min(.45,rv*.03),k=(t.id||1)*1.7%6,ha=CrLoc_(A,q[0],q[1],vx,vz),hb=CrLoc_(bx,q[0],q[1],vx,vz);
Object.assign(ha,{D,R,k}),Object.assign(hb,{D,R,k:k+2});CrDent_(o2.player,ha);let vw=o2.cars.get(t.id),E=vw&&CrDent_(vw,hb);if(E){let j=Math.min(.28,rv*.02);E.t=t,E.sx=vx/rv*j,E.sz=vz/rv*j,E.sr=(hb.f?hb.p[2]/bx.hl*hb.sg:-hb.p[0]/bx.hw*hb.sg)*Math.min(.2,rv*.014),E.t0=T}
t.kind!=="parked"&&t.kind!=="broken"&&(t.hazard=!0,t.crT_=m.t+5,t.crV_=1);SwS_.bv-=Math.min(2.2,rv*.16);CrFx_(q[0],q[1],vx,vz,rv,E&&t.color);
if(rv>2.5&&!(/dbg=1/.test(location.search)&&!window.__crcam)){CrC_={x:q[0],z:q[1],a:m.a,t0:T,m,dur:2600,ph:h3,ex:m.cfg.mode!=="learn"};CrC_.ex||(h3=!0)}}catch(e){console.warn(e)}}
function CrFx_(x,z,vx,vz,rv,col){if(!GlT_||!GlP_)return;if(!CrP_)CrP_=new k2(new Ce(1,1,1),new De({flatShading:!0}),44),CrP_.frustumCulled=!1,CrP_.castShadow=!1,CrP_.L=[];CrP_.parent!==ge&&ge.add(CrP_);let n=w2==="low"?16:44,C=[2303532,2303532,13625599,13625599,16755200,14032922,col||10066329],c=new b1;CrP_.L=[];for(let i=0;i<n;i++){let a=Math.random()*6.283,s=.6+Math.random()*Math.min(5,rv*.4);CrP_.L.push({x,y:.5+Math.random()*.4,z,vx:Math.cos(a)*s+vx*.25,vy:1+Math.random()*Math.min(3.6,rv*.3),vz:Math.sin(a)*s+vz*.25,r:Math.random()*6,w:(Math.random()-.5)*16,s:.03+Math.random()*.06,f:Math.random()});CrP_.setColorAt(i,c.setHex(C[i%C.length]))}CrP_.count=n,CrP_.instanceColor.needsUpdate=!0,CrP_.visible=!0,CrP_.on=!0,CrP_.lt=performance.now();
if(rv>7){if(!CrS_)CrS_=[0,1,2,3,4].map(()=>{let q=new J1(GlP_,new be({map:GlT_,color:13225172,transparent:!0,opacity:0,depthWrite:!1}));q.renderOrder=4,ge.add(q);return q});CrS_.forEach(q=>{q.parent!==ge&&ge.add(q)}),CrS_.t=performance.now(),CrS_.x=x,CrS_.z=z}}
var CrM_=null,CrQ_=null;
function CrU_(){let T=performance.now();if(CrE_&&CrE_!==E1){CrClr_(),CrE_=null}if(!CrE_||I1)return;let rp=RpS_&&RpS_.on,pre=rp&&(RpS_.k_||0)<(RpS_.n_||0)-3;
for(let E of CrL_){if(E.on===pre)CrSw_(E,!pre);if(E.t&&!pre&&(E.t.kind==="parked"||E.t.kind==="broken"||CrE_.result||E.t.crV_)){let k=1-Math.exp(-(T-E.t0)/140);E.c.group.position.x+=E.sx*k,E.c.group.position.z+=E.sz*k,E.c.group.rotation.y-=E.sr*k}if(E.t&&E.t.crV_&&!CrE_.result)CrE_.t<E.t.crT_?E.t.v=0:(E.t.crV_=0,E.t.hazard=!1)}
if(CrP_&&CrP_.on){let dt=Math.min(.05,(T-CrP_.lt)/1e3),mv=!1;CrP_.lt=T;CrM_||(CrM_=new T1,CrQ_=new T1);CrP_.L.forEach((q,i)=>{if(q.y>.03||q.vy>0){mv=!0,q.vy-=9.8*dt,q.x+=q.vx*dt,q.y+=q.vy*dt,q.z+=q.vz*dt,q.r+=q.w*dt;q.y<.03&&(q.vy<-1.2?(q.y=.031,q.vy*=-.3,q.vx*=.5,q.vz*=.5,q.w*=.5):(q.y=.03,q.vy=0))}CrM_.makeRotationY(q.r),q.y>.04&&CrM_.multiply(CrQ_.makeRotationX(q.r*1.3)),CrM_.scale(new K(q.s,q.s*(.25+q.f*.4),q.s*(.6+q.f))),CrM_.setPosition(q.x,q.y,q.z),CrP_.setMatrixAt(i,CrM_)}),CrP_.instanceMatrix.needsUpdate=!0,CrP_.on=mv}
CrP_&&(CrP_.visible=!pre&&CrP_.L.length>0);
let C=CrC_;if(C&&!rp){let k=(T-C.t0)/C.dur;if(k>=1||C.m!==E1){CrC_=null;C.m===E1&&!C.ex&&(h3=C.ph)}else{let s=-1.75+k*.45,a=C.a+s,r=6.3-k*.7,fx=Math.sin(a),fz=-Math.cos(a);fe.position.set(C.x+fx*r,2.5-k*.3,C.z+fz*r),fe.lookAt(C.x,CrK_?-1:.65,C.z),fe.updateMatrixWorld(),o2.setPlayerVisible(!0),v0.group.visible=!1}}
if(CrS_&&CrS_.t){let k=(T-CrS_.t)/1e3;CrS_.forEach((q,i)=>{let u=(k*.45+i/5)%1,e=Math.min(1,k*1.5)*Math.max(0,1-Math.max(0,k-9)/4);q.visible=e>0&&!pre;q.position.set(CrS_.x+Math.sin(i*2.1+k*.4)*.25*(1+u),.8+u*2,CrS_.z+Math.cos(i*1.7)*.25*(1+u)),q.scale.setScalar(.6+u*1.7),q.quaternion.copy(fe.quaternion),q.material.opacity=.42*e*Math.sin(Math.PI*u)});k>13&&(CrS_.t=null)}}
function CrFin_(){let C=CrC_,m=E1;if(!C||C.m!==m){gS();return}m.v=0;setTimeout(()=>{E1===m&&m.result&&gS()},C.dur)}
"""
rep('function AsW_(u){',CRS_JS+'function AsW_(u){')
rep('if(k5(e,this.traffic.body(t).box)){this.fault("crash"','if(k5(e,this.traffic.body(t).box)){CrHit_(this,t,this.traffic.body(t).box),this.fault("crash"',2)
rep('v.v=0,v.s-=.3;continue}m.fault("crash"','v.v=0,v.s-=.3;continue}CrHit_(m,v,{x:v.x,z:v.z,a:v.a,hl:v.len/2,hw:1.1}),m.fault("crash"')
rep('e.type==="finish"&&gS()','e.type==="finish"&&CrFin_()')
rep('SgU_(),CarU_.uSn.value=','SgU_(),CrU_(),CarU_.uSn.value=')
rep('let f=F[k];m.x=f.x','let f=F[k];R.k_=k,R.n_=F.length,m.x=f.x')
# 80. Розбір аварії: швидкість удару, коли почато гальмування, скільки треба було для зупинки, з якої швидкості встигли б.
# Навчання — картка над сценою (пауза до «Їхати далі»), іспит — під помилкою в результаті
CRB_JS=r"""var CrK_=null;
// слід останніх 6 с (10 разів на секунду): швидкість, гальмо, відстань до авто попереду
function CrTr_(m){let q=m.__crT||(m.__crT=[]),l=q[q.length-1];if(l&&m.t-l.t<.095&&m.t>=l.t)return;let sx=Math.sin(m.a),sz=-Math.cos(m.a),g=[];for(let c of m.traffic.cars){let dx=c.x-m.x,dz=c.z-m.z;if(Math.abs(dx)>70||Math.abs(dz)>70||dx*sx+dz*sz<0)continue;g.push(c,Math.hypot(dx,dz)-m.cfg.car.length/2-(c.len||4.4)/2)}q.push({t:m.t,v:m.v,b:!!m.braking,g}),q.length>60&&q.shift()}
function CrRep_(m,t,rv,H){let km=v=>Math.round(v*3.6),mt=v=>{let r=Math.max(1,Math.round(v));return r+" м"},v1=m.v,L=[],a=m.cfg.player.brake*m.grip,q=m.__crT||[],u=(t.v||0)*Math.cos(t.a-m.a),same=(t.v||0)<1||Math.cos(t.a-m.a)>.8,front=!H.f&&H.sg<0,gap=e=>{let i=e?e.g.indexOf(t):-1;return i<0?null:Math.max(0,e.g[i+1])};
L.push("Швидкість у момент удару: "+km(v1)+" км/год"+(front&&same&&u>1?" (авто попереду — "+km(u)+" км/год)":"")+".");
if(!front){L.push(H.f?"Удар прийшов збоку. Перед перехрестям і перестроюванням дивіться ліворуч і праворуч, а не лише вперед.":"Удар прийшов ззаду. Гальмуйте плавно й завчасно, щоб водій позаду встиг зреагувати.");return L}
if(!m.braking&&v1<1.5)return L;
let i=q.length;while(i>0&&q[i-1].b)i--;let on=m.braking&&i<q.length&&m.t-q[i].t>=.25?q[i]:null,v0=on?on.v:v1,re=v0*1,br=v0*v0/(2*a),wet=m.grip<.8;
if(on){let X=gap(on),dt=m.t-on.t;L.push("Гальмувати почали за "+dt.toFixed(1).replace(".",",")+" с до удару"+(X!=null&&same?", коли до авто було "+mt(X):"")+", на швидкості "+km(v0)+" км/год.");
if(X!=null&&same){let nd=Math.max(0,v0-u)**2/(2*a),ok=u+Math.sqrt(2*a*X);nd>X+.5&&L.push("Треба було щонайменше "+mt(nd)+"."+(km(ok)>=5&&km(ok)<km(v0)-1?" З "+Math.floor(ok*3.6)+" км/год ви б встигли.":""))}}
else{L.push(m.braking?"Ви натиснули гальмо лише в момент удару.":"Ви не гальмували.");same&&L[L.length-1]&&(L[L.length-1]+=" Треба було почати щонайменше за "+mt(Math.max(0,v0-u)**2/(2*a))+" до авто.")}
L.push("Зупинка з "+km(v0)+" км/год"+(wet?" (слизько)":"")+": "+mt(re)+" реакція + "+mt(br)+" гальма = "+mt(Math.max(1,Math.round(re))+Math.max(1,Math.round(br)))+".");
L.length<4&&L.push(same?"Тримайте дистанцію "+(wet?4:2)+" секунди: на "+km(v0)+" км/год це "+mt(v0*(wet?4:2))+".":"Перед перехрестям зменшіть швидкість і переконайтеся, що вам дають дорогу.");return L}
function CrCl_(){if(!CrK_)return;CrK_.el.remove(),CrK_=null}
function CrGo_(rp){let C=CrC_;CrCl_(),C&&C.m===E1&&(CrC_=null,h3=C.ph),rp&&RpPlay_()}
function CrCard_(C){RpRec_(C.m,0);let el=document.createElement("div");el.id="crCard",el.setAttribute("role","dialog"),el.setAttribute("aria-label","Розбір аварії");let h=document.createElement("b");h.textContent="Розбір аварії",el.appendChild(h);let ul=document.createElement("ul");for(let x of C.rep){let li=document.createElement("li");li.textContent=x,ul.appendChild(li)}el.appendChild(ul);let r=document.createElement("div"),B=(id,tx,f)=>{let b=document.createElement("button");b.id=id,b.textContent=tx,b.addEventListener("click",e=>{e.preventDefault(),f()}),r.appendChild(b);return b};B("crGo","Їхати далі",()=>CrGo_()),RpS_.last&&RpS_.last.fr.length>3&&B("crRp","Повтор",()=>CrGo_(!0)),el.appendChild(r),x1("toast").parentElement.appendChild(el),x1("toast").hidden=!0,CrK_={el,m:C.m}}
window.addEventListener("keydown",e=>{CrK_&&e.key==="Enter"&&!e.repeat&&(e.preventDefault(),CrGo_())});
"""
rep('function AsW_(u){',CRB_JS+'function AsW_(u){')
rep('checkCollisions(){let e=this.box();','checkCollisions(){CrTr_(this);let e=this.box();',2)
rep('Object.assign(ha,{D,R,k})','let rep_=CrRep_(m,t,rv,ha);(m.__crR||(m.__crR=[])).push({t:m.t,rep:rep_});Object.assign(ha,{D,R,k})')
rep('m,dur:2600,ph:h3,','m,dur:2600,rep:rep_,ph:CrC_&&CrC_.m===m?CrC_.ph:h3,')
rep('if(k>=1||C.m!==E1){CrC_=null','if(!C.ex&&!CrK_&&k>.5&&C.m===E1&&C.rep)CrCard_(C);if(k>=1&&CrK_&&CrK_.m===E1)k=1;if(k>1||k===1&&!CrK_||C.m!==E1){CrC_=null')
rep('if(CrE_&&CrE_!==E1){CrClr_()','if(CrE_&&CrE_!==E1){CrCl_(),CrClr_()')
rep('li.appendChild(line);\nif(!d','li.appendChild(line);{let q=t.code==="crash"&&E1&&(E1.__crR||[]).find(o=>Math.abs(o.t-t.t)<.05);if(q){let u=document.createElement("ul");u.className="crb";for(let x of q.rep){let i=document.createElement("li");i.textContent=x,u.appendChild(i)}li.appendChild(u)}}\nif(!d')
rep('let sh=!!RpS_.last&&!RpS_.on&&(','let sh=!!RpS_.last&&!RpS_.on&&!CrK_&&(')
# 81. Ситуація «передній різко гальмує»: авто попереду їде зі швидкістю потоку, потім екстрено гальмує (на дорогу викотився мʼяч).
# Гальмує так само, як авто учня (з тим самим зчепленням), тож дистанції 2 с завжди вистачає
BRK_JS=r"""var BkBall_=null;
function BkGap_(m,c){return Math.max(0,Math.hypot(c.x-m.x,c.z-m.z)-m.cfg.car.length/2-(c.len||4.4)/2)}
function BkIn_(m,c,L){let g=c.legs&&c.legs[c.leg];return c.kind==="car"&&!c.bus&&g&&g.kind==="lane"&&g.edge===m.edge&&g.lane===L&&(c.x-m.x)*Math.sin(m.a)-(c.z-m.z)*Math.cos(m.a)>0}
function BkS_(m){if(m!==E1||I1||!m.traffic||!m.net)return;let lv=Sit.brk,S=m.__bk||(m.__bk={next:m.t+(lv>1?12+Math.random()*10:60+Math.random()*90),c:null,ph:0}),c=S.c,rel=n=>{c&&(c.bk_=0,c.bkF_=0,S.v0&&(c.v0=S.v0)),S.v0=0,S.c=null,S.ph=0,S.next=m.t+n};if(!lv||m.result)return;
if(S.ph===0){if(m.t<S.next)return;S.next=m.t+2;let E=EvS_.m===m?EvS_:{};if(m.mode!=="edge"||!m.edge||m.change||m.v<6||E.acc||E.kid&&!E.kid.done||m.__em&&m.__em.list&&m.__em.list.length||m.__bus&&m.__bus.list&&m.__bus.list.length||typeof RwS_!=="undefined"&&RwS_&&RwS_.m===m&&RwS_.e.id===m.edge.id)return;
let e=m.edge,L=EvLane_(m,e),xc=m.expectedConn&&m.expectedConn(),rem=(xc&&xc.fromEdge&&xc.fromEdge.id===e.id&&xc.fromS<e.length?xc.fromS:e.length)-m.s;if(rem<150)return;let b=null,bg=1e9;for(let q of m.traffic.cars)if(BkIn_(m,q,L)){let g=BkGap_(m,q);g<bg&&(b=q,bg=g)}
b&&bg>60&&(b=null);if(!b){if(rem<230)return;b=EvCar_(m,e,L,m.s+Math.max(24,m.v*2.4)+4.5,m.v);if(!b)return;b.v=m.v,b.v0=Math.max(9.5,Math.min(12.5,m.v*.97)),b.pf_=1}
if(b.plan&&!b.plan.done&&b.legs[b.leg].path.length-b.s<140)return;S.c=b,S.v0=b.v0,S.ph=1,S.L=L,S.e=e,S.t=m.t,S.w=3+Math.random()*(lv>1?3:6),b.bkF_=1;i4!=="exam"&&m.hint("bk:"+m.t.toFixed(0),"Тримайте дистанцію до авто попереду — щонайменше 2 секунди.");return}
let g=BkGap_(m,c),L=m.mode==="edge"&&m.edge===S.e?EvLane_(m,S.e):-1;
if(S.ph===1){if(L!==S.L||m.change||!BkIn_(m,c,L)||m.t-S.t>30||m.traffic.cars.indexOf(c)<0){rel(lv>1?8:30);return}let p=c.legs[c.leg].path;if(p.length-c.s<45){rel(lv>1?8:30);return}
c.v0=g>m.v*2.3?Math.min(S.v0,Math.max(6.5,m.v*.78)):S.v0;if(m.t-S.t<S.w||m.v<6||c.v<5.5||g<3||g>m.v*2.8||!EvFree_(m,S.e,m.s+g,m.s+g+45))return;c.bk_=1,S.ph=2,S.t=m.t,S.st=0,S.D=c.bkD_={t:m.t,g,v:m.v,r:m.braking?0:null},S.ball={x:c.x,z:c.z,a:c.a,t:m.t,d:Math.min(22,c.v*c.v/(13*Math.max(.3,m.grip))+7)};return}
let D=S.D;D.r===null&&m.braking&&(D.r=m.t-D.t);c.v<.15&&!S.st&&(S.st=m.t);
if(S.st&&m.t-S.st>2.2||m.t-S.t>14){let hit=(m.__crR||[]).some(q=>q.t>=D.t),near=L===S.L&&g<25;rel(lv>1?22+Math.random()*18:120+Math.random()*120);!hit&&near&&i4!=="exam"&&m.hint("bk2:"+m.t.toFixed(0),D.g/Math.max(1,D.v)>=1.8?"Встигли зупинитися. Дистанція була правильна.":"Встигли, але дистанція замала. Тримайте щонайменше 2 секунди.")}}
function BkF_(){let m=E1,B=m&&m.__bk&&m.__bk.ball,k=B?m.t-B.t:9;if(k<4&&k>=0){BkBall_||(BkBall_=new J1(new y4(.13,10,8),new De({color:15022389})));BkBall_.parent!==ge&&ge.add(BkBall_);let s=Math.sin(B.a),c=Math.cos(B.a),u=5.5-3.6*k;BkBall_.visible=!0,BkBall_.position.set(B.x+s*B.d+c*u,.13+Math.abs(Math.sin(k*5))*.25*Math.max(0,1-k/3),B.z-c*B.d+s*u),BkBall_.rotation.z=k*20}else BkBall_&&(BkBall_.visible=!1)}
"""
rep('function AsW_(u){',BRK_JS+'function AsW_(u){')
rep('Sit={em:1,off:1,reg:1,ev:1}','Sit={em:1,off:1,reg:1,ev:1,brk:1}')
i_=s.index('var SitN={');j_=s.index('},SitV=',i_);s=s[:j_]+',brk:"Різке гальмування"'+s[j_:]
rep('checkCollisions(){CrTr_(this);','checkCollisions(){CrTr_(this),BkS_(this);',2)
rep('L=Math.max(-Vn.maxDecel*Math.max(.4,w),L),','L=Math.max(-Vn.maxDecel*Math.max(.4,w),L),c.bk_&&(L=Math.min(L,-6.8*w*(w<.5?.75:1))),')
i_=s.index('laneLogic(e,t,n,s){var R;');s=s[:i_]+'laneLogic(e,t,n,s){if(e.bkF_){e.turn=0;return}var R;'+s[i_+len('laneLogic(e,t,n,s){var R;'):]
rep('SgU_(),CrU_(),','SgU_(),BkF_(),CrU_(),')
rep('if(!m.braking&&v1<1.5)return L;','''if(t.bkD_&&m.t-t.bkD_.t<8&&same){let D=t.bkD_,sc=D.g/Math.max(1,D.v),f=x=>x.toFixed(1).replace(".",",");L.push("Авто попереду різко загальмувало через мʼяч на дорозі. До нього було "+mt(D.g)+" — це "+f(sc)+" с.");L.push(D.r==null?"Ви не гальмували.":D.r<.05?"Ви вже гальмували, але дистанції не вистачило.":"Ви почали гальмувати через "+f(D.r)+" с після нього.");L.push("Тримайте щонайменше "+(m.grip<.8?4:2)+" секунди: на "+km(D.v)+" км/год це "+mt(D.v*(m.grip<.8?4:2))+".");return L}
if(!m.braking&&v1<1.5)return L;''')
# 82. Автобус на зупинці чекав на учня, а учень стояв у черзі за автобусом — затор без кінця.
# Тепер автобус рушає і тоді, коли за ним 6 с стоїть черга
rep('if(b.st==="wait"&&rear<b.trig&&rear>-3)','''if(b.st==="wait"&&!b.bay&&rear>b.trig){let q=m.traffic.cars.some(c=>{if(c.kind!=="car"||c.v>.5)return!1;let g=c.legs&&c.legs[c.leg];if(!g||g.edge!==e||g.kind!=="lane"||g.lane!==o.home)return!1;let d=o.s-(g.s0||0)-c.s;return d>0&&d<16});b.qw=q?(b.qw||0)+dt:0;if(b.qw>6)b.st="sig",b.t=0,o.turn=-1}if(b.st==="wait"&&rear<b.trig&&rear>-3)''')
# 83. Затори: ІІ повертав усю дугу зі швидкістю найкрутішої точки (82 м на 10 км/год) і чекав вільної дороги на весь цей час.
# Довгі дуги — швидше; час звільнення рахується окремо для кожної точки перетину, запас безпеки той самий
rep('function vg(r,e,t,n){','function TvA_(c,L,V){let v=Math.min(V,Math.sqrt(2.2*Math.max(4,c.data.minRadius)));return L>30?Math.max(v,Math.min(V,4.8)):v}function vg(r,e,t,n){')
rep('u=Math.min(a.turnV,Math.sqrt(2.2*Math.max(2,o.data.minRadius))),c=vg(','u=TvA_(o,d.path.length,a.turnV),c=vg(')
rep('_=A=>Math.min(this.cfg.turners.turnV,Math.sqrt(2.2*Math.max(2,A.data.minRadius)));p.kind==="conn"&&p.conn&&(x=Math.min(x,_(p.conn)));','_=(A,l_)=>TvA_(A,l_,this.cfg.turners.turnV);p.kind==="conn"&&p.conn&&(x=Math.min(x,_(p.conn,p.path.length)));')
rep('let A=_(v.conn);x=Math.min(x,Math.sqrt(A*A','let A=_(v.conn,v.path.length);x=Math.min(x,Math.sqrt(A*A')
rep('for(let P=0;P<=d.path.length;P+=1.5)p.push(d.path.pose(P));if(h)for(let P=1.5;P<=Math.min(14,h.path.length);P+=1.5)p.push(h.path.pose(P));','let tq_=(o_,k)=>(o_.tc_=Math.min(c,vg(f+k+e.len+3,e.v,a.accel,u)),o_);for(let P=0;P<=d.path.length;P+=1.5)p.push(tq_(d.path.pose(P),P));if(h)for(let P=1.5;P<=Math.min(14,h.path.length);P+=1.5)p.push(tq_(h.path.pose(P),d.path.length+P));')
rep('T=Math.min(T,(W-P.box.hl-b-.5)/Math.max(c1,.1))','T=Math.min(T,(W-P.box.hl-b-.5)/Math.max(c1,.1)+c-q.tc_)')
# 84. Затори: перед світлофором у смузі не більше 5 нових авто; ліворуч зі спільної смуги на світлофорі ІІ повертає рідше
rep('!this.spawnOk(e,t,n,i,a))return!1;let o=this.nextId++','!this.spawnOk(e,t,n,i,a)||this.qFull_(e,t,n))return!1;let o=this.nextId++')
rep('addCar(e,t,n,s,i,a=30){','qFull_(e,t,n){let S=1/0;for(let f of e.features)f.kind==="signal"&&f.laneStop[t]>n&&(S=Math.min(S,f.laneStop[t]));if(S-n>170)return!1;let k=0;for(let c of this.cars){if(c.kind!=="car")continue;let l=c.legs[c.leg];if(l.kind!=="lane"||l.edge!==e||l.lane!==t)continue;let x=(l.s0||0)+c.s;x<S&&S-x<170&&k++}return k>=5}addCar(e,t,n,s,i,a=30){')
rep('f=d.filter(x=>!h(x)),u=d.filter(h)','f=d.filter(x=>!h(x)&&!(a&&x.ctrl&&x.dir===-1&&this.rng.next()<.65)),u=d.filter(h)')
# 85. Ями: рвані краї, уламки, стінка в тіні й щебінь на дні — 4 малюнки замість 28 чорних куль (28 викликів малювання -> 4)
rep('function W7U_(){',"""function PhHo_(k){let R=n=>KdH_("pt"+k+"_"+n),cv=document.createElement("canvas");cv.width=cv.height=256;let c=cv.getContext("2d"),N=40,rr=[];for(let i=0;i<N;i++){let a=i/N*Math.PI*2;rr.push(78+13*Math.sin(a*2+k*1.7)+9*Math.sin(a*3+k*2.9)+(R("r"+i)-.5)*17)}
let P=(m,dx,dy,j)=>{c.beginPath();for(let i=0;i<N;i++){let a=i/N*Math.PI*2,r=rr[i]*m+(R(j+i)-.5)*7,x=128+dx+Math.cos(a)*r,y=128+dy+Math.sin(a)*r;i?c.lineTo(x,y):c.moveTo(x,y)}c.closePath()};
c.strokeStyle="rgba(24,24,26,.75)";for(let i=0;i<7;i++){let a=(i+R("c"+i))/7*Math.PI*2,x=128+Math.cos(a)*76,y=128+Math.sin(a)*76;c.lineWidth=2.6;c.beginPath();c.moveTo(x,y);for(let j=0;j<4;j++)a+=(R("k"+i+j)-.5)*.9,x+=Math.cos(a)*10,y+=Math.sin(a)*10,x=Math.max(5,Math.min(251,x)),y=Math.max(5,Math.min(251,y)),c.lineTo(x,y);c.stroke()}
P(1.13,0,0,"a"),c.fillStyle="#6d6d6c",c.fill(),P(1.03,0,0,"b"),c.fillStyle="#8b8983",c.fill(),P(.98,0,0,"d"),c.fillStyle="#232325",c.fill(),c.save(),c.clip(),P(.88,9,11,"e"),c.fillStyle="#35322f",c.fill(),P(.7,12,14,"f"),c.fillStyle="#413c38",c.fill();
for(let i=0;i<150;i++){let a=R("ga"+i)*6.283,r=Math.sqrt(R("gr"+i))*74,x=136+Math.cos(a)*r,y=139+Math.sin(a)*r,q=1.5+R("gs"+i)*3.6,l=Math.round(48+R("gl"+i)*62);c.fillStyle="rgba(15,14,13,.55)",c.beginPath(),c.arc(x-1.2,y-1.4,q,0,7),c.fill(),c.fillStyle="rgb("+l+","+(l-4)+","+(l-11)+")",c.beginPath(),c.arc(x,y,q*.85,0,7),c.fill()}
let g=c.createLinearGradient(50,45,150,165);g.addColorStop(0,"rgba(8,8,10,.92)"),g.addColorStop(.42,"rgba(8,8,10,.35)"),g.addColorStop(1,"rgba(8,8,10,0)"),c.fillStyle=g,c.fillRect(0,0,256,256),c.restore();
for(let i=0;i<26;i++){let a=R("ua"+i)*6.283,r=92+R("ur"+i)*30,q=1.4+R("us"+i)*3.4,x=128+Math.cos(a)*r,y=128+Math.sin(a)*r;c.fillStyle="rgba(20,20,22,.5)",c.fillRect(x+1,y+1,q*1.6,q*1.3),c.fillStyle=R("uc"+i)<.5?"#77756f":"#4c4b4a",c.fillRect(x,y,q*1.6,q*1.3)}
let t=new i3(cv);t.colorSpace="srgb",t.anisotropy=4;return new De({map:t,transparent:!0,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-3})}
function W7U_(){""")
rep('mm=new be({color:1184274,polygonOffset:!0,polygonOffsetFactor:-2}),rm=new be({color:7631988,polygonOffset:!0,polygonOffsetFactor:-1}),gg=new y4(1,10,6);','hs_=[[],[],[],[]];')
rep('let h=new J1(gg,mm),r=.4+KdH_("r"+i+e.id)*.5,k=.7+KdH_("q"+i)*.6;h.scale.set(r,.02,r*k),h.position.set(p.x,.05,p.z),h.rotation.y=KdH_("a"+i)*3;let w=new J1(gg,rm);w.scale.set(r*1.18,.015,r*k*1.18),w.position.set(p.x,.045,p.z),w.rotation.y=h.rotation.y,S.g.add(w,h)}','let r=.4+KdH_("r"+i+e.id)*.5,k=.75+KdH_("q"+i)*.5;hs_[i%4].push(new T1().makeRotationY((KdH_("a"+i)-.5)*1.6).scale(new K(r*3.7,1,r*k*3.7)).setPosition(p.x,.05,p.z))}let hg_=W7U_.g||(W7U_.g=new y2(1,1).rotateX(-Math.PI/2)),hm_=W7U_.m||(W7U_.m=[0,1,2,3].map(PhHo_));hs_.forEach((L,j)=>{if(!L.length)return;let q=new k2(hg_,hm_[j],L.length);L.forEach((x,n)=>q.setMatrixAt(n,x)),q.frustumCulled=!1,q.receiveShadow=!0,S.g.add(q)});')
# 86. Світлофор переходу поруч із перехрестям (до 40 м) працював урозбіг: перший зелений, другий за 3 м — червоний.
# Зсуваємо фазу переходу так, щоб для авто він був зелений разом із перехрестям; самі перехрестя не змінюємо
rep('function CtInit(m){if(m.__ctl!==void 0)return m.__ctl;let N=m.net;if(!N||!N.controllers||!m.steps||!N.edge)return m.__ctl=null;',"""function SgSync_(N,cf){let X=new Map;for(let e of N.edgeList||[]){let s=(e.features||[]).filter(f=>f.kind==="signal"&&f.ctrl&&f.group);for(let a of s)if(/^X_/.test(a.ctrl))for(let b of s){let d=Math.abs(a.s-b.s);b.ctrl!==a.ctrl&&d<40&&(X.has(a.ctrl)||X.set(a.ctrl,[]),X.get(a.ctrl).push({a,b,d}))}}
let done=new Set,fx=q=>!/^X_/.test(q.b.ctrl)||done.has(q.b.ctrl),L=[...X.keys()];while(L.length){let i=L.findIndex(k=>X.get(k).some(fx)),k=L.splice(Math.max(0,i),1)[0],P=X.get(k).filter(fx),c=N.controllers.get(k);done.add(k);if(!c||!P.length)continue;let bo=c.offset||0,bs=1/0;for(let j=0;j<cf.cycle;j++){let n=0,st=0;for(let q of P)for(let t=0;t<cf.cycle;t++){let o=N.light(q.b.ctrl,q.b.group,t,cf),x=(c.offset=j,N.light(k,q.a.group,t,cf)),og=o==="green"||o==="greenBlink",xg=x==="green"||x==="greenBlink";og&&!xg?n+=100:og===xg||n++}n<bs&&(bs=n,bo=j)}c.offset=bo}}
function CtInit(m){if(m.__ctl!==void 0)return m.__ctl;let N=m.net;if(!N||!N.controllers||!m.steps||!N.edge)return m.__ctl=null;for(let c of N.controllers.values())c.__f=null;m.cfg&&m.cfg.signals&&SgSync_(N,m.cfg.signals);""".replace(',st=0',''))
# 87. Односмугова вулиця з єдиним поворотом у кінці: у черзі перед світлофором менше авто, частина звертає у двори
rep('if(S-n>170)return!1;let k=0;','let o1=e.n===1&&!e.next.length&&e.kind==="street"&&S<1/0,w_=o1?700:170;if(S-n>w_)return!1;let k=0;')
rep('x<S&&S-x<170&&k++}return k>=5}','x<S&&S-x<w_&&k++}return k>=(o1?3:5)}')
rep('this.rng.next()<b*(f.length>1?1.3:1)','this.rng.next()<(t.n===1&&!t.next.length&&t.kind==="street"?.6:b*(f.length>1?1.3:1))')
# 88. Автобус пропускав авто з двору, рушав через 10 с, скидав лічильник і знову ставав — вічний затор. Тепер, рушивши, їде щонайменше 9 с
rep('rl=(b.stk||0)>10,','rl=(b.stk||0)>10,rk_=(rl?(b.rl_=9):(b.rl_=Math.max(0,(b.rl_||0)-dt)))>0,')
rep('cn&&!rl&&ds>-3','cn&&!rk_&&ds>-3')
# 89. Тестовий автопілот (?auto=1, учні його не бачать) застрягав посеред перестроювання: не починає без місця збоку,
# а простоявши 4 с у взаємному «після вас», рушає впритул, як людина
def repAuto_(old,new):
    global s
    i=s.rfind('laneBlocker(h,_),L=t.prepDistances()');b=s.rfind('controls(e){',0,i);e=s.find('merging(e,t){',i);q=s[b:e]
    assert q.count(old)==1,(q.count(old),old)
    s=s[:b]+q.replace(old,new)+s[e:]
repAuto_('let P=this.carsAhead(40,1.8,n.changing?0:6);','let P=this.carsAhead(40,1.8,n.changing?0:6);if((this.stl_=s<.3&&n.changing&&(P<1.3||this.tg_<1.3)?(this.stl_||0)+e:Math.max(0,(this.stl_||0)-e*.5))>4){let G=this.carsClose_();P=Math.max(P,G),a=Math.max(a,G),i=Math.min(i,2)}if(!this.o.noBypass)for(let c of t.traffic.cars){let q=c.bus;if(!q||q.e!==h||q.st!=="sig"&&q.st!=="go"||Math.abs(n.d-q.dR)>1.8)continue;let r=c.s-6-n.s-o;r>1&&r<60&&(a=Math.min(a,Math.max(0,r-5)))}')
repAuto_('a=Math.min(a,this.turnerGap());let S=this.baseLane(h)','a=Math.min(a,(this.tg_=this.turnerGap()));let S=this.baseLane(h)')
repAuto_('U=(this.o.noSignals||this.sigWait>3.3)&&!v&&','U=(this.o.noSignals||this.sigWait>3.3)&&(!v||this.sigWait>15&&!v.stat&&v.rel<0&&(-v.rel-4.6)/Math.max(.5,v.v-s)>1.8)&&')
repAuto_('U&&(s>=1.05||n.s>=h.length-.6?t.changeLane(x)','U&&this.carsAhead(40,1.8,0)>2&&!this.sideBusy_(x)&&(s>=1.05||n.s>=h.length-.6?t.changeLane(x)')
i_=s.rfind('laneBlocker(h,_),L=t.prepDistances()');b_=s.rfind('controls(e){',0,i_)
s=s[:b_]+'carsClose_(){let i=this.sim.player,a=Math.sin(i.a),o=-Math.cos(i.a),l=40;for(let c of this.sim.traffic.cars){let w=c.x-i.x,y=c.z-i.z,R=w*a+y*o,P=w*-o+y*a,x=c.a-i.a,hw=c.hw||.9,hl=c.len/2,_=Math.abs(Math.sin(x))*hl+Math.abs(Math.cos(x))*hw,v=Math.abs(Math.cos(x))*hl+Math.abs(Math.sin(x))*hw;R>0&&R<40&&Math.abs(P)<1.05+_&&(l=Math.min(l,R-v-2.2+.6))}return l}sideBusy_(k){let i=this.sim.player,a=Math.sin(i.a),o=-Math.cos(i.a);return this.sim.traffic.cars.some(c=>{let w=c.x-i.x,y=c.z-i.z,R=w*a+y*o,P=(w*-o+y*a)*k;return R>-(3+c.len/2)&&R<7+c.len/2&&P>.9&&P<6.2&&!(c.legs&&c.legs[c.leg]&&c.legs[c.leg].kind==="lane"&&P>5)&&c.kind!=="parked"&&Math.cos(c.a-i.a)>-.3})}'+s[b_:]
# 90. Вічні затори ІІ: 1) авто зникло, а його «бронь» повороту лишилась; 2) за зламаною машиною стояли довіку біля суцільної
# або коли в сусідній смузі теж хтось стоїть; 3) автобус не помічав чергу далі 16 м
rep('lockFree(e,t){return!e||!this.locks.has(e)||this.locks.get(e)===t}','lockFree(e,t){if(!e||!this.locks.has(e))return!0;let o=this.locks.get(e);if(o===t)return!0;if(o>0&&!this.cars.some(c=>c.id===o)&&!(this.riders&&(!this.riders.list||this.riders.list.some(c=>c.id===o))))return this.locks.delete(e),!0;return!1}',2)
rep('if(u&&!e.commit&&e.plan.turnLeg===e.leg+1&&this.inLane(','{let q=e.v<.3&&this.byId.get(e.leadId);e.wt_=q&&q.kind!=="car"&&q.kind!=="bus"?(e.wt_||0)+t:0}if(u&&!((e.wt_||0)>3)&&!e.commit&&e.plan.turnLeg===e.leg+1&&this.inLane(')
rep('let m=f&&h<120||u&&h<60||h<30,b=0;','let m=(f&&h<120||u&&h<60||h<30)&&!(e.wt_>14),b=0;')
rep('let _=v=>!this.inLane(e,n,v,-10,40,L=>L.kind==="static");S&&','let _=v=>!this.inLane(e,n,v,-10,e.wt_>8?18:40,L=>L.kind==="static");S&&')
rep('(w||!this.solidAt(o,c,y))&&(h>','(w||e.wt_>14||!this.solidAt(o,c,y))&&(h>')
rep('return d>0&&d<16});b.qw=q','return d>0&&d<32});b.qw=q')
i_=s.rfind('laneBlocker(h,_),L=t.prepDistances()');j_=s.find('!this.inSolid(h,n.s)',i_)
s=s[:j_]+'(!this.inSolid(h,n.s)||s<.3&&this.sigWait>20)'+s[j_+len('!this.inSolid(h,n.s)'):]
c_=s.rfind('if(c.kind!=="car"&&f.mode==="edge"',0,i_);s=s[:c_]+'if(c.kind!=="car"&&c.kind!=="bus"&&f.mode==="edge"'+s[c_+len('if(c.kind!=="car"&&f.mode==="edge"'):]
# 91. Авто, що виїхало на перехрестя для повороту, після 15 с очікування звільняє його з меншим запасом (учня пропускає як раніше)
rep('let S=this.cfg.rules.pedConflictMargin+1.5;for(let P of o.crossings)if(s.conflict(P.crossing.id,P.u-2.5,P.u+2.5,S))return this.no("ped "+P.crossing.id);if((h==null','g?e.pw_==null&&(e.pw_=t):e.pw_=null;let ur_=g&&t-e.pw_>15,S=this.cfg.rules.pedConflictMargin+1.5;for(let P of o.crossings)if(s.conflict(P.crossing.id,P.u-2.5,P.u+2.5,S))return this.no("ped "+P.crossing.id);if((h==null')
rep('if(T<c+(P.id===0?a.marginPlayer:a.marginAI))return this.no(`tta','if(T<(ur_&&P.id!==0?Math.min(c,4):c+(P.id===0?a.marginPlayer:a.marginAI)))return this.no(`tta')
# 92. Авто, що висунулось на перехрестя й уперлося в учня, здає назад до 4 м і пропускає; автопілот не чекає довіку авто, яке саме йому поступається
rep('function BusStep(m,dt){','function JmU_(m,dt){let T=m.traffic;if(!T||!T.cars||m.v>.3){m.jm_=0;return}if((m.jm_=(m.jm_||0)+dt)<5)return;for(let c of T.cars){if(c.kind!=="car"||c.commit||c.pw_==null)continue;if(c.jh_>m.t){c.v=0;continue}if(!(c.jb_>0)&&(c.v>.1||m.t-c.pw_<12||Math.hypot(c.x-m.x,c.z-m.z)>7.5))continue;let l=c.legs[c.leg];if(!l||l.kind!=="lane"||c.s<5||!m.edge||l.edge===m.edge||Math.cos(c.a-m.a)>.85||(m.x-c.x)*Math.sin(c.a)-(m.z-c.z)*Math.cos(c.a)<0)continue;c.jb_=(c.jb_||0)+.9*dt;let fr=!T.cars.some(q=>{if(q===c)return!1;let g=q.legs&&q.legs[q.leg];if(!g||g.edge!==l.edge||g.lane!==l.lane)return!1;let d=(l.s0||0)+c.s-(g.s0||0)-q.s;return d>0&&d<(c.len+q.len)/2+1});if(c.jb_>4||!fr){c.jb_=0;c.jh_=m.t+8;continue}c.v=0;c.s-=.9*dt}}function BusStep(m,dt){JmU_(m,dt);')
repAuto_('T5(M,U.toTheta,t.traffic.ringBodies(M,U),0,t.cfg.rules.ringYieldTime+2)||this.merging(x,U)','T5(M,U.toTheta,t.traffic.ringBodies(M,U),0,t.cfg.rules.ringYieldTime+2)||(this.mg_=s<.3?(this.mg_||0)+e:0)<8&&this.merging(x,U)')
# 93. Автобус після 10 с простою рушав просто в учня, що стоїть поруч: тепер учня поруч він чекає завжди
rep('else if(!rl&&Math.abs(ds)<6+L1+1.2','else if((!rl||x===m.x&&z===m.z)&&Math.abs(ds)<6+L1+1.2')
# 94. Автобус, обʼїжджаючи припаркованих, ліз у ліву смугу перед учнем (дивився назад лише на 16 м): тепер зважає на швидкість учня
rep('if(need){b.oxT===0&&(e.n>1&&cl(dL,-16,24)','let pd_=m.s-o.s,pb_=m.mode==="edge"&&m.edge===e&&Math.abs(m.d-dL)<2.3&&pd_<8&&pd_>-(12+3*m.v);pb_&&b.oxT<0&&b.ox>-.9&&(b.oxT=0);if(need){b.oxT===0&&(e.n>1&&!pb_&&cl(dL,-16,24)')
# 95. Налаштування на телефоні: кнопки спрацьовували від дотику, ще до прокручування. У вікнах, що прокручуються, — лише повноцінне натискання
rep('function Ee(r,e){x1(r).addEventListener("pointerdown",t=>{t.preventDefault(),e()})}','function Ee(r,e){let b=x1(r),q=()=>b.closest("#cfgPanel,.card,#crCard");b.addEventListener("pointerdown",t=>{q()||(t.preventDefault(),e())}),b.addEventListener("click",()=>{q()&&e()})}')
# 96. Взаємні очікування: автопілот не чекає авто, що само стоїть і чекає його; автобус у кишені не чекає машин, що стоять позаду
rep('turnerGap(){let e=this.sim,t=e.player,n=Math.sin(t.a),s=-Math.cos(t.a),i=1/0;for(let a of e.traffic.cars){if(!a.plan||a.plan.done)continue;','turnerGap(){let e=this.sim,t=e.player,n=Math.sin(t.a),s=-Math.cos(t.a),i=1/0;for(let a of e.traffic.cars){if(!a.plan||a.plan.done||a.leadId===0&&a.v<.3)continue;',2)
rep('if(c===o||c.kind==="parked"||c.leadId===o.id)return!1;let q=e.ref.project(c.x,c.z),ds=q.s-o.s;return','if(c===o||c.kind==="parked"||c.leadId===o.id)return!1;let q=e.ref.project(c.x,c.z),ds=q.s-o.s;if(ds<-8&&c.v<.5)return!1;return')
# 99. Лівий поворот, що вливається у вулицю з другою стоп-лінією посеред перехрестя (Стеценка → Виговського): машина, що стоїть далеко попереду на тій самій вулиці, — це черга, а не перешкода «всередині»: заїхати й стати за нею
rep('if(e.id===this.debugId&&console.log("  canTurn",e.id,"body",P.id,P.kind,"v",P.v.toFixed(1),"minT",T.toFixed(2),"Tc",c.toFixed(2),"inside",U),U)return this.no("inside "+P.id);','if(U&&M&&P.kind==="rider"&&P.id!==0){let q_=this.byId.get(P.id),g_=q_&&q_.legs[q_.leg];g_&&g_.kind==="lane"&&g_.edge===o.toEdge&&Z3(o.path,P.box.x,P.box.z,0,o.path.length+5).s>22&&(U=!1)}if(e.id===this.debugId&&console.log("  canTurn",e.id,"body",P.id,P.kind,"v",P.v.toFixed(1),"minT",T.toFixed(2),"Tc",c.toFixed(2),"inside",U),U)return this.no("inside "+P.id);')
# 100. Зміна часу доби без зависання: місто не перебудовується, тіні й шейдери не скидаються (нічні вогні вмикає setNight)
rep('Ee("tod",()=>{X2=ai[(ai.indexOf(X2)+1)%ai.length],fl(X2),T4(w2),HlOn_=X2!=="day",HlL_()})','Ee("tod",()=>{X2=ai[(ai.indexOf(X2)+1)%ai.length],fl(X2),TdQ_=1;try{T4(w2)}finally{TdQ_=0}HlOn_=X2!=="day",HlL_()})')
rep('function T4(r){var i;','var TdQ_=0;function T4(r){var i;')
rep('(i=u2.shadow.map)==null||i.dispose(),u2.shadow.map=null,','TdQ_||((i=u2.shadow.map)==null||i.dispose(),u2.shadow.map=null),')
rep('st&&ad(),I1&&(hd(),p2&&(p2.group.visible=!1)),ge.traverse(a=>{let o=a.material;if(o)for(let l of Array.isArray(o)?o:[o])l.needsUpdate=!0}),x1("qual")','TdQ_?p2&&p2.setNight(X2!=="day",n2==="rain"||n2==="ice"):(st&&ad(),I1&&(hd(),p2&&(p2.group.visible=!1)),ge.traverse(a=>{let o=a.material;if(o)for(let l of Array.isArray(o)?o:[o])l.needsUpdate=!0})),x1("qual")')
# 101. Після удару в навчальному режимі машина учня відходить від перешкоди, а авто, в яке врізались ззаду, за 1,5 с їде далі — без повторного «удару» при старті
rep('function CrHit_(m,t,bx){','function CrSep_(m,t){try{if(m.cfg.mode!=="learn"||m.result||typeof m.updatePose!=="function"||m.mode==="ring")return;let bx=m.traffic.body(t).box,fw=(t.x-m.x)*Math.sin(m.a)-(t.z-m.z)*Math.cos(m.a);if(fw<=0)return;for(let i=0;i<40&&m.s>.1;i++){let e=m.box();e.hl+=.6;if(!k5(e,bx))break;m.s=Math.max(0,m.s-.1),m.updatePose()}m.v=0;t.kind==="car"&&t.crT_&&(t.crT_=Math.min(t.crT_,m.t+1.5))}catch(e){console.warn(e)}}function CrHit_(m,t,bx){')
rep('if(k5(e,this.traffic.body(t).box)){CrHit_(this,t,this.traffic.body(t).box),','if(k5(e,this.traffic.body(t).box)){CrHit_(this,t,this.traffic.body(t).box),CrSep_(this,t),',2)
# 102. Фари й ліхтарі завжди в сцені (вдень — нульова яскравість): кількість джерел світла не змінюється, тож шейдери не перекомпілюються при зміні часу доби
rep('s9.visible=!1;ge.add(s9);','sd.forEach(l=>l.intensity=0);ge.add(s9);')
rep('if(!s9.visible)return;','')
rep('s9.visible=X2!=="day",','sd.forEach(l=>l.intensity=X2!=="day"?380:0),')
rep('t0.value=.15,s9.visible=!1,','t0.value=.15,sd.forEach(l=>l.intensity=0),')
rep('for(let s of f0)s.visible=e;if(!e||++lS%10!==1)return;','let v_=w2!=="low"&&!!(p2&&p2.lampPts&&p2.lampPts.length)&&!I1;for(let s of f0)s.visible=v_;if(!e){for(let s of f0)s.intensity=0;return}if(++lS%10!==1)return;')
rep('a?s.position.set(a.x,7,a.z):s.visible=!1})}','a?(s.position.set(a.x,7,a.z),s.intensity=70):s.intensity=0})}')
# 103. Плавність: кадр показує проміжне положення між кроками фізики (60 Гц) — без смикання на екранах 90/120 Гц і при просіданні кадрів
rep('function gd(r){','var IpN_=0,IpL_=[];function IpS_(m){IpN_++;m.px_=m.x,m.pz_=m.z,m.pa_=m.a,m.pn_=IpN_;let T=m.traffic&&m.traffic.cars;if(T)for(let c of T)c.px_=c.x,c.pz_=c.z,c.pa_=c.a,c.pn_=IpN_;let R=m.riders&&m.riders.list;if(R)for(let c of R)c.px_=c.x,c.pz_=c.z,c.pa_=c.a,c.pn_=IpN_}function IpO_(o,k){if(o.pn_!==IpN_)return;let dx=o.x-o.px_,dz=o.z-o.pz_;if(dx*dx+dz*dz>36)return;let da=o.a-o.pa_;da=da-Math.round(da/6.283185307179586)*6.283185307179586;o.tx_=o.x,o.tz_=o.z,o.ta_=o.a,o.x=o.px_+dx*k,o.z=o.pz_+dz*k,o.a=o.pa_+da*k,IpL_.push(o)}function IpA_(m,k){IpR_();if(!m||!(k>=0&&k<1))return;IpO_(m,k);let T=m.traffic&&m.traffic.cars;if(T)for(let c of T)IpO_(c,k);let R=m.riders&&m.riders.list;if(R)for(let c of R)IpO_(c,k);DbgF_&&window.__ipT&&window.__ipT.push(m.x,m.z,m.tx_!=null&&IpL_[0]===m?m.tx_:m.x,m.tx_!=null&&IpL_[0]===m?m.tz_:m.z)}function IpR_(){for(let i=0;i<IpL_.length;i++){let o=IpL_[i];o.x=o.tx_,o.z=o.tz_,o.a=o.ta_}IpL_.length=0}function gd(r){IpR_();')
rep('for(;Y5>=n&&(m0(E1.step(bi(),n)),Y5-=n,!E1.result););','for(;Y5>=n&&(IpS_(E1),m0(E1.step(bi(),n)),Y5-=n,!E1.result););')
rep('yi>0&&(yi-=e,','!I1&&!h3&&!E1.result&&IpA_(E1,Y5/E1.cfg.dt),yi>0&&(yi-=e,')
rep('o2.manual=(I1?I1.gb:E1.gb).manual,o2.update(I1!=null?I1:E1),','o2.manual=(I1?I1.gb:E1.gb).manual,o2.update(I1!=null?I1:E1),IpR_(),')
# 105. Плавність: запис повтору аварії без сміття в памʼяті — координати машин у Float64Array, кадри перевикористовуються (копія — лише в момент помилки)
rep('if(R.acc>=.1&&!m.result){R.acc=0;let c=[];for(let o of m.traffic.cars)c.push([o,o.x,o.z,o.a]);R.fr.push({x:m.x,z:m.z,a:m.a,v:m.v,c});R.fr.length>80&&R.fr.shift()}','if(R.acc>=.1&&!m.result){R.acc=0;let f=R.fr.length>=80?R.fr.shift():{o:[],d:new Float64Array(192)},T=m.traffic.cars,n=T.length;n*3>f.d.length&&(f.d=new Float64Array(n*3+48));f.x=m.x,f.z=m.z,f.a=m.a,f.v=m.v,f.n=n;let D=f.d,O=f.o;for(let i=0;i<n;i++){let o=T[i];O[i]=o,D[i*3]=o.x,D[i*3+1]=o.z,D[i*3+2]=o.a}O.length=n;R.fr.push(f)}')
rep('(R.last={fr:R.fr.slice(-60),msg:f.message,t:m.t}','(R.last={fr:R.fr.slice(-60).map(q=>({x:q.x,z:q.z,a:q.a,v:q.v,n:q.n,o:q.o.slice(0,q.n),d:q.d.slice(0,q.n*3)})),msg:f.message,t:m.t}')
rep('for(let q of f.c)q[0].x=q[1],q[0].z=q[2],q[0].a=q[3];if(k<F.length-1','for(let i=0;i<f.n;i++){let o=f.o[i];o.x=f.d[i*3],o.z=f.d[i*3+1],o.a=f.d[i*3+2]}if(k<F.length-1')
# 106. Графіка: мʼяка пляма тіні під пішоходами й велосипедистами (як під машинами; 1 виклик малювання на всіх пішоходів); без нового Map щокадру
rep('a=t*t,o=0,l=new Map;for(let h of e.peds.list){if(h.bike)continue;','a=t*t,o=0,l=this.ph2_||(this.ph2_=new Map);l.clear();if(!this.bl_){let g=new y2(.85,.85);g.rotateX(-Math.PI/2);this.bl_=new k2(g,av(),J7),this.bl_.frustumCulled=!1,this.bl_.count=0,this.bl_.renderOrder=1,this.group.add(this.bl_)}for(let h of e.peds.list){if(h.bike)continue;')
rep('this.torso.setMatrixAt(o,this.base),this.head.setMatrixAt(o,this.base);let R=c%3!==0;','this.torso.setMatrixAt(o,this.base),this.head.setMatrixAt(o,this.base),this.bl_.setMatrixAt(o,this.m.makeScale(w,1,w).setPosition(h.x,.035,h.z));let R=c%3!==0;')
rep('o++}this.phase=l;for(let h of this.all)h.count=o,h.instanceMatrix.needsUpdate=!0}','o++}this.ph2_=this.phase,this.phase=l;for(let h of this.all)h.count=o,h.instanceMatrix.needsUpdate=!0;this.bl_.count=o,this.bl_.instanceMatrix.needsUpdate=!0}')
rep('this.wr=t.wr,this.lean.add(n,...this.wheels),this.group.add(this.lean)}','this.wr=t.wr,this.lean.add(n,...this.wheels),this.group.add(this.lean);{let b=new J1(new y2(.75,2.1),av());b.rotation.x=-Math.PI/2,b.position.y=.035,b.renderOrder=1,this.group.add(b)}}')
# 107. Плавність: крен кузова й поворот коліс машин потоку рахуються за реальним часом кадру (раніше — за часом фізики, що стрибав 0/1/2 кроки й смикав крен)
rep('function gd(r){IpR_();','var FdT_=1/60;function gd(r){IpR_();FdT_=Math.min(.1,Math.max(0,(r-y0)/1e3));')
rep('WhU_(h,(d.x-e.player.x)**2+(d.z-e.player.z)**2<2025,n)','WhU_(h,(d.x-e.player.x)**2+(d.z-e.player.z)**2<2025,FdT_)')
rep('h.seen=this.frame,h.setBlob(!0),h.place(d.x,d.z,d.a,d.braking,n)','h.seen=this.frame,h.setBlob(!0),h.place(d.x,d.z,d.a,d.braking,FdT_)')
rep('update(e,t){var d;let n=e.t,s=Math.min(.1,Math.max(0,n-this.lastT));this.lastT=n;','update(e,t){var d;let n=e.t,s=FdR_();this.lastT=n;')
rep('h.seen=this.frame,h.place(d,n,t);','h.seen=this.frame,h.place(d,FdR_(),t);')
rep('h.seen=this.frame,h.place({x:d.x,z:d.z,a:d.a,v:d.speed},n,t);','h.seen=this.frame,h.place({x:d.x,z:d.z,a:d.a,v:d.speed},FdR_(),t);')
rep('var FdT_=1/60;','var FdT_=1/60;function FdR_(){return h3||I1||E1&&E1.result?0:FdT_}')
rep('c.st=(c.st||0)+(st-(c.st||0))*.25;','c.st=(c.st||0)+(st-(c.st||0))*(1-Math.exp(-dt*17));DbgF_&&window.__whT&&(window.__whT.get(c)||window.__whT.set(c,[]).get(c)).push(c.st,c.rl||0,performance.now());')
rep('c.rl=(c.rl||0)+(rl-(c.rl||0))*.15,c.body.rotation.z=c.rl','c.rl=(c.rl||0)+(rl-(c.rl||0))*(1-Math.exp(-dt*10)),c.body.rotation.z=c.rl')
# 108. Стабільність: лічильник плавності — після 60 с їзди, якщо в учня < 30 кадрів/с або > 5% довгих кадрів, один звіт за сеанс у «Помилки» адмінки (модель пристрою, якість, без особистих даних)
rep('var FdT_=1/60;','var FdT_=1/60,PfS_={t:0,n:0,l:0,done:0};function PfC_(d){let S=PfS_;if(S.done||h3||I1||!E1||E1.result||document.visibilityState!=="visible"||!(d>0)||d>.5)return;S.t+=d,S.n++,d>.05&&S.l++;if(S.t<60)return;S.done=1;let f=S.n/S.t,lp=S.l/S.n;if(!(f<30||lp>.05)||!window.__tRep)return;let u=navigator.userAgent,m=/iPhone/.test(u)?"iPhone "+screen.width+"x"+screen.height:/iPad|Macintosh.*Mobile/.test(u)?"iPad":(u.match(/Android[^;]*;\\s*([^;)]+?)(?:\\s+Build|\\))/)||[])[1];m==="K"&&(m="Android");m=m||(/Android/.test(u)?"Android":/Windows/.test(u)?"Windows":/Mac/.test(u)?"Mac":"інше");window.__tRep("Повільно: ~"+Math.round(f/5)*5+" кадрів/с, довгих кадрів ~"+Math.round(lp*20)*5+"%, якість "+({low:"Низька",mid:"Середня",high:"Висока"}[w2]||w2)+", "+m,"perf")}')
rep('FdT_=Math.min(.1,Math.max(0,(r-y0)/1e3));','PfC_((r-y0)/1e3);FdT_=Math.min(.1,Math.max(0,(r-y0)/1e3));')
# 109. Причина в звіті плавності (фізика / малювання / решта, мс на кадр) і авто-якість для цього пристрою: повільно на «Середній» — при найближчій зупинці «Низька» і вона ж на 14 днів (лише якщо якість не вибрана вручну)
rep('var FdT_=1/60,PfS_={t:0,n:0,l:0,done:0};','var FdT_=1/60,PfS_={t:0,n:0,l:0,done:0,p:0,r:0,g:0},PfF_={p:0,r:0,g:0,g0:0},PfQ_=0;')
rep('S.t+=d,S.n++,d>.05&&S.l++;if(S.t<60)return;S.done=1;let f=S.n/S.t,lp=S.l/S.n;','S.t+=d,S.n++,d>.05&&S.l++,S.p+=PfF_.p,S.r+=PfF_.r,S.g+=PfF_.g;if(S.t<60)return;S.done=1;let f=S.n/S.t,lp=S.l/S.n;(f<25||lp>.15)&&w2==="mid"&&!AqUser_()&&(PfQ_=1);')
rep('+", "+m,"perf")}','+", "+m+" · фізика "+(S.p/S.n).toFixed(1)+" мс, малювання "+(S.r/S.n).toFixed(1)+" мс, решта "+Math.max(0,(S.g-S.p-S.r)/S.n).toFixed(1)+" мс"+(PfQ_?" · авто: Низька":""),"perf")}function PfQU_(){if(!PfQ_||h3||I1||!E1||E1.v>.3||w2!=="mid")return;PfQ_=0;try{localStorage.setItem("trainer.qualityAuto3",String(Date.now()))}catch{}T4("low"),Mt("Графіку спрощено до «Низька», щоб їхало плавніше. Змінити: Налаштування → Якість","hint")}')
rep('function gd(r){IpR_();','function gd(r){PfF_.g0=performance.now();IpR_();')
rep('PfC_((r-y0)/1e3);','PfC_((r-y0)/1e3);PfF_.p=PfF_.r=0;')
rep('Y5+=e;let n=E1.cfg.dt;for(;Y5>=n&&(IpS_(E1),m0(E1.step(bi(),n)),Y5-=n,!E1.result););}','Y5+=e;let n=E1.cfg.dt,P0_=performance.now();for(;Y5>=n&&(IpS_(E1),m0(E1.step(bi(),n)),Y5-=n,!E1.result););PfF_.p=performance.now()-P0_}')
rep('B2&&w2==="high"?B2.render():L2.render(ge,fe)','(PfF_.r=performance.now(),B2&&w2==="high"?B2.render():L2.render(ge,fe),PfF_.r=performance.now()-PfF_.r)')
rep('mS(),requestAnimationFrame(gd)}','mS(),PfF_.g=performance.now()-PfF_.g0,PfQU_(),requestAnimationFrame(gd)}')
rep('let a=+localStorage.getItem("trainer.qualityAuto2");','let a3=+localStorage.getItem("trainer.qualityAuto3");if(a3&&Date.now()-a3<12096e5)return"low";let a=+localStorage.getItem("trainer.qualityAuto2");')
# 110. Час відеокарти у звіті плавності (EXT_disjoint_timer_query_webgl2; на iPhone його немає — «—») і повернення якості вгору: якщо після авто-зниження пристрій тримає > 55 кадрів/с — наступного запуску пробуємо вищу; якщо знову повільно — нижча на 30 днів без нових спроб
rep('function PfQU_(){','var GtX_=null,GtQ_=[],GtA_=null,GtN_=0,GtS_=0;function GtB_(){if(PfS_.done)return;if(GtX_===null){try{let g=L2.getContext();GtX_=g.getExtension("EXT_disjoint_timer_query_webgl2")||!1,GtX_&&(GtX_.g=g)}catch{GtX_=!1}}if(!GtX_||GtA_)return;let g=GtX_.g;if(GtQ_.length>6)return;try{GtA_=g.createQuery(),g.beginQuery(GtX_.TIME_ELAPSED_EXT,GtA_)}catch{GtA_=null}}function GtE_(){if(!GtX_)return;let g=GtX_.g;try{GtA_&&(g.endQuery(GtX_.TIME_ELAPSED_EXT),GtQ_.push(GtA_),GtA_=null);let dj=g.getParameter(GtX_.GPU_DISJOINT_EXT);for(;GtQ_.length&&g.getQueryParameter(GtQ_[0],g.QUERY_RESULT_AVAILABLE);){let q=GtQ_.shift(),v=g.getQueryParameter(q,g.QUERY_RESULT);g.deleteQuery(q),!dj&&(GtS_+=v/1e6,GtN_++)}}catch{GtX_=!1}}function PfQU_(){')
rep('(PfF_.r=performance.now(),B2&&w2==="high"','(GtB_(),PfF_.r=performance.now(),B2&&w2==="high"')
rep('mS(),PfF_.g=performance.now()-PfF_.g0,','mS(),GtE_(),PfF_.g=performance.now()-PfF_.g0,')
rep('+" мс"+(PfQ_?" · авто: Низька":"")','+" мс, відеокарта "+(GtN_?(GtS_/GtN_).toFixed(1)+" мс":"—")+(PfQ_?" · авто: Низька":"")')
rep('(f<25||lp>.15)&&w2==="mid"&&!AqUser_()&&(PfQ_=1);','(f<25||lp>.15)&&w2==="mid"&&!AqUser_()&&(PfQ_=1);f>55&&lp<.02&&!AqUser_()&&QuUp_();')
rep('try{localStorage.setItem("trainer.qualityAuto3",String(Date.now()))}catch{}T4("low")','try{let up=+localStorage.getItem("trainer.qualityUp3");localStorage.setItem("trainer.qualityAuto3",String(Date.now()+(up&&Date.now()-up<2592e6?1382e6:0)))}catch{}T4("low")')
rep('function PfQU_(){','function QuUp_(){try{let L=localStorage,n=Date.now(),up=+L.getItem("trainer.qualityUp3");if(up&&n-up<2592e6)return;let a3=+L.getItem("trainer.qualityAuto3"),a2=+L.getItem("trainer.qualityAuto2");if(w2==="low"&&a3&&n-a3<12096e5)L.removeItem("trainer.qualityAuto3"),L.setItem("trainer.qualityUp3",String(n));else if(w2==="mid"&&a2&&n-a2<12096e5&&!(a3&&n-a3<12096e5))L.removeItem("trainer.qualityAuto2"),L.setItem("trainer.qualityUp3",String(n))}catch{}}function PfQU_(){')
# 111. Чіткість на сильних телефонах: на «Високій» адаптивна роздільність може піднятись вище 1.5 (до 2.0) на екранах ×3 (iPhone Pro/Max),
# лише якщо кадри стабільно ~60/с; у цій зоні відкат на крок при < 50 кадр/с (а не 38). Дзеркала — у розмірі на екрані × роздільність (до 2), зі згладжуванням MSAA
rep('var Si=1/60,PS=0;','var Si=1/60,PS=0,JbX_=Math.max(J5,TchD_&&(window.devicePixelRatio||1)>=2.5?Math.min(2,Math.sqrt(42e5/Math.max(1,innerWidth*innerHeight))):J5);')
rep('Si>1/38&&C2>.71?e=Math.max(.7,C2-.25):Si<1/56&&C2<J5&&(e=Math.min(J5,C2+.25))','let jm=w2==="high"?JbX_:J5;C2>J5&&(Si>1/50||w2!=="high")?e=Math.max(J5,C2-.25):Si>1/38&&C2>.71?e=Math.max(.7,C2-.25):Si<1/56&&C2<jm&&(e=Math.min(jm,C2+.25))')
rep('new r2(o,l,{depthBuffer:!0})','new r2(o,l,{depthBuffer:!0,samples:4})')
rep('setHidden(e){for(let t of this.ms)t.el.hidden=e}render(e,t,n,s,i,a){let o=this.renderer,','setHidden(e){for(let t of this.ms)t.el.hidden=e}rsz_(o){let pr_=Math.min(2,Math.max(1,o.getPixelRatio()));for(let R of this.ms){let w_=Math.max(16,Math.round(R.rect.w*pr_)),h_=Math.max(16,Math.round(R.rect.h*pr_));(R.rt.width!==w_||R.rt.height!==h_)&&R.rt.setSize(w_,h_)}return o}render(e,t,n,s,i,a){let o=this.rsz_(this.renderer),')
# 112. Плавні лінії: 1) потертість розмітки і тріщини асфальту гаснуть, коли їхні деталі дрібніші за піксель (fwidth) — без ряботіння вдалині;
# далека розмітка трохи мʼякша за контрастом; 2) осі доріг і розмітки між вершинами — крива Катмулла–Рома (без зламів на дугах), різкі кути (> 50°) не чіпаємо
rep('W(u.mark,"mkw","vec2 p=vWp_.xz;float m=vn_(p*1.6)*.6+vn_(p*5.)*.4;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.34),smoothstep(.42,.78,m)*.8);"',
    'W(u.mark,"mkw","vec2 p=vWp_.xz;float fw_=length(fwidth(p));float m=vn_(p*1.6)*.6+vn_(p*5.)*.4*(1.-smoothstep(.04,.14,fw_));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.34),smoothstep(.42,.78,m)*.8*(1.-smoothstep(.1,.3,fw_)*.6));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.5),smoothstep(.06,.3,fw_)*.35);"')
rep('diffuseColor.rgb*=1.-.35*smoothstep(.025,0.,abs(cr-.7))*step(.58,vn_(p*.03+3.));','float cw_=fwidth(cr);diffuseColor.rgb*=1.-.35*smoothstep(.025+cw_,0.,abs(cr-.7))*(.025/(.025+cw_))*step(.58,vn_(p*.03+3.));')
rep('function eS(r,e=14){let t=[r[0]];for(let n=1;n<r.length;n++){let s=r[n-1],i=r[n],a=Math.ceil(Math.hypot(i.x-s.x,i.z-s.z)/e);for(let o=1;o<a;o++)t.push({x:s.x+(i.x-s.x)*o/a,z:s.z+(i.z-s.z)*o/a});t.push(i)}return t}',
    'function eS(r,e=14){let t=[r[0]],N=r.length,An=(a,b,c)=>{let u=Math.atan2(b.z-a.z,b.x-a.x),v=Math.atan2(c.z-b.z,c.x-b.x),d=Math.abs(v-u);return d>Math.PI?2*Math.PI-d:d};for(let n=1;n<N;n++){let s=r[n-1],i=r[n],L=Math.hypot(i.x-s.x,i.z-s.z),p0=r[n-2],p3=r[n+1],ta=p0?An(p0,s,i):0,tb=p3?An(s,i,p3):0,cv=L>.4&&ta<.87&&tb<.87&&(ta>.035||tb>.035),a=Math.max(Math.ceil(L/e),cv?Math.min(8,Math.ceil(L/1.5),Math.ceil(Math.max(ta,tb)/.05)):1);p0=p0||s,p3=p3||i;for(let o=1;o<a;o++){let q=o/a;if(cv){let q2=q*q,q3=q2*q;t.push({x:.5*(2*s.x+(i.x-p0.x)*q+(2*p0.x-5*s.x+4*i.x-p3.x)*q2+(3*s.x-p0.x-3*i.x+p3.x)*q3),z:.5*(2*s.z+(i.z-p0.z)*q+(2*p0.z-5*s.z+4*i.z-p3.z)*q2+(3*s.z-p0.z-3*i.z+p3.z)*q3)})}else t.push({x:s.x+(i.x-s.x)*q,z:s.z+(i.z-s.z)*q})}t.push(i)}return t}')
# 113. Маршрут 7 — те саме, що 112: стрічки доріг/розмітки між вершинами по кривій Катмулла–Рома; далека розмітка мʼякша за контрастом (fwidth), без ряботіння
rep('function C3(r,e,t,n,s){let i=e.length,','function C3(r,e,t,n,s){e=e.length>2?eS(e,1e9):e;let i=e.length,')
rep('let y1=new J1(V.build(l1?a1:0),W1(F,l1));','let y1=new J1(V.build(l1?a1:0),W1(F,l1));F===-4&&(y1.material.onBeforeCompile=sh=>{sh.fragmentShader=sh.fragmentShader.replace("#include <color_fragment>","#include <color_fragment>\\n{float fw_=length(fwidth(vViewPosition));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.5),smoothstep(.06,.3,fw_)*.35);}")},y1.material.customProgramCacheKey=()=>"mk7");')
# 114. Графіка на iPhone з екраном ×3 (Pro/Max/Plus): на «Високій» — як на ПК: карти рельєфу асфальту/бетону, анізотропія 8, тіні 2048
# (інші телефони без змін; при просіданні спрацьовує наявна авто-якість)
rep('TchD_=!!(window.matchMedia&&matchMedia("(pointer:coarse)").matches),','TchD_=!!(window.matchMedia&&matchMedia("(pointer:coarse)").matches),TpS_=TchD_&&/iPhone/.test(navigator.userAgent)&&(window.devicePixelRatio||1)>=2.9,TwK_=TchD_&&!TpS_,')
rep('...e==="high"&&!TchD_&&(Z!=null&&Z.normal)','...e==="high"&&!TwK_&&(Z!=null&&Z.normal)')
rep('n0(i.concrete,Zl(),e==="high"&&!TchD_)','n0(i.concrete,Zl(),e==="high"&&!TwK_)')
rep('V3=await Do(Math.min(TchD_?4:8,','V3=await Do(Math.min(TwK_?4:8,')
rep('s=e&&!TchD_?2048:1024;','s=e&&!TwK_?2048:1024;')
# 115. Світіння (bloom) фар, світлофорів, ліхтарів і сонця — і на iPhone ×3 на «Високій» (решта телефонів без змін)
rep('if(TchD_||!B2&&w2!=="high")return;let t=iS()','if(TwK_||!B2&&w2!=="high")return;let t=iS()')
# 116. Текстури 2K (Poly Haven, CC0) для асфальту, плитки, трави й бетону — на «Високій» на ПК та iPhone ×3; файли trainer/a2/ (кеш назавжди)
rep('ti=Promise.all([ei(Vo,Yo,Eo,r),ei(Ho,Ko,Jo,r),ei(qo,null,null,Math.min(r,4)),ei(Qo,Fo,Bo,r)','ti=Promise.all([ei((H2_=(TpS_||!TchD_)&&w2==="high")?"a2/asphalt_diff.jpg":Vo,H2_?"a2/asphalt_nor.jpg":Yo,Eo,r),ei(H2_?"a2/paving_diff.jpg":Ho,H2_?"a2/paving_nor.jpg":Ko,Jo,r),ei(H2_?"a2/grass_diff.jpg":qo,null,null,Math.min(r,H2_?8:4)),ei(H2_?"a2/concrete_diff.jpg":Qo,H2_?"a2/concrete_nor.jpg":Fo,Bo,r)')
rep('var ti=null;','var ti=null,H2_=!1;')
# 117. Кольорокорекція у фінальному проході композера (ПК та iPhone ×3 на «Високій»): +8% насиченості, +5% контрасту, легке затемнення країв кадру
rep('#endif\n\n\t\t}`};var zs=class','#endif\n\t\t{vec3 c=gl_FragColor.rgb;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.08);c=(c-.5)*1.05+.5;c*=mix(1.,.88,smoothstep(.35,.85,length(vUv-.5)*1.25));gl_FragColor.rgb=clamp(c,0.,1.);}\n\t\t}`};var zs=class')
# 118. Мʼякі тіні в кутах (SSAO лише за глибиною, без повторного малювання сцени): 8 вибірок, до 60 м від камери; лише в композері
AOFS=r"uniform sampler2D tD,tZ;uniform float cn,cf,th,asp;varying vec2 vUv;float lz(vec2 u){float z=texture2D(tZ,u).x*2.-1.;return 2.*cn*cf/(cf+cn-z*(cf-cn));}vec3 vp(vec2 u){float z=lz(u);return vec3((u*2.-1.)*vec2(th*asp,th)*z,-z);}void main(){vec4 c=texture2D(tD,vUv);float z0=lz(vUv);if(z0>60.){gl_FragColor=c;return;}vec3 p=vp(vUv),nr=normalize(cross(dFdx(p),dFdy(p)));float R=.8,pr=R/(z0*th*2.),ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),ao=0.;for(int i=0;i<8;i++){float f=(float(i)+ig)/8.,a=f*29.9+ig*6.283;vec3 v=vp(vUv+vec2(cos(a)/asp,sin(a))*f*pr)-p;float dd=dot(v,v);ao+=max(0.,dot(nr,v)-.01*z0)/(dd+.05)*(1.-smoothstep(R*R,R*R*4.,dd));}ao=1.-min(.6,ao*.6*R/8.);c.rgb*=mix(ao,1.,smoothstep(35.,60.,z0));gl_FragColor=c;}"
rep('function iS(){if(B2)return B2;let r=new ks(L2,new r2(1,1,{type:je,samples:J5<2?4:2}));r.addPass(new Ms(ge,fe));',
    'class AoP_ extends q2{constructor(c){super(),this.cam=c,this.m=new Ne({uniforms:{tD:{value:null},tZ:{value:null},cn:{value:.6},cf:{value:260},th:{value:1},asp:{value:1}},vertexShader:"varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}",fragmentShader:'+repr(AOFS).replace("'",'"')+',depthTest:!1,depthWrite:!1}),this.q=new B3(this.m)}render(e,t,n){let u=this.m.uniforms,c=this.cam;u.tD.value=n.texture,u.tZ.value=n.depthTexture,u.cn.value=c.near,u.cf.value=c.far,u.th.value=Math.tan(c.fov*Math.PI/360),u.asp.value=c.aspect,e.setRenderTarget(this.renderToScreen?null:t),this.q.render(e)}}function iS(){if(B2)return B2;let r=new ks(L2,new r2(1,1,{type:je,samples:J5<2?4:2,depthTexture:new h5(1,1)}));r.addPass(new Ms(ge,fe));r.addPass(new AoP_(fe));')
# 119. Відблиски на мокрій дорозі на iPhone ×3: відбиття оновлюється щокадру (а не через кадр) і в 1/2 роздільності екрана (було 1/3)
rep('if(!on||TchD_&&RfRT_&&RfT_.value===RfRT_.texture&&(RfK_^=1))return;let W=Math.max(64,Math.floor(_3.width/3)),H=Math.max(64,Math.floor(_3.height/3));',
    'if(!on||TwK_&&RfRT_&&RfT_.value===RfRT_.texture&&(RfK_^=1))return;let W=Math.max(64,Math.floor(_3.width/(TpS_?2:3))),H=Math.max(64,Math.floor(_3.height/(TpS_?2:3)));')
# 120. Кільця як в Україні (обидва рушії): центральний острів — бордюр зі смугами 2.7; підняті напрямні острівці між заїздом і виїздом
# (бордюр, смуги 2.7 біля носа й торця, знак 4.7); бордюр і тротуарна смуга по зовнішньому краю кільця; бордюри вздовж рукавів;
# лінія 1.13 («зуби») на межі кільця на кожному вʼїзді; 1.7 по краю кільця на виїздах. Лише вигляд — рух іде смугами, на острівці не заїхати
RBH='var RbT_=Math.PI*2;function RbP_(cx,cz,R,t){return{x:cx+R*Math.cos(t),z:cz-R*Math.sin(t)}}function RbIs_(cx,cz,rO,cen,free){let res=[];for(let R=rO+.4;R<rO+26;R+=.5){if(!res.length&&R>rO+10)break;let st=.15/R,P=t=>free(cx+R*Math.cos(t),cz-R*Math.sin(t));if(!P(cen)){if(res.length)break;continue}let a=cen,b=cen,lim=Math.min(1.2,12/R);for(;a>cen-lim&&P(a-st);)a-=st;for(;b<cen+lim&&P(b+st);)b+=st;if(a<=cen-lim+st||b>=cen+lim-st){if(res.length)break;continue}let w=(b-a)*R-.7;if(w<.8){if(res.length)break;continue}if(w>12)break;a+=.35/R,b-=.35/R,res.push([R,a,b]),cen=(a+b)/2}return res.length>=6?res:null}function RbIn_(I,cx,cz,x,z){let R=Math.hypot(x-cx,z-cz),t=Math.atan2(-(z-cz),x-cx);for(let s of I){if(R<s[0][0]-.3||R>s[s.length-1][0]+1.2)continue;let k=Math.min(s.length-1,Math.max(0,Math.round((R-s[0][0])/.5))),r=s[k],d=((t-(r[1]+r[2])/2)%RbT_+RbT_*1.5)%RbT_-Math.PI;if(Math.abs(d)<=(r[2]-r[1])/2+.35/R)return!0}return!1}function RbID_(s,cx,cz,top,crb,prp,yB,yT,cTop,cG,cK,cW){let L=s[s.length-1];RbIQ_(s.map(r=>RbP_(cx,cz,r[0],r[1])),s.map(r=>RbP_(cx,cz,r[0],r[2])),RbP_(cx,cz,L[0]+1,(L[1]+L[2])/2),cx,cz,top,crb,prp,yB,yT,cTop,cG,cK,cW)}function RbIQ_(A,B,tip,cx,cz,top,crb,prp,yB,yT,cTop,cG,cK,cW){let n=A.length;for(let i=0;i<n-1;i++)top.quadUp(A[i],B[i],B[i+1],A[i+1],yT,cTop);top.triUp(A[n-1].x,yT,A[n-1].z,B[n-1].x,yT,B[n-1].z,tip.x,yT,tip.z,cTop);let A2=A.concat([tip]),B2=B.concat([tip]),zz=(i,m)=>i>=m-6?(i&1?cK:cW):cG;for(let i=0;i<A2.length-1;i++)crb.wall(A2[i],A2[i+1],yB,yT,zz(i,A2.length-1)),crb.wall(B2[i],B2[i+1],yB,yT,zz(i,B2.length-1));let m=Math.max(2,Math.round(Math.hypot(A[0].x-B[0].x,A[0].z-B[0].z)/.5)),pp=t=>({x:A[0].x+(B[0].x-A[0].x)*t,z:A[0].z+(B[0].z-A[0].z)*t});for(let j=0;j<m;j++)crb.wall(pp(j/m),pp((j+1)/m),yB,yT,j&1?cK:cW);let dx=cx-tip.x,dz=cz-tip.z,dl=Math.hypot(dx,dz)||1,sx=tip.x+dx/dl*.6,sz=tip.z+dz/dl*.6,ha=Math.atan2(dx,-dz),base=new T1().makeTranslation(sx,yT+.95,sz).multiply(new T1().makeRotationY(-ha+Math.PI)),rx=new T1().makeRotationX(Math.PI/2),rz=new T1().makeRotationZ(-Math.PI/4);prp.addGeometry(j3,ce(sx,yT+.45,sz,0,.06,.9,.06),Z1.pole);prp.addGeometry(new Ye(.3,.3,.04,18),base.clone().multiply(rx),F1.color(2056127));for(let zo of[.025,-.025]){prp.addGeometry(We,base.clone().multiply(new T1().makeTranslation(.02,.02,zo)).multiply(rz).multiply(new T1().makeScale(.07,.26,.01)),Z1.white);prp.addGeometry(new Ye(.1,.1,.01,3),base.clone().multiply(new T1().makeTranslation(-.09,-.09,zo)).multiply(rz).multiply(rx),Z1.white)}}function RbO_(cx,cz,R,crb,sd,yB,yT,cG,cS,free,I,wS){let n=Math.ceil(RbT_*R/1.2);for(let i=0;i<n;i++){let t0=i/n*RbT_,t1=(i+1)/n*RbT_,tm=(t0+t1)/2,ok=1;for(let d of[.05,.6,wS-.1]){let p=RbP_(cx,cz,R+d,tm);if(!free(p.x,p.z)||RbIn_(I,cx,cz,p.x,p.z)){ok=0;break}}if(!ok)continue;let a=RbP_(cx,cz,R,t0),b=RbP_(cx,cz,R,t1),a2=RbP_(cx,cz,R+.15,t0),b2=RbP_(cx,cz,R+.15,t1),a3=RbP_(cx,cz,R+wS,t0),b3=RbP_(cx,cz,R+wS,t1);crb.wall(a,b,yB,yT,cG);crb.quadUp(a,b,b2,a2,yT+.002,cG);sd.quadUp(a2,b2,b3,a3,yT,cS)}}function RbC_(cx,cz,rO,crb,yB,yT,cG,free,I,L){for(let o of L){let p=o.p;if(!p||!p.pose)continue;let len=p.length,s0=Math.max(0,o.s0==null?0:o.s0),s1=Math.min(len,o.s1==null?len:o.s1),sg=o.d<0?-1:1,pt=(q,dd)=>({x:q.x+Math.cos(q.a)*dd,z:q.z+Math.sin(q.a)*dd});for(let s=s0;s<s1-.01;s+=1){let e=Math.min(s1,s+1),A=p.pose(s),B=p.pose(e),M=p.pose((s+e)/2),a=pt(A,o.d),b=pt(B,o.d),m=pt(M,o.d),m2=pt(M,o.d+sg*.35),R=Math.hypot(m.x-cx,m.z-cz);if(R<rO+.1||R>rO+45||!free(m.x,m.z)||!free(m2.x,m2.z)||RbIn_(I,cx,cz,m.x,m.z))continue;crb.wall(a,b,yB,yT,cG);crb.quadUp(a,b,pt(B,o.d+sg*.15),pt(A,o.d+sg*.15),yT+.002,cG)}}}function RbG_(cx,cz,rO,mk,y,col,paths){let done=[];for(let o of paths){let p=o.p;if(!p||!p.pose)continue;let s=null;for(let t=p.length;t>=0;t-=.25){let q=p.pose(t);if(Math.hypot(q.x-cx,q.z-cz)>=rO+.5){s=t;break}}if(s===null)continue;let q=p.pose(s);if(done.some(d=>Math.hypot(d.x-q.x,d.z-q.z)<1.5))continue;done.push(q);let rx=Math.cos(q.a),rz=Math.sin(q.a),hx=Math.sin(q.a),hz=-Math.cos(q.a);for(let l=-o.hw+.25;l+.45<=o.hw-.1;l+=.8){let b0={x:q.x+rx*l,z:q.z+rz*l},b1={x:q.x+rx*(l+.45),z:q.z+rz*(l+.45)},ap={x:q.x+rx*(l+.225)-hx*.6,z:q.z+rz*(l+.225)-hz*.6};mk.triUp(b0.x,y,b0.z,b1.x,y,b1.z,ap.x,y,ap.z,col)}}}function RbX_(cx,cz,rO,mk,y,col,hw,ex){let n=Math.ceil(RbT_*rO/.5);for(let i=0;i<n;i+=2){let t0=i/n*RbT_,t1=(i+1)/n*RbT_,p=RbP_(cx,cz,rO+.5,(t0+t1)/2),on=ex.some(o=>{try{let r=o.p.project(p.x,p.z);return r.s>0&&r.s<o.p.length&&Math.abs(r.d)<o.hw}catch{return!1}});on&&Z2(mk,cx,cz,rO-.15-2*hw,rO-.15,t0,t1,y,col,.1)}}function RbCi_(cx,cz,isl,crb,yB,yT,cK,cW){let n=Math.max(8,2*Math.round(RbT_*isl/2));for(let i=0;i<n;i++){let t0=i/n*RbT_,t1=(i+1)/n*RbT_,c=i&1?cK:cW;Z2(crb,cx,cz,isl-.35,isl,t0,t1,yT,c,.2);crb.wall(RbP_(cx,cz,isl,t0),RbP_(cx,cz,isl,t1),yB,yT,c)}}'
RBW1='RbCi_(k,Z,e1,y,Xe,Qe+.04,Z1.black,Z1.white);try{let rO=Y+X,fr=typeof q=="function"?(x,z)=>!q(x,z,0):null,I=[],arms=v.arms||[];if(fr){for(let ax of arms){if(ax.kind!=="exit")continue;let ae=null,bd=9;for(let e of arms){if(e.kind!=="entry"||ax.name&&e.name&&ax.name!==e.name)continue;let d=Math.abs(((e.theta[1]-ax.theta[1])%RbT_+RbT_*1.5)%RbT_-Math.PI);d<bd&&(bd=d,ae=e)}if(!ae||bd>1.3)continue;let t0=ax.theta[1],d=((ae.theta[1]-t0)%RbT_+RbT_)%RbT_;d>Math.PI&&(t0=ae.theta[1],d=RbT_-d);let s=RbIs_(k,Z,rO,t0+d/2,fr);s&&(I.push(s),RbID_(s,k,Z,b,y,P,Xe,Qe,l.side,Z1.curb,Z1.black,Z1.white))}RbO_(k,Z,rO+.05,y,b,Xe,Qe,Z1.curb,l.side,fr,I,1.6);let L=[],G=[],EX=[];for(let a of arms){let e=h.edges.get(a.edge);if(!e)continue;let W=e.n*e.W;a.kind==="entry"?L.push({p:e.ref,d:-.15,s0:e.length-45},{p:e.ref,d:W+.15,s0:e.length-45}):L.push({p:e.ref,d:-.15,s1:45},{p:e.ref,d:W+.15,s1:45})}for(let c of h.connList){if(c.turn!=="entry"&&c.turn!=="exit"||String(c.id).split(":")[0]!==v.id)continue;L.push({p:c.path,d:-2.05},{p:c.path,d:2.05});c.turn==="entry"?G.push({p:c.path,hw:1.75}):EX.push({p:c.path,hw:1.9})}RbC_(k,Z,rO,y,Xe,Qe,Z1.curb,fr,I,L);RbG_(k,Z,rO,R,_e+.003,Z1.mark,G);RbX_(k,Z,rO,R,_e,Z1.mark,Ge,EX)}}catch(er){console.warn("кільце",er)}'
RBW7='try{let rO=q+W,LL=[],G=[],EX=[],I=[],pr=(p,lo,hi)=>({p,lo,hi});for(let V of h.armOrder){let F=h.arms[V];F.inLine&&(LL.push(pr(F.inLine,-2.2,2.2)),LL.push(pr(h.entryPath(F.inLine.pose(F.inLine.length),V,1),-2.2,2.2)),G.push({p:h.entryPath(F.inLine.pose(F.inLine.length),V,1),hw:1.75}));F.outLine&&LL.push(pr(F.outLine,-2.2,2.2));for(let $ of[0,1])if(V==="S"||$===1){let e=h.exitPath(V,$);LL.push(pr(e,-2.2,2.2)),EX.push({p:e,hw:1.9})}}for(let V of[0,1]){let F=h.lanes.N[V],e=h.entryPath(F.pose(F.length),"S",V);LL.push(pr(e,-2.2,2.2)),G.push({p:e,hw:1.75})}for(let V of P)LL.push(pr(h.ref[V],-c-.2,2*u+.2));let fr=(x,z)=>{if(Math.hypot(x-A,z-B)<rO+.02)return!1;for(let o of LL){let r;try{r=o.p.project(x,z)}catch{continue}if(r.s>=-.2&&r.s<=o.p.length+.2&&r.d>o.lo&&r.d<o.hi)return!1}return!0};for(let V of h.armOrder){let F=h.arms[V],ln=F.inLine;if(!ln)continue;let e=ln.length-.6,s0=Math.max(0,e-18),pt=(q,dd)=>({x:q.x+Math.cos(q.a)*dd,z:q.z+Math.sin(q.a)*dd}),Aa=[],Bb=[];for(let t=e;t>s0+3;t-=.75){let q=ln.pose(t),hw=.5;Aa.push(pt(q,-X1-hw)),Bb.push(pt(q,-X1+hw))}let tq=ln.pose(s0);RbIQ_(Aa,Bb,pt(tq,-X1),A,B,b,w,R,Xe,Qe-.02,l.side,Z1.curb,Z1.black,Z1.white);s0>8&&RbZb_(y,R,ln.pose(s0-4),-2*X1-2.2,2.2,4,_e+.002,Z1.mark);RbAr_(y,ln.pose(Math.max(1,e-14)),0,0,_e+.002,Z1.mark)}RbO_(A,B,rO+.05,w,b,Xe,Qe,Z1.curb,l.side,fr,I,1.6);let L=[];for(let o of LL)o.p!==h.ref.S&&o.p!==h.ref.N&&L.push({p:o.p,d:o.lo-.15},{p:o.p,d:o.hi+.15});RbC_(A,B,rO,w,Xe,Qe,Z1.curb,fr,I,L);RbG_(A,B,rO,y,_e+.003,Z1.mark,G);RbX_(A,B,rO,y,_e,Z1.mark,Ge,EX)}catch(er){console.warn("кільце 7",er)}'
rep('function SmP(p){',RBH+'function RbAr_(mk,q,dd,s,y,col){let lx=Math.cos(q.a),lz=Math.sin(q.a),fx=Math.sin(q.a),fz=-Math.cos(q.a),P=(l,f)=>({x:q.x+lx*(dd+l)+fx*f,z:q.z+lz*(dd+l)+fz*f}),Q=(a,b,c,d)=>mk.quadUp(P(...a),P(...b),P(...c),P(...d),y,col),T=(a,b,c)=>{let A=P(...a),B=P(...b),C=P(...c);mk.triUp(A.x,y,A.z,B.x,y,B.z,C.x,y,C.z,col)};Q([-.08,0],[.08,0],[.08,3],[-.08,3]);T([-.35,3],[.35,3],[0,4.3]);Q([-.08,2.1],[-.08,1.5],[-.75,2.15],[-.75,2.75]);T([-.62,3],[-.62,1.95],[-1.15,2.5])}function RbZb_(mk,prp,q,c0,c1,len,y,col){let lx=Math.cos(q.a),lz=Math.sin(q.a),fx=Math.sin(q.a),fz=-Math.cos(q.a),P=(l,f)=>({x:q.x+lx*l+fx*f,z:q.z+lz*l+fz*f});for(let l=c0+.2;l+.5<=c1-.1;l+=1)mk.quadUp(P(l,-len/2),P(l+.5,-len/2),P(l+.5,len/2),P(l,len/2),y,col);if(!prp)return;for(let side of[c0-.9,c1+.9]){let b=P(side,0),rot=new T1().makeTranslation(b.x,2.4,b.z).multiply(new T1().makeRotationY(-q.a+(side<0?Math.PI:0)));prp.addGeometry(j3,ce(b.x,1.2,b.z,0,.07,2.4,.07),Z1.pole);prp.addGeometry(We,rot.clone().multiply(new T1().makeScale(.6,.6,.03)),F1.color(2056127));prp.addGeometry(new Ye(.26,.26,.01,3),rot.clone().multiply(new T1().makeTranslation(0,.02,side<0?-.02:.02)).multiply(new T1().makeRotationX(Math.PI/2)),Z1.white)}}'+'function SmP(p){')
rep('Z2(y,k,Z,e1-.35,e1,0,N1,Qe+.04,Z1.curb,.2);for(let j=0;j<48;j++){let h1=j/48*N1,g1=(j+1)/48*N1;y.wall({x:k+e1*Math.cos(h1),z:Z-e1*Math.sin(h1)},{x:k+e1*Math.cos(g1),z:Z-e1*Math.sin(g1)},Xe,Qe+.04,Z1.curb)}',RBW1)
rep('Z2(w,A,B,c1-.35,c1,0,t1,Qe+.04,Z1.curb,.2);for(let V=0;V<32;V++){let F=V/32*t1,$=(V+1)/32*t1;w.wall({x:A+c1*Math.cos(F),z:B-c1*Math.sin(F)},{x:A+c1*Math.cos($),z:B-c1*Math.sin($)},Xe,Qe+.04,Z1.curb)}','RbCi_(A,B,c1,w,Xe,Qe+.04,Z1.black,Z1.white);')
rep('y1(.62,.04,Z1.red),y1(.4,.075,Z1.white)};','y1(.62,.04,Z1.red),y1(.4,.075,Z1.white);{let dz=new T1().makeTranslation(V,1.85,F).multiply(new T1().makeRotationY(-$)).multiply(a1);R.addGeometry(new Ye(.34,.34,.04,20),dz,F1.color(2056127));for(let k=0;k<3;k++){let an=k*2.094;R.addGeometry(We,dz.clone().multiply(new T1().makeTranslation(Math.cos(an)*.17,.03,Math.sin(an)*.17)).multiply(new T1().makeRotationY(-an)).multiply(new T1().makeScale(.07,.01,.2)),Z1.white)}}};')
rep('S1=(V,F,$,a1)=>{let l1=V.pose(F)','S1=(V,F,$,a1)=>{return;let l1=V.pose(F)')
rep('{let V=h.startPose.line.pose(h.startPose.s)',RBW7+'{let V=h.startPose.line.pose(h.startPose.s)')
# 122. Світлофори: козирки над кожною секцією, основа опори, кронштейн головки
rep('we.push(new T1().compose(new K(k.x-Math.sin(k.a)*.2,J,k.z+Math.cos(k.a)*.2),nS(-k.a),new K(1,1,1)))}','we.push(new T1().compose(new K(k.x-Math.sin(k.a)*.2,J,k.z+Math.cos(k.a)*.2),nS(-k.a),new K(1,1,1)));{let sx=-Math.sin(k.a),sz=Math.cos(k.a),vm=new T1().makeTranslation(k.x+sx*.31,J+.17,k.z+sz*.31).multiply(new T1().makeRotationY(-k.a)).multiply(new T1().makeRotationX(-.25));P.addGeometry(We,vm.multiply(new T1().makeScale(Z?.34:.4,.025,.24)),Z1.head);P.addGeometry(We,ce(k.x+sx*.31+Math.cos(k.a)*.19,J+.07,k.z+sz*.31+Math.sin(k.a)*.19,-k.a,.025,.2,.22),Z1.head);P.addGeometry(We,ce(k.x+sx*.31-Math.cos(k.a)*.19,J+.07,k.z+sz*.31-Math.sin(k.a)*.19,-k.a,.025,.2,.22),Z1.head)}}P.addGeometry(j3,ce(k.x,.25,k.z,0,.26,.5,.26),Z1.pole);')
# 123. Звук: двигун «живіший» — 2-га гармоніка й пульсація тактів (частота = обертам), шипіння шин на мокрому
rep('this.engFilter.connect(this.engGain).connect(this.master),this.engA.start(),this.engB.start();','0;{let tr=e.createGain();tr.gain.value=1;let lf=e.createOscillator();lf.type="sine",lf.frequency.value=20;let lg=e.createGain();lg.gain.value=.22,lf.connect(lg).connect(tr.gain),lf.start();let hc=e.createOscillator();hc.type="triangle",hc.frequency.value=60;let hg=e.createGain();hg.gain.value=.3,hc.connect(hg).connect(this.engFilter),hc.start();this.engFilter.connect(tr).connect(this.engGain).connect(this.master);let wn=this.noise(),wf=e.createBiquadFilter();wf.type="highpass",wf.frequency.value=2800;let wg=e.createGain();wg.gain.value=0,wn.connect(wf).connect(wg).connect(this.master),wn.start();this.__eg={lf,hc,wg}}this.engA.start(),this.engB.start();')
rep('this.engGain.gain.setTargetAtTime(g,i,.08);','this.engGain.gain.setTargetAtTime(g,i,.08);if(this.__eg){this.__eg.lf.frequency.setTargetAtTime(c*.5,i,.05),this.__eg.hc.frequency.setTargetAtTime(c*2,i,.05),this.__eg.wg.gain.setTargetAtTime(n&&this.wx==="rain"?Math.min(.07,a*.004):0,i,.2)}')
# 124. Анімація: легке погойдування кузова машини учня на нерівностях (залежить від швидкості; камера не трусится)
rep('HbV_(this.player),','HbV_(this.player),(()=>{let b0=this.player.group.children[0];if(!b0)return;b0.__y0==null&&(b0.__y0=b0.position.y);let v=Math.abs(l.v||0),t_=performance.now()/1e3,k=Math.min(1,v/14)*(typeof WetU_!="undefined"&&WetU_.value>0?1.2:1);b0.position.y=b0.__y0+k*.007*(Math.sin(t_*11.3)+.6*Math.sin(t_*17.9+1)+.3*Math.sin(t_*29.1+2))})(),')
# 125. Міні-карта (кругла, «за курсом», дороги поруч + пройдений слід; вимкнути: localStorage trainer.mm=0), прогрес учня
# (історія заїздів у localStorage trainer.hist: стовпчики помилок за останні 10, середнє, найчастіші помилки — у вікні результату),
# кермо нахилом телефона у вправах (кнопка 📱 біля «Кермо прямо»; нуль — положення при увімкненні; ±30° = повний оберт)
MMH='var MmS_={m:null,L:null,t:0,c:null,tr:[]};function MmU_(){let m=E1,S=MmS_,c=S.c;if(!c){c=S.c=document.createElement("canvas");c.id="mm_";c.width=c.height=216;c.style.cssText="position:absolute;right:10px;bottom:64px;width:108px;height:108px;border-radius:999px;background:rgba(20,26,36,.72);border:1px solid rgba(255,255,255,.25);pointer-events:none;z-index:2";let st=document.getElementById("stage")||document.body;getComputedStyle(st).position==="static"&&(st.style.position="relative"),st.appendChild(c)}{let L=innerWidth>innerHeight&&innerHeight<520,st=c.parentElement,top=0;if(L&&st){let r=st.getBoundingClientRect(),b=document.querySelector("#rt"),rb=b&&b.getBoundingClientRect();top=(rb&&rb.height?rb.bottom:r.top+250)-r.top+8}let rr=10;if(L&&st){let bk=document.getElementById("brake"),br=bk&&bk.getBoundingClientRect(),r2=st.getBoundingClientRect();br&&br.width&&br.top<r2.bottom&&(rr=Math.round(r2.right-br.left+8))}let k_=L?"L"+Math.round(top)+"/"+rr:"P";c.__k!==k_&&(c.__k=k_,(c.style.setProperty("width",L?"80px":"108px","important"),c.style.setProperty("height",L?"80px":"108px","important"),L&&rr>10?(c.style.top="auto",c.style.bottom="10px",c.style.right=rr+"px"):L?(c.style.top=top+"px",c.style.bottom="auto",c.style.right="10px"):(c.style.top="",c.style.bottom="64px",c.style.right="10px")))}let on=!!(m&&!I1&&!m.result&&m.net&&m.net.edgeList&&m.player&&localStorage.getItem("trainer.mm")!=="0");c.hidden=!on;if(!on)return;let now=performance.now();if(now-S.t<100)return;S.t=now;if(S.m!==m){S.m=m,S.tr=[],S.L=[];for(let e of m.net.edgeList){let r=e.ref;if(!r||!r.pose)continue;let pts=[];for(let q=0;q<=r.length;q+=Math.max(4,r.length/40)){let o=r.pose(Math.min(q,r.length));pts.push([o.x,o.z])}let o=r.pose(r.length);pts.push([o.x,o.z]);let xs=pts.map(a=>a[0]),zs=pts.map(a=>a[1]);S.L.push({p:pts,w:Math.max(1,(e.n||1)*(e.W||3.5)),b:[Math.min(...xs),Math.max(...xs),Math.min(...zs),Math.max(...zs)]})}}\nlet P=m.player,x=c.getContext("2d"),R=130,k=108/(2*R)*2,cx=108,cy=120,sa=Math.sin(P.a),ca=Math.cos(P.a),T=(X,Z)=>{let dx=X-P.x,dz=Z-P.z;return[cx+(dx*ca+dz*sa)*k,cy-(dx*sa-dz*ca)*k]};let lt=S.tr[S.tr.length-1];(!lt||Math.hypot(lt[0]-P.x,lt[1]-P.z)>3)&&(S.tr.push([P.x,P.z]),S.tr.length>400&&S.tr.shift());x.clearRect(0,0,216,216);x.save();x.beginPath();x.arc(108,108,106,0,7);x.clip();x.lineCap=x.lineJoin="round";x.strokeStyle="#7d8796";for(let l of S.L){if(l.b[1]<P.x-R*1.2||l.b[0]>P.x+R*1.2||l.b[3]<P.z-R*1.2||l.b[2]>P.z+R*1.2)continue;x.lineWidth=Math.max(3,l.w*k);x.beginPath();l.p.forEach((q,i)=>{let[a,b]=T(q[0],q[1]);i?x.lineTo(a,b):x.moveTo(a,b)});x.stroke()}for(let g of m.net.rings||[]){if(!g||g.cx==null)continue;let[a,b]=T(g.cx,g.cz);x.lineWidth=Math.max(3,2*(g.laneWidth||3.5)*k);x.beginPath();x.arc(a,b,g.r*k,0,7);x.stroke()}if(S.tr.length>1){x.strokeStyle="#5aa9ff";x.lineWidth=4;x.beginPath();S.tr.forEach((q,i)=>{let[a,b]=T(q[0],q[1]);i?x.lineTo(a,b):x.moveTo(a,b)});x.stroke()}x.fillStyle="#ff5a4e";x.beginPath();x.moveTo(cx,cy-13);x.lineTo(cx+8,cy+8);x.lineTo(cx,cy+3);x.lineTo(cx-8,cy+8);x.closePath();x.fill();x.restore()}\nvar HiS_S={m:null};function HiS_(){let m=E1,S=HiS_S;if(!m||I1)return;if(S.m!==m){S.m=m,S.done=0;return}if(!m.result||S.done)return;let R=document.getElementById("result"),L=document.getElementById("resList");if(!R||R.hidden||!L)return;S.done=1;let H=[];try{H=JSON.parse(localStorage.getItem("trainer.hist")||"[]")}catch{}Array.isArray(H)||(H=[]);let fs=m.faults||[];H.push({d:Date.now(),r:m.net&&m.net.data&&m.net.data.id||"",x:typeof i4=="string"?i4:"",n:fs.length,s:fs.filter(f=>f.severity==="serious").length,f:fs.map(f=>String(f.message||f.code||"").slice(0,80)).slice(0,12)});H.length>60&&(H=H.slice(-60));try{localStorage.setItem("trainer.hist",JSON.stringify(H))}catch{}\nlet d=document.createElement("div");d.className="hist_";d.style.cssText="margin:8px auto;max-width:300px;font-size:12px;line-height:1.35;color:#cfd6e0;text-align:left";let last=H.slice(-10),mx=Math.max(1,...last.map(h=>h.n)),bars=last.map((h,i)=>\'<span title="\'+h.n+\'" style="display:inline-block;width:14px;margin-right:3px;vertical-align:bottom;border-radius:3px 3px 0 0;height:\'+(4+26*h.n/mx)+\'px;background:\'+(i===last.length-1?"#5aa9ff":h.s?"#ff6b5e":"#3ecf6e")+\'"></span>\').join("");let cnt={};for(let h of H)for(let f of h.f||[])f&&(cnt[f]=(cnt[f]||0)+1);let top=Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,3),avg=a=>a.length?(a.reduce((s,h)=>s+h.n,0)/a.length):0,a1=avg(H.slice(-5)),a0=avg(H.slice(-10,-5));\nlet esc=t=>t.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"})[c]);d.innerHTML=\'<b>Прогрес</b> · заїздів: \'+H.length+(H.length>=10?\' · помилок у середньому: \'+a1.toFixed(1)+(a1<a0?\' (було \'+a0.toFixed(1)+\') 👍\':\' (було \'+a0.toFixed(1)+\')\'):\'\')+\'<div style="margin:6px 0;height:32px">\'+bars+\'</div>\'+(top.length?\'Найчастіше:<br>\'+top.map(([t,n])=>\'• \'+esc(t)+\' — \'+n+\'×\').join("<br>"):\'\');L.after(d)}\nvar TlS_={on:!1,z:null,b:null};function TlA_(e){let S=TlS_;if(!S.on||I1==null)return;let ang=(screen.orientation&&screen.orientation.angle)||window.orientation||0,v=ang===90?e.beta:ang===-90||ang===270?-e.beta:e.gamma;if(v==null)return;S.z==null&&(S.z=v);i9(Math.max(-1,Math.min(1,(v-S.z)/30)))}function TlT_(){let S=TlS_,b=S.b;if(S.on){S.on=!1,b&&(b.style.background="");window.removeEventListener("deviceorientation",TlA_);return}let go=()=>{S.on=!0,S.z=null,b&&(b.style.background="#2f7de1");window.addEventListener("deviceorientation",TlA_)};let D=window.DeviceOrientationEvent;D&&typeof D.requestPermission=="function"?D.requestPermission().then(r=>r==="granted"&&go()).catch(()=>{}):D&&go()}\nfunction TlI_(){let s0=document.getElementById("steer0");if(!s0||document.getElementById("tilt_")||!window.DeviceOrientationEvent||!("ontouchstart"in window))return;let b=document.createElement("button");b.className="mini",b.id="tilt_",b.setAttribute("aria-label","Кермо нахилом телефона"),b.textContent="📱",b.addEventListener("click",e=>{e.stopPropagation(),TlT_()}),s0.after(b),TlS_.b=b}'
rep('function SmP(p){',MMH+'function SmP(p){')
rep('MapU_(),W1U_(),','MapU_(),MmU_(),HiS_(),TlI_(),W1U_(),')
# 126. Інтерфейс 11 «Іграшковий» (стилі — toy.css); для нових користувачів — за замовчуванням
rep('W7=10','W7=11')
rep('Yv=6','Yv=11')
rep('\\u041F\\u0435\\u0434\\u0430\\u043B\\u0456 \\u0437 \\u043A\\u0440\\u0430\\u0457\\u0432"]','\\u041F\\u0435\\u0434\\u0430\\u043B\\u0456 \\u0437 \\u043A\\u0440\\u0430\\u0457\\u0432","\\u0406\\u0433\\u0440\\u0430\\u0448\\u043A\\u043E\\u0432\\u0438\\u0439"]')
# 127. Стрічка маршруту (усі маневри по черзі: пройдені ✓, поточний — виділений) і «розумні кнопки»
# (у режимі «Навчання» пульсує кнопка, яку треба натиснути зараз: покажчик, «Зʼїзд», поворот)
SBH='var SbS_={m:null,el:null,t:0,k:"",L:null};function SbL_(m){let L=[];if(m.route==="route7"){let N={ring1:"⟳ Кільце, 1-й зʼїзд",south:"⤺ Розворот",north:"↑ Назад до кільця",ring2:"⟳ Кільце, 2-й зʼїзд",finish:"🏁 Фініш"};for(let k of["ring1","south","north","ring2","finish"])L.push({st:k,t:N[k]});return L}if(!m.steps)return L;m.steps.forEach((q,i)=>{if(q.kind!=="turn"&&q.kind!=="ring"&&q.kind!=="finish")return;let t=String(q.text||""),ic="🏁";if(q.kind==="ring")ic="⟳";else if(q.kind==="turn"){let c=null;try{c=m.net.conn(q.conn)}catch{}ic=/Розворот/.test(t)?"⤺":c&&c.turn==="left"?"↰":c&&c.turn==="right"?"↱":"↑"}let w=t.match(/на (вул\\.|пр\\.|бул\\.|пл\\.)?\\s*([^·,—]+)/);let x=q.kind==="finish"?"Фініш":q.kind==="ring"?((q.exitNo?q.exitNo+"-й зʼїзд":"Кільце")+(w?" · "+w[2].trim():"")):(w?w[2].trim():t.split(":").pop().trim());L.push({i:i,t:ic+" "+x.replace(/^Розворот біля /,"Розворот · "),q:q})});return L}\nfunction SbU_(){let m=E1,S=SbS_;if(!m||I1){S.el&&(S.el.hidden=!0);return}let now=performance.now();if(now-S.t<200)return;S.t=now;let el=S.el;if(!el){let nx=document.getElementById("next");if(!nx)return;el=S.el=document.createElement("div");el.id="rb_";nx.after(el);let mb=document.getElementById("mirb");if(mb&&!document.getElementById("smb_")){let b=document.createElement("button");b.className="mini",b.id="smb_";let T=()=>b.textContent="Підказки кнопок: "+(localStorage.getItem("trainer.smart")==="0"?"Вимк":"Увімк");T(),b.addEventListener("click",e=>{e.stopPropagation();try{localStorage.setItem("trainer.smart",localStorage.getItem("trainer.smart")==="0"?"1":"0")}catch{}T()}),mb.after(b)}}if(S.m!==m){S.m=m,S.L=SbL_(m),S.k=""}let L=S.L||[];el.hidden=L.length<2;let cur=L.length;if(m.route==="route7"){let o=["start","ring1","south","north","ring2","finish"],j=Math.max(1,o.indexOf(m.stage));cur=m.result&&m.result.passed?L.length:j-1}else{let si=m.mode==="ring"&&m.ringPlan?m.ringPlan.step-1:m.stepIdx|0;cur=L.findIndex(a=>a.i>si);cur<0&&(cur=L.length);m.result&&m.result.passed&&(cur=L.length)}let k=cur+"/"+L.length;if(k!==S.k){S.k=k;el.innerHTML=L.map((a,i)=>\'<span class="\'+(i<cur?"d":i===cur?"c":"")+\'">\'+(i<cur?"✓ ":"")+a.t.replace(/[&<>]/g,"")+"</span>").join("");let c=el.querySelector(".c");c&&(el.scrollLeft=Math.max(0,c.offsetLeft-el.clientWidth/2+c.offsetWidth/2))}\nfor(let b of document.querySelectorAll(".want_"))b.classList.remove("want_");if(i4!=="learn"||m.result||m.route==="route7"||localStorage.getItem("trainer.smart")==="0")return;let a=L[cur];if(!a||!a.q)return;let n=null;try{n=m.next}catch{}if(!n||n.dist>70)return;let side=0;if(a.q.kind==="ring"){if(m.mode!=="ring"||n.dist>40)return;side=1}else if(a.q.kind==="turn"){let c=null;try{c=m.net.conn(a.q.conn)}catch{}side=/Розворот/.test(a.q.text||"")||c&&c.turn==="left"?-1:c&&c.turn==="right"?1:0}let W=id=>{let b=document.getElementById(id);b&&!b.hidden&&b.offsetParent&&b.classList.add("want_")};if(side&&m.sig!==side){W(side<0?"sigL":"sigR");return}if(a.q.kind==="ring")W("turn");else if(side)W(side<0?"turnL":"turnR"),W("turn")}'
rep('MapU_(),MmU_(),','MapU_(),MmU_(),SbU_(),')
rep('function SmP(p){',SBH+'function SmP(p){')
# 128. Графіка (одна геометрія на машину — 1 виклик малювання замість 5): контактні тіні — темніша вузька пляма під кузовом і чотири під колесами (авто не «висить» над дорогою)
CTH='var CtM_=null;function CtMat_(){if(CtM_)return CtM_;let r=64,e=document.createElement("canvas");e.width=e.height=r;let t=e.getContext("2d"),n=t.createRadialGradient(r/2,r/2,r*.05,r/2,r/2,r/2);n.addColorStop(0,"rgba(0,0,0,0.92)"),n.addColorStop(.5,"rgba(0,0,0,0.6)"),n.addColorStop(1,"rgba(0,0,0,0)"),t.fillStyle=n,t.fillRect(0,0,r,r);CtM_=new be({map:new i3(e),transparent:!0,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-2,polygonOffsetUnits:-2});CtM_.userData.shared=!0;return CtM_}'
rep('function av(){if(Kn)return Kn;',CTH+'function av(){if(Kn)return Kn;')
rep('c.renderOrder=1,c.visible=!1,this.blobM=c,this.group.add(c)}','c.renderOrder=1,c.visible=!1,this.blobM=c,this.group.add(c);{let zc=(h+f)/2,L=Math.abs(f-h),G_=[new y2(u*2-.1,L*.86).translate(0,0,.004)],wz=Math.min(.95,L*.2);for(let x of[-1,1])for(let z of[h+Math.sign(f-h)*wz,f-Math.sign(f-h)*wz])G_.push(new y2(.55,.9).translate(x*(u-.2),-(z-zc),.008));let k=new J1(I5(G_,!1),CtMat_());k.renderOrder=2,c.add(k)}}')
# 129. Будинки: парапет по краю даху (зовнішня/внутрішня стінка + верх) і надбудови на дахах вищих за 8 м
# (ліфтова/вентиляційна будка, 1–3 витяжки); детермінований хеш від центру — місто не змінює розкладки
rep('let D1=rs.triangulateShape(X.map(Y1=>new L1(Y1.x,Y1.z)),[]);','if(!cv_&&e1>5&&X.length<=40){let pc=[M1[0]*.8,M1[1]*.8,M1[2]*.8],ph=e1+.55,fl=n1<0,I_=X.map(p_=>{let dx=J-p_.x,dz=j-p_.z,dd=Math.hypot(dx,dz)||1,t_=Math.min(.3,dd*.3)/dd;return{x:p_.x+dx*t_,z:p_.z+dz*t_}});for(let Y1=0;Y1<X.length;Y1++){let a_=X[Y1],b_=X[(Y1+1)%X.length],ai=I_[Y1],bi=I_[(Y1+1)%X.length];P.wall(a_,b_,e1-.05,ph,pc,fl),P.wall(ai,bi,e1,ph,pc,!fl),P.quadUp(a_,b_,bi,ai,ph,pc)}if(e1>8){let hh=k_=>Math.abs(Math.sin(J*12.9898+j*78.233+k_*37.7)*43758.5453)%1,bx_=(x_,z_,w_,d_,h_,c_)=>{if(!M(x_,z_,Y.pts))return;let q_=[{x:x_-w_,z:z_-d_},{x:x_+w_,z:z_-d_},{x:x_+w_,z:z_+d_},{x:x_-w_,z:z_+d_}];for(let f_=0;f_<4;f_++)P.wall(q_[f_],q_[(f_+1)%4],e1,e1+h_,c_,!1);P.quadUp(q_[0],q_[1],q_[2],q_[3],e1+h_,c_)};hh(0)<.75&&bx_(J+(hh(1)-.5)*4,j+(hh(2)-.5)*4,1.3,1.1,2.3,[.62,.6,.58]);let nv=1+Math.floor(hh(3)*3);for(let v_=0;v_<nv;v_++)bx_(J+(hh(4+v_)-.5)*10,j+(hh(8+v_)-.5)*10,.35,.35,.9,[.42,.43,.46])}}let D1=rs.triangulateShape(X.map(Y1=>new L1(Y1.x,Y1.z)),[]);')
# 130. Зчеплення мишею без утримання: клік — вижато (кнопка підсвічена), клік ▲/▼ — передача і зчеплення відпускається само; ще клік — відпустити. Дотик і X — як раніше (утримання)
CLH='var ClS_={on:!1};function ClR_(){ClS_.on=!1,F2.clutch=!1;let b=x1("clutch");b&&b.classList.remove("down")}function ClL_(){let b=x1("clutch");if(!b)return;let M_=e=>e.pointerType==="mouse";b.addEventListener("pointerdown",e=>{if(!M_(e))return;e.stopImmediatePropagation(),e.preventDefault();ClS_.on?ClR_():(ClS_.on=!0,F2.clutch=!0,b.classList.add("down"))},!0);for(let t of["pointerup","pointerleave","pointercancel"])b.addEventListener(t,e=>{M_(e)&&ClS_.on&&e.stopImmediatePropagation()},!0)}'
rep('function P0(r,e){',CLH+'function P0(r,e){')
rep('P0("clutch","clutch");','P0("clutch","clutch");ClL_();')
rep('_i=r=>{(I1?I1.gb:E1.gb).shift(r)}','_i=r=>{let g_=I1?I1.gb:E1.gb;g_.shift(r)&&ClS_.on&&ClR_()}')
# 131. Механіка для новачка (режим «Навчання», механічна коробка; вимикається перемикачем «Підказки кнопок»):
# пульсують «Зчепл.» і ▲/▼, коли час перемкнутися (оберти під відсічку — вище; замало швидкості для передачі — нижче;
# рушання з N — 1-ша), і «Зчепл.», коли на малій швидкості без зчеплення двигун от-от заглухне або вже заглух; разові підказки тексом
GBH='var GbS_={t:0,h:{}};function GbU_(){let S=GbS_,now=performance.now();if(now-S.t<150)return;S.t=now;for(let b of document.querySelectorAll(".wantg_"))b.classList.remove("wantg_");let m=I1||E1;if(!m||!m.gb||!m.gb.manual||m.result||i4!=="learn"||localStorage.getItem("trainer.smart")==="0")return;let g=m.gb,G=g.gear,v=Math.abs(m.v||0),C=g.clutch>=.6,gas=!!F2.gas,W=id=>{let b=x1(id);b&&b.offsetParent&&b.classList.add("wantg_")},H=(k,t)=>{S.h[k]||(S.h[k]=1,m.hint&&m.hint("gb_"+k,t))},need=0,why="";if(g.stalled){W("clutch");H("st","Двигун заглух: вижміть зчеплення, щоб завести знову.");return}if(G===0){if(gas&&v<1){need=1;why="Щоб рушити: зчеплення, потім ▲ — 1-ша передача."}}else if(G>0){let c=rg[G],r=g.rpm||0;if(G<5&&gas&&r>5200){need=1;why="Високі оберти — перемкніться вище: зчеплення і ▲."}else if(F2.brake&&!C&&v<c*.5&&v>.3){W("clutch");H("br","Гальмуєте до зупинки — вижміть зчеплення, щоб двигун не заглух.");return}else if(G>=2&&v<rg[G-1]*.5){need=-1;why="Замала швидкість для "+G+"-ї — перемкніться нижче: зчеплення і ▼."}else if(!C&&!gas&&v<c*.25&&v>.3){W("clutch");H("sl","На малій швидкості вижміть зчеплення, інакше двигун заглухне.");return}}if(!need)return;H(need>0?"up"+(G===0?"0":""):"dn",why);C?W(need>0?"gUp":"gDn"):W("clutch")}'
rep('function P0(r,e){',GBH+'function P0(r,e){')
rep('MapU_(),MmU_(),SbU_(),','MapU_(),MmU_(),SbU_(),GbU_(),')
# 132. Графіка: сліди шин — темніші накатані смуги по лініях коліс у кожній смузі (не на «Низькій»); машини потоку — глянцевий лак (відбиття неба)
TTH='function TtB_(){let m=E1;if(!p2||p2.tt_||!m||I1||!m.net||!m.net.edgeList||w2==="low")return;p2.tt_=1;let P=[],C=[],N=m.net,hs=k_=>{let x=Math.sin(k_*12.9898)*43758.5453;return x-Math.floor(x)};let ei_=0;for(let e of N.edgeList){ei_++;if(!(e.kind==="street"||e.kind==="arm"||e.kind==="cross")||!e.ref||!(e.length>6))continue;let n=e.n||1,L=e.length,st=2.5;for(let ln=0;ln<n;ln++)for(let sd of[-.78,.78]){let c=N.laneD(e,ln)+sd,pv=null;for(let q=0;q<=L+.01;q+=st){let s_=Math.min(q,L),o=N.pose(e,s_,c),ca=Math.cos(o.a),sa=Math.sin(o.a),w=.26,l_={x:o.x+sa*w,z:o.z-ca*w},r_={x:o.x-sa*w,z:o.z+ca*w},a_=(.13+.08*hs(ei_*31+ln*7+q*.37+sd))*Math.min(1,s_/10,(L-s_)/10);if(pv){let A=pv;P.push(A.l.x,.03,A.l.z,A.r.x,.03,A.r.z,r_.x,.03,r_.z,A.l.x,.03,A.l.z,r_.x,.03,r_.z,l_.x,.03,l_.z);for(let a of[A.a,A.a,a_,A.a,a_,a_])C.push(0,0,0,a)}pv={l:l_,r:r_,a:a_}}}}if(!P.length)return;let g=new Te;g.setAttribute("position",new ne(P,3)),g.setAttribute("color",new ne(C,4)),g.computeBoundingSphere();let M_=new J1(g,new be({vertexColors:!0,transparent:!0,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));M_.renderOrder=1,M_.frustumCulled=!1,p2.group.add(M_)}'
rep('function P0(r,e){',TTH+'function P0(r,e){')
rep('MapU_(),MmU_(),SbU_(),GbU_(),','MapU_(),MmU_(),SbU_(),GbU_(),TtB_(),')
rep('function CarM_(m){m.onBeforeCompile=','function CarM_(m){m.isMeshStandardMaterial&&(m.roughness=Math.min(m.roughness,.42),m.metalness=Math.max(m.metalness,.18));m.onBeforeCompile=')
# 133. Графіка: пишніші крони — центральна куля + 5 менших «шапок» листя (кластерна крона замість однієї кулі); той самий інстанс, без нових проходів
rep('t.setXYZ(n,t.getX(n)*s,t.getY(n)*s,t.getZ(n)*s)}return e.computeVertexNormals(),e}','t.setXYZ(n,t.getX(n)*s,t.getY(n)*s,t.getZ(n)*s)}e.computeVertexNormals();let L_=[e.clone().scale(.82,.82,.82)];for(let k=0;k<5;k++){let a=k*1.2566+.4,y=k%2?.28:-.12,g=e.clone().scale(.55,.5,.55);g.translate(Math.cos(a)*.52,y,Math.sin(a)*.52),L_.push(g)}let t2=e.clone().scale(.5,.45,.5);t2.translate(.05,.6,-.04),L_.push(t2);return I5(L_,!1)||e}')
# 134. Графіка: далекий план — кільце силуетів міста на обрії (слідує за камерою, колір туману трохи темніший — як серпанок); не на «Низькій» і не в тумані/вночі (fe.far<200)
HZH='var HzG_=null;function HzU_(){if(w2==="low"||!ge||!fe){HzG_&&(HzG_.visible=!1);return}if(!HzG_){let P=[],hs=k_=>{let x=Math.sin(k_*91.7)*43758.5453;return x-Math.floor(x)},R=235;for(let i=0;i<150;i++){let a=i/150*Math.PI*2+hs(i)*.02,w=5+hs(i+3)*9,h=(hs(i+7)<.15?13+hs(i+9)*9:4+hs(i+11)*7),r=R-hs(i+5)*18,c=Math.cos(a),n=Math.sin(a),x=c*r,z=n*r,tx=-n*w/2,tz=c*w/2;P.push(x-tx,-2,z-tz,x+tx,-2,z+tz,x+tx,h,z+tz,x-tx,-2,z-tz,x+tx,h,z+tz,x-tx,h,z-tz)}let g=new Te;g.setAttribute("position",new ne(P,3)),g.computeBoundingSphere(),HzG_=new J1(g,new be({color:8947848,fog:!1,side:2,transparent:!0,opacity:.45,depthWrite:!1})),HzG_.frustumCulled=!1,HzG_.renderOrder=-1,ge.add(HzG_)}HzG_.parent!==ge&&ge.add(HzG_);let ok=fe.far>=200&&ge.fog&&ge.fog.color;HzG_.visible=!!ok;if(!ok)return;HzG_.position.set(fe.position.x,0,fe.position.z),HzG_.material.color.copy(ge.fog.color).multiplyScalar(.8)}'
rep('function P0(r,e){',HZH+'function P0(r,e){')
rep('MapU_(),MmU_(),SbU_(),GbU_(),TtB_(),','MapU_(),MmU_(),SbU_(),GbU_(),TtB_(),HzU_(),')
# 135. Швидкодія: дзеркала — дальність 70 м (110 на «Високій»), на «Низькій» дзеркало оновлюється через кадр
rep('u.cam.far=Math.min(n,140)','u.cam.far=Math.min(n,w2==="high"?110:70)')
rep('I1||(ki.render(z2,xS++,','I1||((w2==="low"&&(MrSk_=!MrSk_))||ki.render(z2,xS++,')
rep('function P0(r,e){','var MrSk_=!1;function P0(r,e){')
# 136. Плавність: анізотропна фільтрація до 8× для повторюваних текстур (асфальт, тротуар, трава — розмітка й бордюри вдалині без ряботіння),
# гладкіші стовбури (12 граней) і кулі (12×8); «Середня» — адаптивна роздільність до 1,75× (знижується сама, якщо кадрів мало)
ANH='function AnU_(){if(!ge||!L2||w2==="low")return;let k_=p2||o2;if(!k_||k_.an_)return;k_.an_=1;let A=Math.min(8,L2.capabilities.getMaxAnisotropy()||1);if(A<=1)return;ge.traverse(o=>{let m=o.material;if(!m)return;for(let q of Array.isArray(m)?m:[m])for(let t of[q.map,q.normalMap,q.roughnessMap])t&&t.isTexture&&t.anisotropy<A&&(t.wrapS===1e3||t.wrapT===1e3||t.repeat.x>1.5||t.repeat.y>1.5)&&(t.anisotropy=A,t.needsUpdate=!0)})}'
rep('function P0(r,e){',ANH+'function P0(r,e){')
rep('MapU_(),MmU_(),SbU_(),GbU_(),TtB_(),HzU_(),','MapU_(),MmU_(),SbU_(),GbU_(),TtB_(),HzU_(),AnU_(),')
rep('j3=new Ye(.5,.5,1,8)','j3=new Ye(.5,.5,1,12)')
rep('uv=new y4(.5,8,6)','uv=new y4(.5,12,8)')
rep('let jm=w2==="high"?JbX_:J5;','let jm=w2==="high"?JbX_:w2==="mid"?Math.min(JbX_,Math.max(J5,1.75)):J5;')
rep('C2>J5&&(Si>1/50||w2!=="high")?','C2>J5&&(Si>1/50||w2==="low")?')
# 137. Іспит як у ТСЦ: у вікні результату режиму «Іспит» — бланк «Екзаменаційний лист» (маршрут, дата, час, грубі/дрібні помилки з допустимих, штамп СКЛАДЕНО/НЕ СКЛАДЕНО)
EXH='function ExL_(r){let c=document.querySelector("#result .card"),o=document.getElementById("exl_");o&&o.remove();if(!c||!r||!E1||i4!=="exam")return;let F=r.faults||[],g=F.filter(f=>f.severity==="serious").length,mn=F.length-g,mx=Math.max(0,((E1.cfg&&E1.cfg.rules&&E1.cfg.rules.maxMinorFaults)||4)-1),d=new Date,z=n=>String(n).padStart(2,"0"),rn=(()=>{let v=Yn(nt);return v>=8041?"ТСЦ 8041 · "+Math.round((v-8041)*10):String(v)})(),e=document.createElement("div");e.id="exl_",e.className="exl_"+(r.passed?" ok":" bad");let row=(a,b,w)=>`<div class="r"><span>${a}</span><b${w?\' class="w"\':""}>${b}</b></div>`;e.innerHTML=`<div class="h">Екзаменаційний лист · практичний іспит</div>`+row("Маршрут","№ "+rn)+row("Дата",z(d.getDate())+"."+z(d.getMonth()+1)+"."+d.getFullYear())+row("Тривалість",g0(r.time||0))+row("Грубі помилки",String(g),g>0)+row("Інші помилки",mn+" (допустимо ≤ "+mx+")",mn>mx)+`<div class="st">${r.passed?"СКЛАДЕНО":"НЕ СКЛАДЕНО"}</div>`;let q=document.getElementById("resReason");q&&q.after(e)}'
rep('function gS(){let r=E1.result;',EXH+'function gS(){let r=E1.result;ExL_(r);')
open(sys.argv[2],'w',encoding='utf8').write(s)
print('ok6')
