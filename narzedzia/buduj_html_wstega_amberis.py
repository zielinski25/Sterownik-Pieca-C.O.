#!/usr/bin/env python3
"""Buduje samowystarczalną wizualizację Amberis w układzie referencyjnym „Wstęga”."""
from base64 import b64encode
from pathlib import Path

SOURCE = Path('google_drive/OBUDOWA_bez_kolnierzy.stl')
OUTPUT = Path('amberis-wstega-rzeczywista-obudowa.html')
B64 = b64encode(SOURCE.read_bytes()).decode('ascii')

HTML = r'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Amberis — Wstęga / rzeczywista obudowa</title>
<style>
:root{--page:#f2f3ed;--paper:#fff;--stage:#e7ede6;--ink:#203c42;--muted:#556b6d;--line:#c7d2c8;--teal:#285c54;--steel:#657f91;--steel-dark:#405868;--amber:#a85e3d;--pale:#e7ede4}*{box-sizing:border-box}html{background:var(--page)}body{margin:0;color:var(--ink);font:15px/1.46 system-ui,-apple-system,"Segoe UI",sans-serif}main{max-width:1260px;margin:auto;padding:21px}header{display:flex;justify-content:space-between;gap:28px;align-items:flex-start;border-top:3px solid #445f60;padding:14px 0 13px}small,.eyebrow{display:block;color:#99613f;letter-spacing:.12em;font-size:11px;font-weight:800}h1{font-size:clamp(28px,4vw,43px);letter-spacing:-.052em;line-height:1.02;margin:5px 0 8px}p{margin:6px 0 12px;color:var(--muted)}.source{min-width:284px;max-width:360px;border-left:1px solid var(--line);padding:3px 0 3px 15px;font-size:12px;color:var(--muted)}.source strong{color:var(--ink);display:block;font-size:13px}.layout{display:grid;grid-template-columns:minmax(0,1.78fr) minmax(290px,.92fr);background:var(--paper);border:1px solid var(--line);border-radius:15px;overflow:hidden}.stage{position:relative;min-width:0;background:var(--stage)}canvas{display:block;width:100%;height:clamp(380px,59vh,640px);touch-action:none;cursor:grab}.stage:active canvas{cursor:grabbing}.badge{position:absolute;z-index:2;left:13px;top:13px;background:#fbfcf8e8;border:1px solid #d2dbd1;border-radius:6px;padding:5px 9px;font-size:12px;pointer-events:none}.badge b{color:var(--teal)}.views{position:absolute;bottom:10px;left:10px;right:10px;display:flex;gap:6px;flex-wrap:wrap}.panel{padding:18px;border-left:1px solid var(--line)}h2{font-size:22px;line-height:1.1;letter-spacing:-.025em;margin:5px 0 8px}.rule{border:0;border-top:1px solid var(--line);margin:18px 0}button{font:inherit;border:1px solid #b9c9bc;border-radius:7px;background:#fff;color:var(--ink);padding:7px 10px;cursor:pointer}button:hover{border-color:#768f83}button.on,.primary{background:var(--teal);border-color:var(--teal);color:#fff}.primary{width:100%;font-weight:750;margin-top:8px}.views button{background:#fffffff0;font-size:13px;padding:6px 9px}.views button.on{background:var(--teal);color:#fff}.range-row{display:flex;justify-content:space-between;align-items:baseline;margin-top:14px}.value{font-variant-numeric:tabular-nums;font-size:23px;line-height:1;color:var(--amber);font-weight:800}input[type=range]{width:100%;accent-color:var(--amber)}label.check{display:flex;align-items:center;gap:7px;margin:9px 0;color:var(--ink)}input[type=checkbox]{accent-color:var(--teal);width:15px;height:15px}.chips{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-top:14px}.chip{background:var(--pale);border-radius:8px;padding:8px 10px}.chip span{display:block;font-size:11px;color:var(--muted)}.chip b{font-size:15px;line-height:1.25}.detail{margin-top:17px;display:grid;grid-template-columns:1fr 1fr;gap:12px}.note{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 15px}.note h3{font-size:14px;margin:0 0 5px}.note p{font-size:13px;margin:0}.foot{font-size:12px;color:#607173;margin:14px 2px 0}.legend{display:flex;gap:12px;flex-wrap:wrap;font-size:12px;color:#5b7073;margin-top:8px}.legend i{width:12px;height:12px;display:inline-block;border-radius:3px;margin-right:4px;vertical-align:-2px}.legend .body{background:#ba744e}.legend .ribbon{background:#657f91}.legend .axis{background:#ad7a51}@media(max-width:830px){main{padding:11px}header{display:block}.source{border-left:0;border-top:1px solid var(--line);padding:10px 0 0;margin-top:13px}.layout{grid-template-columns:1fr}.panel{border-left:0;border-top:1px solid var(--line)}canvas{height:max(350px,52vh)}.detail{grid-template-columns:1fr}}
</style>
</head>
<body>
<main>
<header>
  <div>
    <span class="eyebrow">AMBERIS / STUDIUM UŁOŻENIA</span>
    <h1>Wstęga — obudowa na wysoką półkę</h1>
    <p>Rzeczywista siatka obudowy w układzie z referencji „Amberis C · Wstęga 3D”. Górna krawędź wychyla się ku obserwatorowi.</p>
  </div>
  <div class="source"><span>MODEL ŹRÓDŁOWY</span><strong>OBUDOWA_bez_kolnierzy.stl</strong><span>85,692 × 70,037 × 106,580 mm · 11&nbsp;058 trójkątów</span></div>
</header>
<section class="layout">
  <div class="stage" id="stage">
    <div class="badge"><b>Wstęga / obróć palcem</b><br><span id="hud">20° · obudowa obraca się, wstęga pozostaje nieruchoma</span></div>
    <canvas id="cv" aria-label="Model 3D rzeczywistej obudowy Amberis na wstędze"></canvas>
    <div class="views" aria-label="Widoki">
      <button data-view="profile">Profil wstęgi</button>
      <button data-view="front">Od frontu</button>
      <button data-view="rear">Od tyłu</button>
      <button class="on" data-view="iso">Widok ¾</button>
    </div>
  </div>
  <aside class="panel">
    <small>01 / SYLWETKA</small>
    <h2>Pochył na wysoką półkę</h2>
    <p>Stopa, łukowa wstęga oraz oś są nieruchome. Obraca się wyłącznie prawdziwa obudowa STL — bez zmiany jej bryły.</p>
    <div class="range-row"><label for="angle"><b>W dół od pionu</b></label><output class="value" id="angleValue">20°</output></div>
    <input id="angle" type="range" min="0" max="30" value="20" step="1">
    <button class="primary" id="play">▶ Pokaż pochył</button>
    <div class="chips">
      <div class="chip"><span>Wysunięcie górnej krawędzi</span><b id="forward">19,4 mm</b></div>
      <div class="chip"><span>Kąt aktualny</span><b id="current">20°</b></div>
    </div>
    <hr class="rule">
    <small>02 / KONTROLA WIDOKU</small>
    <label class="check"><input id="xray" type="checkbox"> Prześwietl obudowę</label>
    <label class="check"><input id="floor" type="checkbox" checked> Pokaż półkę i siatkę odniesienia</label>
    <div class="legend"><span><i class="body"></i>obudowa STL</span><span><i class="ribbon"></i>wstęga referencyjna</span><span><i class="axis"></i>oś</span></div>
    <hr class="rule">
    <small>03 / ZASADA UŁOŻENIA</small>
    <p><b>Nie klin pod obudową.</b> To ten sam układ co w pliku „Wstęga”: nieruchomy łuk prowadzi od stopy do tylnej osi, a obudowa zmienia wyłącznie pochył wokół osi.</p>
  </aside>
</section>
<section class="detail">
  <article class="note"><h3>Co pokazuje ten HTML</h3><p>Prawdziwy, osadzony model STL i sposób jego pochylenia. Widok boczny służy do sprawdzenia kierunku ruchu: górna część idzie do przodu, w stronę osoby stojącej pod wysoką półką.</p></article>
  <article class="note"><h3>Czego nie udaje</h3><p>Wstęga jest wizualnym odtworzeniem wybranego układu referencyjnego, a nie gotowym STL do druku. Przed projektem części należy pomierzyć miejsce osi, grubość wstęgi i stabilność na rzeczywistej obudowie.</p></article>
</section>
<p class="foot">Sterowanie: przeciągnij model, aby obrócić · kółko myszy zmienia zbliżenie · przyciski pod widokiem ustawiają kontrolny kadr.</p>
</main>
<script>
const STL_B64 = '__STL_B64__';
const DIM={xmin:.415924,xmax:86.107925,ymin:0,ymax:70.037003,zmin:0,zmax:106.580002};
const CASE={cx:(DIM.xmin+DIM.xmax)/2,py:DIM.ymin+4,pz:52};
const cv=document.getElementById('cv'), ctx=cv.getContext('2d',{alpha:false});
const $=id=>document.getElementById(id);
let tris=[], angle=20, yaw=-.61, pitch=.50, zoom=1, drag=null, playing=false, animStart=0, transparent=false, showFloor=true;

function decodeSTL(){
  const raw=atob(STL_B64), bytes=new Uint8Array(raw.length); for(let i=0;i<raw.length;i++) bytes[i]=raw.charCodeAt(i);
  const dv=new DataView(bytes.buffer), count=dv.getUint32(80,true); let offset=84;
  for(let i=0;i<count;i++,offset+=50){
    const p=[]; for(let j=0;j<9;j++)p.push(dv.getFloat32(offset+12+j*4,true));
    const a=[p[3]-p[0],p[4]-p[1],p[5]-p[2]], b=[p[6]-p[0],p[7]-p[1],p[8]-p[2]];
    const n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], l=Math.hypot(...n)||1;
    if(l>.000001) tris.push({p:[[p[0],p[1],p[2]],[p[3],p[4],p[5]],[p[6],p[7],p[8]]],n:n.map(v=>v/l),kind:'case'});
  }
}
function bezier(a,b,c,d,t){const s=1-t,u=s*s*s,v=3*s*s*t,w=3*s*t*t,x=t*t*t;return [a[0]*u+b[0]*v+c[0]*w+d[0]*x,a[1]*u+b[1]*v+c[1]*w+d[1]*x]}
function ribbonMesh(){
  // Profil i proporcje według referencji „Wstęga”; ta bryła nie jest wymiarem do druku.
  const cp=[[89,3],[61,6],[17,22],[CASE.py,CASE.pz]], out=[], N=28, thick=4;
  const rings=[];
  for(let i=0;i<=N;i++){
    const t=i/N, q=bezier(cp[0],cp[1],cp[2],cp[3],t), e=.002;
    const qa=bezier(cp[0],cp[1],cp[2],cp[3],Math.max(0,t-e)), qb=bezier(cp[0],cp[1],cp[2],cp[3],Math.min(1,t+e));
    const dy=qb[0]-qa[0], dz=qb[1]-qa[1], l=Math.hypot(dy,dz)||1, ny=dz/l, nz=-dy/l;
    const half=37-26*Math.max(0,Math.min(1,(t-.25)/.65));
    rings.push([[CASE.cx-half,q[0]+ny*thick/2,q[1]+nz*thick/2],[CASE.cx+half,q[0]+ny*thick/2,q[1]+nz*thick/2],[CASE.cx-half,q[0]-ny*thick/2,q[1]-nz*thick/2],[CASE.cx+half,q[0]-ny*thick/2,q[1]-nz*thick/2]]);
  }
  for(let i=0;i<N;i++){const A=rings[i],B=rings[i+1]; for(const f of [[0,1,5],[0,5,4],[2,6,7],[2,7,3],[0,4,6],[0,6,2],[1,3,7],[1,7,5]])out.push({p:f.map(k=>(k<4?A[k]:B[k-4])),kind:'ribbon'});}
  for(const f of [[0,2,3],[0,3,1]])out.push({p:f.map(k=>rings[0][k]),kind:'ribbon'});
  return out;
}
function cylinderX(){
  const out=[], radius=3.8, len=70, n=16, y=CASE.py, z=CASE.pz;
  for(let i=0;i<n;i++){const a=i/n*Math.PI*2,b=(i+1)/n*Math.PI*2;const p=[[CASE.cx-len/2,y+Math.cos(a)*radius,z+Math.sin(a)*radius],[CASE.cx+len/2,y+Math.cos(a)*radius,z+Math.sin(a)*radius],[CASE.cx+len/2,y+Math.cos(b)*radius,z+Math.sin(b)*radius],[CASE.cx-len/2,y+Math.cos(b)*radius,z+Math.sin(b)*radius]];out.push({p:[p[0],p[1],p[2]],kind:'axis'},{p:[p[0],p[2],p[3]],kind:'axis'});}
  return out;
}
function floorMesh(){const out=[], s=145, z=-1; for(let x=-s;x<s;x+=18)out.push({p:[[CASE.cx+x,0,z],[CASE.cx+x,112,z],[CASE.cx+x+1,112,z]],kind:'grid'}); for(let y=-15;y<120;y+=18)out.push({p:[[CASE.cx-s,y,z],[CASE.cx+s,y,z],[CASE.cx+s,y+1,z]],kind:'grid'});return out}
const staticMesh=[...ribbonMesh(),...cylinderX()];
function turnPoint(p){const a=-angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a), y=p[1]-CASE.py,z=p[2]-CASE.pz;return[p[0],CASE.py+y*c-z*s,CASE.pz+y*s+z*c]}
function turnNormal(n){const a=-angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a);return[n[0],n[1]*c-n[2]*s,n[1]*s+n[2]*c]}
function camPoint(p,center,scale){const x=p[0]-center[0],y=p[1]-center[1],z=p[2]-center[2],cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);const X=cy*x-sy*y, depth=sy*x+cy*y, Y=cp*z-sp*depth, D=sp*z+cp*depth;return[cv.width/2+X*scale,cv.height*.55-Y*scale,D]}
function camNormal(n){const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch),X=cy*n[0]-sy*n[1], dep=sy*n[0]+cy*n[1],Y=cp*n[2]-sp*dep,D=sp*n[2]+cp*dep;return[X,Y,D]}
function sceneBounds(){const points=[]; for(const x of [DIM.xmin,DIM.xmax])for(const y of [DIM.ymin,DIM.ymax])for(const z of [DIM.zmin,DIM.zmax])points.push(turnPoint([x,y,z])); points.push([CASE.cx-38,89,0],[CASE.cx+38,89,0],[CASE.cx,CASE.py,CASE.pz]);let mn=[Infinity,Infinity,Infinity],mx=[-Infinity,-Infinity,-Infinity];for(const p of points)for(let i=0;i<3;i++){mn[i]=Math.min(mn[i],p[i]);mx[i]=Math.max(mx[i],p[i])}return{mid:mn.map((v,i)=>(v+mx[i])/2),size:Math.max(mx[0]-mn[0],mx[1]-mn[1],mx[2]-mn[2])*1.16}}
function color(kind,light){if(kind==='case'){const r=Math.round(132+69*light),g=Math.round(70+59*light),b=Math.round(42+39*light);return transparent?`rgba(${r},${g},${b},.34)`:`rgb(${r},${g},${b})`}if(kind==='ribbon')return`rgb(${Math.round(62+54*light)},${Math.round(82+70*light)},${Math.round(93+76*light)})`;if(kind==='axis')return`rgb(${Math.round(128+73*light)},${Math.round(83+58*light)},${Math.round(53+43*light)})`;return'rgba(64,92,85,.17)'}
function resize(){const d=Math.min(devicePixelRatio||1,1.75), r=cv.getBoundingClientRect(),w=Math.round(r.width*d),h=Math.round(r.height*d); if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;render()}}
function render(){
  const B=sceneBounds(), scale=Math.min(cv.width,cv.height)*.80/B.size*zoom, items=[];
  const add=(t,rot)=>{const pts=t.p.map(p=>camPoint(rot?turnPoint(p):p,B.mid,scale));const n=camNormal(rot?turnNormal(t.n||normal(t.p)):normal(t.p));const light=Math.max(.18,Math.min(1,Math.abs(n[0]*-.30+n[1]*-.38+n[2]*.88)));items.push({q:pts,d:(pts[0][2]+pts[1][2]+pts[2][2])/3,c:color(t.kind,light),kind:t.kind});};
  if(showFloor)floorMesh().forEach(t=>add(t,false)); staticMesh.forEach(t=>add(t,false)); tris.forEach(t=>add(t,true));
  items.sort((a,b)=>a.d-b.d);ctx.fillStyle='#e7ede6';ctx.fillRect(0,0,cv.width,cv.height);for(const it of items){ctx.beginPath();ctx.moveTo(it.q[0][0],it.q[0][1]);ctx.lineTo(it.q[1][0],it.q[1][1]);ctx.lineTo(it.q[2][0],it.q[2][1]);ctx.closePath();ctx.fillStyle=it.c;ctx.fill();}
  // delikatka linia półki, aby profil ruchu był czytelny
  if(showFloor){const A=camPoint([CASE.cx-75,0,0],B.mid,scale),Z=camPoint([CASE.cx+75,0,0],B.mid,scale);ctx.strokeStyle='rgba(42,78,70,.45)';ctx.lineWidth=Math.max(1,devicePixelRatio);ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(Z[0],Z[1]);ctx.stroke();}
}
function normal(p){const a=[p[1][0]-p[0][0],p[1][1]-p[0][1],p[1][2]-p[0][2]],b=[p[2][0]-p[0][0],p[2][1]-p[0][1],p[2][2]-p[0][2]],n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],l=Math.hypot(...n)||1;return n.map(v=>v/l)}
function updateUI(){const f=(DIM.zmax-CASE.pz)*Math.sin(angle*Math.PI/180);$('angleValue').textContent=angle+'°';$('current').textContent=angle+'°';$('forward').textContent=f.toLocaleString('pl-PL',{minimumFractionDigits:1,maximumFractionDigits:1})+' mm';$('hud').textContent=angle+'° · obudowa obraca się, wstęga pozostaje nieruchoma';render()}
function setView(name){const view={profile:[Math.PI/2,0],front:[0,0],rear:[Math.PI,0],iso:[-.61,.50]}[name];yaw=view[0];pitch=view[1];document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('on',b.dataset.view===name));render()}
$('angle').addEventListener('input',e=>{playing=false;angle=+e.target.value;updateUI()});$('xray').addEventListener('change',e=>{transparent=e.target.checked;render()});$('floor').addEventListener('change',e=>{showFloor=e.target.checked;render()});document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
$('play').addEventListener('click',()=>{if(playing){playing=false;$('play').textContent='▶ Pokaż pochył';return}playing=true;animStart=performance.now();$('play').textContent='Ⅱ Pauza'});
cv.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId)});cv.addEventListener('pointermove',e=>{if(!drag)return;yaw+=(e.clientX-drag[0])*.008;pitch=Math.max(-.15,Math.min(1.2,pitch+(e.clientY-drag[1])*.007));drag=[e.clientX,e.clientY];document.querySelectorAll('[data-view]').forEach(b=>b.classList.remove('on'));render()});cv.addEventListener('pointerup',()=>drag=null);cv.addEventListener('pointercancel',()=>drag=null);cv.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.55,Math.min(2.2,zoom*(e.deltaY>0?.91:1.1)));render()},{passive:false});
function tick(now){if(playing){const target=+$('angle').value, t=(1-Math.cos(Math.min(1,(now-animStart)/1350)*Math.PI))/2;angle=Math.round(target*t);updateUI();if(t>=1){playing=false;$('play').textContent='▶ Pokaż pochył'}}requestAnimationFrame(tick)}
decodeSTL();new ResizeObserver(resize).observe(cv);resize();updateUI();requestAnimationFrame(tick);
</script>
</body>
</html>'''

OUTPUT.write_text(HTML.replace('__STL_B64__', B64), encoding='utf-8')
print(f'Wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes) from {SOURCE}')
