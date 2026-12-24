import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Matrix Letter Generator", page_icon="💌", layout="wide")

st.markdown("""
<style>
    .stApp { background: #070b0a; color: #e8fff0; }
    [data-testid="stSidebar"] { background: #0b1210; }
    h1, h2, h3 { color: #b8ffd0 !important; }
    .stCaption, small { color: #9db9a8 !important; }
    div[data-testid="stDownloadButton"] button { width: 100%; }
</style>
""", unsafe_allow_html=True)

st.title("💌 Matrix Letter Generator")
st.caption("Amplop, tulisan, bunga, batang, dan daun dibentuk dari karakter Matrix secara real-time.")

# One-time edition: fixed for Chris Maverick. No editor controls.
recipient = "Chris Maverick"
headline = "A LITTLE SOMETHING FOR YOU"
message = (
    "Chris Maverick,\n\n"
    "You make ordinary moments a little more memorable.\n"
    "Thanks for the laughs, the random talks, and just being you.\n"
    "Keep being wonderfully you, and never forget how appreciated you are.\n\n"
    "No big speech. Just a little reminder that you matter. ✦"
)
sender = "ur boy friend"
flower_type = "Mawar"
palette = "Emerald + pink"
density = 7
speed = 5
envelope_size = "Besar"

st.markdown("""
<style>
    .stApp { background: #050a08; color: #e8fff0; }
    h1, h2, h3 { color: #caffdf !important; }
    .stCaption, small { color: #9db9a8 !important; }
    #MainMenu, footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)
st.title("💌 A Matrix Letter for Chris")
st.caption("A one-time interactive letter — made of living code, with a dimensional 3D-inspired look.")

palette_map = {
    "Emerald + pink": {"main": "#53ff9a", "bright": "#caffdf", "accent": "#ff8fc8", "dark": "#0a4a2b"},
    "Emerald + putih": {"main": "#53ff9a", "bright": "#effff5", "accent": "#b7ffd3", "dark": "#0a4a2b"},
    "Gold + pink": {"main": "#ffd36a", "bright": "#fff1bd", "accent": "#ff8fc8", "dark": "#65451a"},
    "Ungu + biru": {"main": "#b89aff", "bright": "#e8ddff", "accent": "#65d8ff", "dark": "#35205f"},
}
config = {
    "recipient": recipient,
    "headline": headline,
    "message": message,
    "sender": sender,
    "flowerType": flower_type,
    "palette": palette_map[palette],
    "density": density,
    "speed": speed,
    "envelopeSize": envelope_size,
}
config_json = json.dumps(config, ensure_ascii=False).replace("</", "<\\/")

HTML = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box} html,body{margin:0;background:#050907;color:#eafff1;font-family:Inter,system-ui,sans-serif;perspective:1200px}
#wrap{position:relative;width:100%;height:min(78vh,760px);min-height:540px;overflow:hidden;border:1px solid #276b43;border-radius:22px;background:radial-gradient(ellipse at 50% 42%,#183d29 0%,#09170f 48%,#020503 100%);box-shadow:0 28px 70px #000b,inset 0 0 55px #42ff8b18;transform:rotateX(2deg);transform-style:preserve-3d}
canvas{position:absolute;inset:0;width:100%;height:100%}#flower3d{z-index:2;pointer-events:none}
#hud{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none;text-align:center;padding:18px}
#hint{position:absolute;bottom:18px;left:0;right:0;text-align:center;color:#b9e8ca;font-size:12px;letter-spacing:.12em;text-transform:uppercase;text-shadow:0 0 10px #3aff8b}
#top{position:absolute;top:15px;left:18px;right:18px;display:flex;justify-content:space-between;color:#80c99c;font-size:11px;letter-spacing:.15em;text-transform:uppercase;pointer-events:none}
#actions{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin:12px 0 4px}
button{background:#10281b;color:#d9ffe6;border:1px solid #3b9b61;border-radius:999px;padding:10px 18px;font-weight:650;cursor:pointer}
button:hover{background:#19432c}button:disabled{opacity:.45;cursor:not-allowed}
#status{font-size:12px;color:#9bb9a5;margin:6px 0 0;text-align:center;min-height:18px}
@media(max-width:600px){#wrap{height:70vh;min-height:480px}#top{font-size:9px}}
</style>
</head>
<body>
<div id="wrap">
  <canvas id="scene"></canvas>
  <canvas id="flower3d"></canvas>
  <div id="top"><span>MATRIX LETTER // INTERACTIVE</span><span id="phase">01 — SEALED</span></div>
  <div id="hud"></div>
  <div id="hint">Tap the envelope to open</div>
</div>
<div id="actions">
  <button id="openBtn">✦ Open envelope</button>
  <button id="replayBtn">↻ Replay</button>
  <button id="recordBtn">● Record video</button>
  <button id="fullBtn">⛶ Fullscreen</button>
</div>
<div id="status">Tip: buka amplop untuk memulai animasi. Rekaman mengikuti animasi yang sedang berjalan.</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
<script>
const CFG = __CONFIG__;
const canvas=document.getElementById('scene'), ctx=canvas.getContext('2d');
const wrap=document.getElementById('wrap'), hud=document.getElementById('hud');
const hint=document.getElementById('hint'), phaseEl=document.getElementById('phase'), statusEl=document.getElementById('status');
const p=CFG.palette, chars="01アイウエオカキクケコサシスセソタチツテトナニヌネノABCDEFGHIJKLMNOPQRSTUVWXYZ#$%&";
let W=0,H=0,dpr=1, particles=[], streams=[], phase=0, started=0, opened=false, raf=0, recording=false, recorder=null, chunks=[];
const rand=(a,b)=>a+Math.random()*(b-a);
function resize(){const r=wrap.getBoundingClientRect();dpr=Math.min(devicePixelRatio||1,2);W=r.width;H=r.height;canvas.width=Math.floor(W*dpr);canvas.height=Math.floor(H*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);makeStreams();}
function makeStreams(){streams=[];let n=Math.floor(W/13);for(let i=0;i<n;i++)streams.push({x:i*13,y:rand(-H,H),v:rand(1,3)*CFG.speed*.35,len:rand(5,18),a:rand(.15,.65)});}
function textParticles(text, fontSize, y, color, spacing=5){
 const off=document.createElement('canvas'), oc=off.getContext('2d');off.width=W;off.height=H;
 oc.fillStyle='#fff';oc.textAlign='center';oc.textBaseline='middle';oc.font=`800 ${fontSize}px Georgia,serif`;oc.fillText(text,W/2,y, W*.88);
 const data=oc.getImageData(0,0,W,H).data, arr=[];
 for(let yy=0;yy<H;yy+=spacing)for(let xx=0;xx<W;xx+=spacing){if(data[(yy*W+xx)*4+3]>100)arr.push({x:xx,y:yy});}
 return arr.map(pt=>({x:rand(0,W),y:rand(0,H),tx:pt.x,ty:pt.y,ch:chars[Math.floor(rand(0,chars.length))],size:rand(7,12),color,alpha:rand(.55,1),vx:0,vy:0}));
}
function drawMatrixText(list, t){for(const q of list){q.x+=(q.tx-q.x)*.055;q.y+=(q.ty-q.y)*.055;ctx.globalAlpha=q.alpha*(.7+.3*Math.sin(t*.003+q.tx));ctx.fillStyle=q.color;ctx.font=`${q.size}px monospace`;ctx.fillText(q.ch,q.x,q.y);}ctx.globalAlpha=1;}
function drawEnvelope(t){
 const scale=CFG.envelopeSize==="Kecil"?.72:CFG.envelopeSize==="Besar"?1.12:1;
 const ew=Math.min(W*.62,390)*scale, eh=ew*.62, x=W/2-ew/2, y=H*.52-eh/2;
 ctx.save();ctx.shadowBlur=28;ctx.shadowColor=p.main;ctx.strokeStyle=p.main;ctx.lineWidth=1.3;
 // layered glyph edges create a raised, dimensional envelope effect
 for(let layer=4;layer>=1;layer--){ctx.globalAlpha=.08;ctx.fillStyle=p.main;ctx.font=`${10+layer}px monospace`;ctx.fillText("MATRIX // CHRIS",x+layer*2,y-10+layer*2);}ctx.globalAlpha=1;
 // envelope outline constructed from code glyphs along geometric paths
 const paths=[[[x,y],[x+ew,y],[x+ew,y+eh],[x,y+eh],[x,y]],[[x,y],[x+ew/2,y+eh*.58],[x+ew,y]],[[x,y+eh],[x+ew*.5,y+eh*.48],[x+ew,y+eh]],[[x,y],[x+ew*.5,y+eh*.58],[x+ew,y],[x+ew*.5,y+eh*.48],[x,y]]];
 for(const path of paths){for(let k=0;k<path.length-1;k++){let [ax,ay]=path[k],[bx,by]=path[k+1],steps=Math.ceil(Math.hypot(bx-ax,by-ay)/8);for(let i=0;i<=steps;i++){let u=i/steps,xx=ax+(bx-ax)*u,yy=ay+(by-ay)*u;ctx.fillStyle=(i%4===0)?p.bright:p.main;ctx.font='10px monospace';ctx.fillText(chars[Math.floor((i+t*.02)%chars.length)],xx,yy);}}}
 // floating envelope code texture
 ctx.globalAlpha=.22;for(let i=0;i<90;i++){let xx=x+rand(0,ew),yy=y+rand(0,eh);ctx.fillStyle=p.main;ctx.font='9px monospace';ctx.fillText(chars[Math.floor(rand(0,chars.length))],xx,yy);}
 ctx.restore();
}
// The bouquet is rendered as real 3D meshes in a separate WebGL scene below.
function drawStreams(t){ctx.font='11px monospace';for(const s of streams){for(let j=0;j<s.len;j++){let yy=((s.y-j*15)%(H+200)+H+200)%(H+200)-100;ctx.globalAlpha=s.a*(1-j/s.len);ctx.fillStyle=j===0?p.bright:p.main;ctx.fillText(chars[Math.floor((j+t*.02+s.x)%chars.length)],s.x,yy);}s.y+=s.v;}ctx.globalAlpha=1;}
function burst(t){for(let i=0;i<230;i++){let a=rand(0,Math.PI*2),v=rand(1,5)*CFG.speed*.35;particles.push({x:W/2,y:H*.53,vx:Math.cos(a)*v,vy:Math.sin(a)*v,life:rand(45,110),ch:chars[Math.floor(rand(0,chars.length))]});}}
function drawBurst(){for(let i=particles.length-1;i>=0;i--){let q=particles[i];q.x+=q.vx;q.y+=q.vy;q.vx*=.985;q.vy*=.985;q.life--;ctx.globalAlpha=Math.max(0,q.life/100);ctx.fillStyle=i%3===0?p.accent:p.main;ctx.font='11px monospace';ctx.fillText(q.ch,q.x,q.y);if(q.life<=0)particles.splice(i,1);}ctx.globalAlpha=1;}
let titlePts=[], namePts=[];
function reset(){phase=0;opened=false;particles=[];titlePts=[];namePts=[];started=performance.now();phaseEl.textContent='01 — SEALED';hint.textContent='Tap the envelope to open';hud.innerHTML='';}
function open(){if(opened)return;opened=true;phase=1;started=performance.now();burst();phaseEl.textContent='02 — OPENING';hint.textContent='Matrix particles are assembling';}
function frame(t){
 ctx.fillStyle='rgba(3,7,5,.22)';ctx.fillRect(0,0,W,H);
 drawStreams(t);
 if(!opened){drawEnvelope(t);ctx.fillStyle=p.bright;ctx.textAlign='center';ctx.font='13px monospace';ctx.fillText('✦ '+CFG.recipient+' ✦',W/2,H*.19);ctx.textAlign='left';}
 else{
  let elapsed=t-started;drawBurst();
  if(elapsed>900 && phase<2){phase=2;titlePts=textParticles(CFG.headline,Math.min(48,W*.095),H*.38,p.bright,Math.max(4,10-CFG.density));namePts=textParticles(CFG.recipient,Math.min(34,W*.07),H*.49,p.main,Math.max(4,10-CFG.density));phaseEl.textContent='03 — MESSAGE';hint.textContent='A message made of living code';}
  if(phase>=2){drawMatrixText(titlePts,t);drawMatrixText(namePts,t);}
  if(elapsed>1800){phaseEl.textContent='04 — 3D BOUQUET';hint.textContent='A real 3D bouquet is blooming';}
  if(elapsed>2500){
   ctx.textAlign='center';ctx.fillStyle=p.bright;ctx.font='13px Georgia,serif';
   const lines=CFG.message.split('\n').slice(0,5);lines.forEach((line,i)=>ctx.fillText(line,W/2,H*.78+i*19,W*.84));
   ctx.fillStyle=p.main;ctx.font='11px monospace';ctx.fillText('— '+CFG.sender+' —',W/2,H*.91);ctx.textAlign='left';
  }
 }
 ctx.globalAlpha=1;raf=requestAnimationFrame(frame);
}
canvas.addEventListener('click',open);document.getElementById('openBtn').onclick=open;
document.getElementById('replayBtn').onclick=()=>{reset();};
document.getElementById('fullBtn').onclick=()=>{if(!document.fullscreenElement)wrap.requestFullscreen?.();else document.exitFullscreen?.();};
document.getElementById('recordBtn').onclick=()=>{
 if(recording){recorder?.stop();return;}
 const stream=canvas.captureStream(30);
 let mime='video/mp4';
 if(!MediaRecorder.isTypeSupported(mime)){mime='video/webm;codecs=vp9';if(!MediaRecorder.isTypeSupported(mime))mime='video/webm';}
 try{
  chunks=[];recorder=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:8000000});
  recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
  recorder.onstop=()=>{const blob=new Blob(chunks,{type:mime});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='matrix-letter.'+(mime.includes('mp4')?'mp4':'webm');a.click();setTimeout(()=>URL.revokeObjectURL(url),3000);recording=false;document.getElementById('recordBtn').textContent='● Record video';statusEl.textContent='Rekaman selesai. Jika formatnya WebM, unggah ke konverter di bawah untuk membuat MP4.';};
  recorder.start();recording=true;document.getElementById('recordBtn').textContent='■ Stop recording';statusEl.textContent='Merekam canvas... klik Stop recording untuk mengunduh.';
 }catch(e){statusEl.textContent='Perekaman tidak didukung browser ini: '+e.message;}
};

// TRUE 3D FLOWER BOUQUET — curved petal meshes, stems, leaves and a wrapped bouquet.
const flowerCanvas=document.getElementById('flower3d');
let flowerRenderer=null, flowerScene=null, flowerCamera=null, bouquet=null, flowerMeshes=[];
function petalGeometry(){
 const verts=[], norms=[], uvs=[], idx=[]; const rows=18, cols=12;
 for(let i=0;i<=rows;i++){const u=i/rows;for(let j=0;j<=cols;j++){const v=(j/cols-.5)*2;
  const width=Math.sin(Math.PI*u)*(.10+.25*u);
  const x=v*width, y=u*.95, z=.18*Math.sin(Math.PI*u)+.12*(1-v*v)*Math.sin(Math.PI*u);
  verts.push(x,y,z); uvs.push(j/cols,u);
 }}
 for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){let a=i*(cols+1)+j,b=a+cols+1;idx.push(a,b,a+1,b,b+1,a+1);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));g.setIndex(idx);g.computeVertexNormals();return g;
}
function makeFlower(parent,x,y,z,color,size,petals=8){
 const group=new THREE.Group();group.position.set(x,y,z);parent.add(group);
 const petalGeo=petalGeometry();const mat=new THREE.MeshStandardMaterial({color,roughness:.34,metalness:.08,side:THREE.DoubleSide,emissive:color,emissiveIntensity:.08});
 for(let i=0;i<petals;i++){const m=new THREE.Mesh(petalGeo,mat);m.rotation.z=i*Math.PI*2/petals;m.scale.set(size,size,size);m.position.y=.65*size;m.userData.bloom=0;group.add(m);flowerMeshes.push(m);}
 const center=new THREE.Mesh(new THREE.SphereGeometry(.14*size,20,16),new THREE.MeshStandardMaterial({color:0xffd76b,roughness:.55}));center.position.z=.12*size;center.position.y=.65*size;group.add(center);
 return group;
}
function makeStem(parent,x,z,height,lean=0){const g=new THREE.CylinderGeometry(.035,.055,height,10);const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:0x218b50,roughness:.7}));m.position.set(x,-height/2,z);m.rotation.z=lean;parent.add(m);return m;}
function makeLeaf(parent,x,y,z,rot=0){const geo=new THREE.SphereGeometry(1,16,10);const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:0x36b96a,roughness:.55,side:THREE.DoubleSide}));m.scale.set(.16,.48,.055);m.position.set(x,y,z);m.rotation.z=rot;parent.add(m);}
function initBouquet(){
 if(!window.THREE){statusEl.textContent='Library 3D belum termuat. Periksa koneksi internet lalu muat ulang.';return;}
 flowerScene=new THREE.Scene();flowerScene.fog=new THREE.Fog(0x07140d,8,19);
 flowerCamera=new THREE.PerspectiveCamera(36,1,.1,100);flowerCamera.position.set(0,1.15,10);flowerCamera.lookAt(0,.1,0);
 flowerRenderer=new THREE.WebGLRenderer({canvas:flowerCanvas,alpha:true,antialias:true});flowerRenderer.setPixelRatio(Math.min(devicePixelRatio||1,2));flowerRenderer.setClearColor(0x000000,0);
 flowerScene.add(new THREE.AmbientLight(0xffffff,1.45));const key=new THREE.PointLight(0x9dffc0,34,20);key.position.set(-3,4,5);flowerScene.add(key);const pinkLight=new THREE.PointLight(0xff83c8,20,15);pinkLight.position.set(3,1,3);flowerScene.add(pinkLight);
 bouquet=new THREE.Group();flowerScene.add(bouquet);
 const colors=[0xff78b7,0xffb4d5,0xf6e8ff,0xff5f9f,0xffd1e4];
 const positions=[[-1.35,.25,.0],[-.72,.9,.25],[0,1.2,.45],[.78,.82,.2],[1.38,.22,-.05]];
 positions.forEach((pos,i)=>{const [x,y,z]=pos;const h=2.25+y*.25;makeStem(bouquet,x*.55,z,h,(x*.10));makeLeaf(bouquet,x*.55-.22,-.75,z+.1,-.65);makeLeaf(bouquet,x*.55+.2,-1.12,z+.12,.65);const f=makeFlower(bouquet,x,y,z,colors[i],.78+(i===2?.12:0),i===2?10:8);f.rotation.x=-.12;});
 // Green gathered stems and a dimensional ribbon around the bouquet base.
 const wrap=new THREE.Mesh(new THREE.ConeGeometry(.92,.85,32,1,true),new THREE.MeshStandardMaterial({color:0x174f35,side:THREE.DoubleSide,roughness:.5}));wrap.position.set(0,-1.35,.2);wrap.rotation.x=Math.PI;bouquet.add(wrap);
 const ribbon=new THREE.Mesh(new THREE.TorusGeometry(.52,.055,10,48),new THREE.MeshStandardMaterial({color:0xff8fc8,metalness:.25,roughness:.3}));ribbon.position.set(0,-1.25,.45);bouquet.add(ribbon);
 bouquet.scale.setScalar(.001);
}
function resize3d(){if(!flowerRenderer)return;const r=wrap.getBoundingClientRect();flowerRenderer.setSize(r.width,r.height,false);flowerCamera.aspect=r.width/r.height;flowerCamera.updateProjectionMatrix();}
function animate3d(now){requestAnimationFrame(animate3d);if(!flowerRenderer)return;const elapsed=opened?now-started:0;const bloom=opened?Math.min(1,Math.max(0,(elapsed-1500)/1500)):0;const target=.64*bloom;const current=bouquet.scale.x;const next=current+(target-current)*.035;bouquet.scale.setScalar(next);bouquet.rotation.y=Math.sin(now*.00045)*.10;bouquet.position.y=-1.05+Math.sin(now*.0012)*.025;if(bloom>0){flowerCanvas.style.opacity=String(Math.min(1,bloom*1.8));}else{flowerCanvas.style.opacity="0";}flowerRenderer.render(flowerScene,flowerCamera);}

initBouquet();resize3d();window.addEventListener('resize',resize3d);requestAnimationFrame(animate3d);

resize();window.addEventListener('resize',resize);reset();cancelAnimationFrame(raf);raf=requestAnimationFrame(frame);
</script>
</body>
</html>
""".replace("__CONFIG__", config_json)

st.subheader("1. Preview surat interaktif")
components.html(HTML, height=840, scrolling=False)

st.subheader("2. Save your letter as a video")
st.write("Tekan Record video di bawah animasi. Jika browser mengunduh WebM, unggah hasilnya di sini untuk mengubahnya menjadi MP4.")
uploaded = st.file_uploader("Unggah rekaman WebM", type=["webm", "mp4"])
if uploaded:
    if uploaded.type == "video/mp4" or uploaded.name.lower().endswith(".mp4"):
        st.success("File sudah MP4.")
        st.download_button("Unduh MP4", uploaded.getvalue(), file_name="matrix-letter.mp4", mime="video/mp4")
    elif shutil.which("ffmpeg") is None:
        st.error("FFmpeg tidak ditemukan. Instal FFmpeg atau gunakan browser yang mendukung perekaman MP4.")
    elif st.button("Konversi ke MP4"):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "input.webm"
            dst = Path(td) / "matrix-letter.mp4"
            src.write_bytes(uploaded.getvalue())
            result = subprocess.run(
                ["ffmpeg", "-y", "-i", str(src), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(dst)],
                capture_output=True, text=True
            )
            if result.returncode == 0 and dst.exists():
                st.success("Konversi berhasil.")
                st.download_button("⬇️ Unduh Matrix Letter MP4", dst.read_bytes(), file_name="matrix-letter.mp4", mime="video/mp4")
            else:
                st.error("Konversi gagal. Detail: " + (result.stderr[-1200:] if result.stderr else "FFmpeg error"))

st.divider()
st.caption("Special one-time edition for Chris Maverick. Amplop, bunga, batang, daun, judul, dan nama dibuat dari karakter Matrix; isi surat tetap berupa teks agar nyaman dibaca.")
