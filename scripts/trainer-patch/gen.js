const ds=require("./load.js");const fs=require("fs");
const osm=[...JSON.parse(fs.readFileSync("osm_A.json")).elements,...JSON.parse(fs.readFileSync("osm_B.json")).elements];
const KX=70969.73535365069,KZ=111238.4229838222;
// обмеження нижче 20 км/год (двори, парковки: 5/10) — послаблюємо до 20, щоб не карати учня за 6 км/год
const num=v=>{if(v==null)return null;if(/^\d+$/.test(v))return Math.max(20,+v);if(v==="UA:urban")return 50;if(v==="UA:living_street")return 20;return null};
// щільний полілайн із довжинами
function line(pts){const cum=[0];for(let i=1;i<pts.length;i++)cum.push(cum[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));
 return{pts,cum,len:cum.at(-1),pose(s){let i=0;while(i<pts.length-2&&cum[i+1]<s)i++;const a=pts[i],b=pts[i+1],L=Math.max(1e-9,cum[i+1]-cum[i]),t=Math.min(1,Math.max(0,(s-cum[i])/L)),dx=(b[0]-a[0])/L,dz=(b[1]-a[1])/L;return{x:a[0]+(b[0]-a[0])*t,z:a[1]+(b[1]-a[1])*t,dx,dz}},
 project(x,z){let best={dist:1e9};for(let i=0;i<pts.length-1;i++){const a=pts[i],b=pts[i+1],L=cum[i+1]-cum[i];if(L<1e-9)continue;const dx=(b[0]-a[0])/L,dz=(b[1]-a[1])/L;let t=(x-a[0])*dx+(z-a[1])*dz;t=Math.max(0,Math.min(L,t));const px=a[0]+dx*t,pz=a[1]+dz*t,dist=Math.hypot(x-px,z-pz);if(dist<best.dist)best={dist,s:cum[i]+t,d:(x-px)*-dz+(z-pz)*dx,dx,dz}}return best}}}
const report={};const extra={};
for(const id in ds){const D=ds[id],o=D.meta.origin,kx=D.meta.kx||KX,kz=D.meta.kz||KZ;
 const P=(lat,lon)=>[(lon-o.lon)*kx,-(lat-o.lat)*kz];
 const ways=osm.filter(e=>e.type==="way"&&e.geometry&&e.tags.highway&&(e.tags.maxspeed||e.tags["maxspeed:forward"]||e.tags["maxspeed:backward"])).map(w=>({w,L:line(w.geometry.map(g=>P(g.lat,g.lon)))}));
 const bumps=osm.filter(e=>e.tags&&["bump","hump","table","cushion"].includes(e.tags.traffic_calming)).map(e=>e.type==="node"?P(e.lat,e.lon):(()=>{const g=e.geometry||[];const c=g.reduce((a,p)=>[a[0]+p.lat/g.length,a[1]+p.lon/g.length],[0,0]);return P(c[0],c[1])})());
 const X={edges:{},signs:[]};const used=new Set();for(const r of Object.values(D.routes))for(const s of r.steps)if(s.edge)used.add(s.edge);
 const rep=[];const PRV={};for(const e of D.edges)for(const n of e.next||[])(PRV[n]=PRV[n]||new Set()).add(e.id);for(const c of D.connectors)(PRV[c.to.edge]=PRV[c.to.edge]||new Set()).add(c.from.edge);for(const e of D.edges)for(const p of e.prev||[])(PRV[e.id]=PRV[e.id]||new Set()).add(p);
 for(const e of D.edges){const L=line(e.ref),W=e.lanes*e.laneWidth;const samples=[];
  for(let s=1;s<L.len-1;s+=2){const p=L.pose(s),x=p.x-p.dz*W/2,z=p.z+p.dx*W/2;let best=null;
   for(const {w,L:WL} of ways){const q=WL.project(x,z);if(q.dist>Math.max(6,W/2+3.5))continue;const cos=p.dx*q.dx+p.dz*q.dz;if(Math.abs(cos)<.85)continue;
    const t=w.tags;let v=num(cos>0?t["maxspeed:forward"]:t["maxspeed:backward"])??num(t.maxspeed);if(v==null)continue;if(!best||q.dist<best.dist)best={dist:q.dist,v}}
   samples.push(best?best.v:null)}
  // зони; невідповідність — лишаємо старе значення ребра
  let zones=[];samples.forEach((v,i)=>{const val=v??e.speedKmh,s0=i*2;if(zones.length&&zones.at(-1)[2]===val)zones.at(-1)[1]=s0+2;else zones.push([s0,s0+2,val])});
  if(!zones.length)zones=[[0,L.len,e.speedKmh]];
  // прибрати шматки <20 м (злити з сусідом)
  let ch=true;while(ch&&zones.length>1){ch=false;for(let i=0;i<zones.length;i++){if(zones[i][1]-zones[i][0]<20){const j=i>0?i-1:i+1;zones[j][0]=Math.min(zones[j][0],zones[i][0]);zones[j][1]=Math.max(zones[j][1],zones[i][1]);zones.splice(i,1);ch=true;break}}
   for(let i=0;i<zones.length-1;i++)if(zones[i][2]===zones[i+1][2]){zones[i][1]=zones[i+1][1];zones.splice(i+1,1);ch=true;break}}
  zones[0][0]=0;zones.at(-1)[1]=L.len+1;
  const eb=[];for(const b of bumps){const q=L.project(b[0],b[1]);if(q.s>.5&&q.s<L.len-.5&&q.d>-1.5&&q.d<W+1.5)eb.push(+q.s.toFixed(1))}
  const changed=zones.length>1||zones[0][2]!==e.speedKmh;
  if(changed||eb.length){X.edges[e.id]={};if(changed)X.edges[e.id].z=zones.map(z=>[+z[0].toFixed(1),+z[1].toFixed(1),z[2]]);if(eb.length)X.edges[e.id].b=eb.sort((a,b)=>a-b)}
  if(used.has(e.id)&&(changed||eb.length))rep.push(`${e.id}(${e.name||"-"},${L.len.toFixed(0)}м): ${e.speedKmh} → ${zones.map(z=>z[2]+"@"+z[0].toFixed(0)).join(" ")}${eb.length?"  лежачих:"+eb.length:""}`);
  // знаки: «обмеження» на початку кожної зони, де значення відрізняється від попереднього (на початку ребра — якщо <50 і відрізняється від попередніх ребер)
  const prevV=[...(PRV[e.id]||[])].map(pid=>{const pe=D.edges.find(x=>x.id===pid);if(!pe)return null;const pz=X.edges[pid]&&X.edges[pid].z;return pz?pz.at(-1)[2]:pe.speedKmh});
  zones.forEach((z,i)=>{const pv=prevV.filter(v=>v!=null),before=i>0?zones[i-1][2]:(pv.length?(pv.every(v=>v===z[2])?z[2]:Math.min(...pv)):50);if(z[2]===before)return;if(i===0&&z[2]>=50&&!prevV.length)return;const s=Math.min(L.len-1,z[0]+3),p=L.pose(s),d=W+1.2;X.signs.push({kind:z[2]>=50&&before<50?"speedEnd":"speed",v:z[2],was:before,edge:e.id,s:+s.toFixed(1),x:+(p.x-p.dz*d).toFixed(2),z:+(p.z+p.dx*d).toFixed(2),a:+Math.atan2(p.dx,-p.dz).toFixed(4)})});
  for(const bs of eb){const s=Math.max(.5,bs-30),p=L.pose(s),d=W+1.2;if(bs>8)X.signs.push({kind:"bump",edge:e.id,s:+s.toFixed(1),x:+(p.x-p.dz*d).toFixed(2),z:+(p.z+p.dx*d).toFixed(2),a:+Math.atan2(p.dx,-p.dz).toFixed(4)})}
 }
 // знаки пріоритету: «Головна дорога» (2.3) на головній перед виїздом зі «Дати дорогу»
 const sideAt=(e,s,kind)=>{const L=line(e.ref),W=e.lanes*e.laneWidth,p=L.pose(s),d=W+1.2;return{kind,edge:e.id,s:+s.toFixed(1),x:+(p.x-p.dz*d).toFixed(2),z:+(p.z+p.dx*d).toFixed(2),a:+Math.atan2(p.dx,-p.dz).toFixed(4)}};
 const gwEdges=new Set(D.edges.filter(e=>e.features.some(f=>f.kind==="giveWay")).map(e=>e.id));
 for(const sl of D.stopLines||[]){if(sl.kind!=="giveWay")continue;const px=(sl.a[0]+sl.b[0])/2,pz=(sl.a[1]+sl.b[1])/2;
  for(const e of D.edges){if(gwEdges.has(e.id))continue;const L=line(e.ref),W=e.lanes*e.laneWidth,q=L.project(px,pz);if(q.dist>(q.s>=L.len-1?W+18:W+8)||q.s<20)continue;X.signs.push(sideAt(e,Math.min(q.s,L.len)-16,"main"))}}
 // під світлофорами (2 фази): головна — ширша дорога; на випадок, коли світлофор не працює
 X.ctrlMain={};for(const c of D.controllers||[]){if(!c.groups||c.groups.length<2)continue;const ap=[];for(const e of D.edges)for(const f of e.features)if(f.kind==="signal"&&f.ctrl===c.id)ap.push({e,f});
  if(!ap.length)continue;const w=g=>Math.max(0,...ap.filter(a=>a.f.group===g).map(a=>a.e.lanes));const mg=w("B")>w("A")?"B":"A";X.ctrlMain[c.id]=mg;
  for(const{e,f}of ap)if(f.stop>8)X.signs.push(sideAt(e,f.stop-6,f.group===mg?"main":"giveWay"))}
 X.signs=X.signs.filter((g,i)=>g.kind!=="main"||!X.signs.slice(0,i).some(h=>h.kind==="main"&&h.edge===g.edge&&Math.abs(h.s-g.s)<40));
 X.signs=X.signs.filter((g,i)=>!X.signs.slice(0,i).some(h=>h.kind===g.kind&&h.v===g.v&&Math.hypot(h.x-g.x,h.z-g.z)<4&&Math.abs(Math.cos(h.a-g.a))>.7&&Math.cos(h.a-g.a)>0));extra[id]=X;report[id]=rep}
fs.writeFileSync("extra.json",JSON.stringify(extra));
for(const id in report){console.log("==",id,"знаків",extra[id].signs.length);for(const l of report[id])console.log("  "+l)}
