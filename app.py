import io
import json
import os
import re
import uuid
from pathlib import Path
from urllib.parse import quote

from flask import Flask, jsonify, render_template_string, request, send_file, abort, url_for
from PIL import Image, ImageDraw, ImageFont, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()

# ============================================================
# HH GOA 2026 — FRAME / BUILDER ID GENERATOR
# Unified flow:
# photo -> details -> one-click Builder ID
# ============================================================

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

BASE_DIR = Path(__file__).resolve().parent
GENERATED = BASE_DIR / "generated"
GENERATED.mkdir(exist_ok=True)

PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")

# Original HH Goa-inspired palette / visual system.
DARK = (7, 18, 24, 255)
NAVY = (12, 30, 40, 255)
CREAM = (248, 245, 235, 255)
LIME = (205, 239, 35, 255)
CYAN = (0, 169, 222, 255)
BLUE = (35, 125, 232, 255)
MAGENTA = (235, 20, 112, 255)
ORANGE = (255, 104, 32, 255)
YELLOW = (255, 203, 53, 255)
WHITE = (255, 255, 255, 255)
MUTED = (115, 136, 145, 255)

VIBES = [
    "Shipper",
    "Hacker",
    "Explorer",
    "Designer",
    "Problem Solver",
    "Wildcard",
]

TITLE_RULES = [
    (("python", "ai", "ml", "machine learning", "data", "analytics"), "SIGNAL ENGINEER"),
    (("aerospace", "aviation", "aircraft", "drone", "rocket"), "FLIGHT BUILDER"),
    (("design", "ui", "ux", "creative"), "SYSTEM STYLIST"),
    (("product", "pm", "founder", "startup"), "SHIP ARCHITECT"),
    (("web3", "crypto", "blockchain", "solidity"), "PROTOCOL BUILDER"),
    (("backend", "api", "server", "cloud", "devops"), "INFRA BUILDER"),
    (("frontend", "react", "javascript", "typescript", "web"), "INTERFACE BUILDER"),
    (("marketing", "growth", "community"), "ATTENTION ENGINEER"),
    (("robot", "hardware", "embedded", "iot", "electronics"), "HARDWARE HACKER"),
]

VIBE_TITLES = {
    "Shipper": "VELOCITY BUILDER",
    "Hacker": "EDGE BREAKER",
    "Explorer": "SIGNAL SEEKER",
    "Designer": "SYSTEM STYLIST",
    "Problem Solver": "SOLUTION ENGINEER",
    "Wildcard": "CHAOS BUILDER",
}


# ============================================================
# WEB UI
# ============================================================

HOME_HTML = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#071218">
<title>HH Goa 2026 — Builder ID</title>
<style>
:root{
  --bg:#071218;--panel:#0c1b23;--panel2:#10252e;
  --cream:#f8f5eb;--lime:#cdef23;--cyan:#00a9de;
  --blue:#237de8;--pink:#eb1470;--orange:#ff6820;
  --muted:#738891;--line:#263c46;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0;background:
  radial-gradient(circle at 85% 15%,rgba(235,20,112,.12),transparent 24%),
  radial-gradient(circle at 10% 70%,rgba(0,169,222,.10),transparent 28%),
  var(--bg);
  color:var(--cream);
  font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
}
button,input,select{font:inherit}
.wrap{max-width:1180px;margin:auto;padding:20px 22px 60px}
.nav{height:52px;display:flex;align-items:center;justify-content:space-between}
.logo{font-weight:1000;letter-spacing:-.08em;font-size:23px}
.logo i{font-style:normal;color:var(--lime)}
.logo b{color:var(--pink)}
.date{font-size:11px;font-weight:800;letter-spacing:.14em;color:#a7b6ba}
.hero{display:grid;grid-template-columns:.92fr 1.08fr;gap:48px;align-items:center;padding:50px 0 30px}
.eyebrow{font-size:11px;letter-spacing:.18em;color:var(--lime);font-weight:900;text-transform:uppercase}
h1{font-size:clamp(52px,7vw,88px);line-height:.86;letter-spacing:-.075em;margin:13px 0 22px;font-weight:1000}
h1 em{font-style:normal;color:var(--lime)}
.hero-copy{max-width:570px;color:#a9b7bb;font-size:17px;line-height:1.55}
.visual{position:relative;min-height:510px;display:flex;align-items:center;justify-content:center}
.visual-card{
  width:min(500px,90vw);aspect-ratio:1/1.24;background:#f7f4ea;
  border-radius:24px;position:relative;overflow:hidden;
  box-shadow:0 35px 100px rgba(0,0,0,.42);
  transform:rotate(1deg);
}
.visual-card .circle{
  position:absolute;left:14%;top:15%;width:72%;aspect-ratio:1;border-radius:50%;
  border:8px solid #102b3a;background:linear-gradient(135deg,#dfe5e6,#b5c6c9);
}
.visual-card .circle:after{
  content:"";position:absolute;inset:9px;border-radius:50%;
  border:2px solid #fff;
}
.vline{position:absolute;right:28px;top:38%;writing-mode:vertical-rl;color:#102b3a;font-size:9px;font-weight:1000;letter-spacing:.3em}
.ribbon{
  position:absolute;left:16%;right:10%;top:55%;height:70px;
  background:var(--cyan);transform:skewX(-17deg);
  display:flex;align-items:center;justify-content:center;
  box-shadow:12px 12px 0 var(--orange),-13px -10px 0 var(--pink);
}
.ribbon span{transform:skewX(17deg);font-weight:1000;letter-spacing:.14em}
.shapes span{position:absolute;display:block}
.s1{width:140px;height:24px;background:var(--pink);right:-15px;top:14%}
.s2{width:95px;height:18px;background:var(--orange);right:55px;top:9%;transform:rotate(-8deg)}
.s3{width:160px;height:10px;background:var(--cyan);right:25px;top:18%;transform:rotate(-47deg)}
.s4{width:130px;height:15px;background:var(--blue);left:-25px;top:52%;transform:rotate(-45deg)}
.s5{width:100px;height:16px;background:var(--orange);left:30px;top:62%;transform:rotate(-45deg)}
.zig{color:var(--pink);font-size:34px;font-weight:1000}
.z1{left:8%;top:18%}.z2{right:12%;bottom:23%}
.tools{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-top:12px}
.tool{border:1px solid var(--line);background:rgba(12,27,35,.84);border-radius:18px;padding:15px}
.tool strong{display:block;font-size:12px;margin-bottom:5px}.tool small{color:#8ea0a6;line-height:1.4}
.generator{background:rgba(12,27,35,.92);border:1px solid var(--line);border-radius:28px;padding:24px;margin-top:18px;box-shadow:0 30px 90px rgba(0,0,0,.2)}
.step{display:none}.step.active{display:block}
.step-title{font-size:14px;font-weight:1000;letter-spacing:.05em;margin-bottom:16px}
.upload{
  border:1px dashed #58707a;border-radius:20px;min-height:210px;
  display:flex;align-items:center;justify-content:center;text-align:center;
  background:linear-gradient(145deg,#0b1920,#0a151b);cursor:pointer;transition:.2s;
}
.upload.drag{border-color:var(--lime);background:#10211a}
.upload-icon{font-size:35px;color:var(--lime);margin-bottom:8px}
.upload strong{display:block;font-size:18px}.upload small{color:#80939a}
.file{display:none}
.photo-preview{display:none;position:relative;max-width:330px;margin:18px auto 0}
.photo-preview.show{display:block}
.photo-preview img{width:100%;border-radius:18px;display:block;aspect-ratio:1/1;object-fit:cover}
.change{position:absolute;right:10px;bottom:10px;background:#071218;color:var(--lime);border:1px solid var(--lime);border-radius:10px;padding:8px 10px;font-size:11px;font-weight:900;cursor:pointer}
.details{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.field{margin-bottom:14px}.field.full{grid-column:1/-1}
label{display:block;text-transform:uppercase;letter-spacing:.13em;font-size:10px;color:#87999f;font-weight:900;margin-bottom:7px}
input,select{
 width:100%;background:#08151b;border:1px solid #314851;color:var(--cream);
 padding:14px;border-radius:12px;outline:none;
}
input:focus,select:focus{border-color:var(--lime);box-shadow:0 0 0 3px rgba(205,239,35,.09)}
.check{display:flex;align-items:center;gap:9px;color:#c0cbce;font-size:13px;margin:3px 0 16px}
.check input{width:16px;height:16px;accent-color:var(--lime)}
.btn{
 border:0;border-radius:13px;padding:15px 18px;font-weight:1000;cursor:pointer;
 display:flex;align-items:center;justify-content:center;gap:8px;text-decoration:none;
}
.btn.lime{background:var(--lime);color:#071218}.btn.dark{background:#000;color:white;border:1px solid #25343a}
.btn.secondary{background:#172c35;color:var(--cream);border:1px solid #334d58}
.btn.full{width:100%}
.row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.back{background:none;border:0;color:#9eb0b6;font-weight:800;cursor:pointer;margin-bottom:13px;padding:0}
.result{display:none}.result.show{display:block}
.result-head{display:flex;justify-content:space-between;align-items:end;gap:20px;margin-bottom:14px}
.result-head h2{font-size:28px;letter-spacing:-.04em;margin:0}.result-head p{color:#83959b;margin:5px 0 0;font-size:13px}
.result-img{background:#071218;border-radius:20px;padding:12px;border:1px solid var(--line)}
.result-img img{width:100%;display:block;border-radius:12px;max-height:720px;object-fit:contain}
.share-note{color:#7f9298;font-size:11px;line-height:1.45;margin-top:10px}
.status{display:none;margin-top:12px;padding:12px;border-radius:11px;background:#10251c;color:var(--lime);font-size:12px;font-weight:900}.status.show{display:block}
.footer{margin-top:42px;border-top:1px solid var(--line);padding-top:16px;display:flex;justify-content:space-between;color:#64777e;font-size:10px;letter-spacing:.08em}
/* =========================================================
   MOBILE-FIRST EXPERIENCE
   Designed for 320px–820px screens, especially iPhone/Android.
   ========================================================= */

@media (max-width:820px){
  html,body{width:100%;overflow-x:hidden}
  body{-webkit-tap-highlight-color:transparent}
  .wrap{
    width:100%;
    max-width:none;
    padding:12px 12px calc(34px + env(safe-area-inset-bottom));
  }

  .nav{
    height:46px;
    padding:0 3px;
  }
  .logo{font-size:20px}
  .date{display:none}

  .hero{
    grid-template-columns:1fr;
    gap:12px;
    padding:24px 0 12px;
  }
  .eyebrow{
    font-size:9px;
    letter-spacing:.16em;
  }
  h1{
    font-size:clamp(47px,15vw,66px);
    line-height:.84;
    margin:10px 0 17px;
  }
  .hero-copy{
    font-size:14px;
    line-height:1.5;
    max-width:none;
  }

  /* Mobile hero artwork is smaller so the upload action arrives quickly. */
  .visual{
    min-height:300px;
    margin:0 auto;
    width:100%;
  }
  .visual-card{
    width:min(310px,84vw);
    border-radius:18px;
  }
  .visual-card .circle{
    border-width:6px;
  }
  .ribbon{
    height:50px;
    box-shadow:7px 7px 0 var(--orange),-8px -6px 0 var(--pink);
  }
  .ribbon span{
    font-size:10px;
    letter-spacing:.10em;
  }
  .vline{font-size:7px}

  .tools{
    grid-template-columns:1fr;
    gap:7px;
    margin-top:4px;
  }
  .tool{
    display:flex;
    align-items:center;
    gap:11px;
    min-height:54px;
    padding:10px 12px;
    border-radius:14px;
  }
  .tool strong{
    min-width:112px;
    margin:0;
    font-size:10px;
  }
  .tool small{
    font-size:11px;
    line-height:1.25;
  }

  .generator{
    margin-top:12px;
    padding:14px;
    border-radius:20px;
  }
  .step-title{
    font-size:12px;
    margin-bottom:12px;
  }

  /* Large thumb-friendly upload zone. */
  .upload{
    min-height:245px;
    border-radius:18px;
    padding:24px 15px;
    touch-action:manipulation;
  }
  .upload-icon{font-size:40px}
  .upload strong{font-size:17px}
  .upload small{
    display:block;
    font-size:10px;
    line-height:1.4;
    margin-top:5px;
  }

  .photo-preview{
    width:min(330px,100%);
    margin:14px auto 0;
  }
  .photo-preview img{
    border-radius:16px;
  }
  .change{
    min-height:38px;
    padding:9px 11px;
    border-radius:10px;
  }

  .details{
    grid-template-columns:1fr;
    gap:0;
  }
  .field,.field.full{
    grid-column:auto;
    margin-bottom:13px;
  }
  label{
    font-size:9px;
    margin-bottom:6px;
  }
  input,select{
    min-height:50px;
    font-size:16px; /* prevents iOS Safari auto-zoom */
    border-radius:12px;
  }

  .check{
    align-items:flex-start;
    gap:9px;
    font-size:12px;
    line-height:1.4;
    padding:3px 0 7px;
  }
  .check input{
    flex:0 0 18px;
    width:18px;
    height:18px;
    margin-top:1px;
  }

  /* Sticky action bar: easier to hit with one hand. */
  .mobile-generate-bar{
    position:sticky;
    bottom:0;
    z-index:20;
    margin:12px -14px -14px;
    padding:10px 14px calc(10px + env(safe-area-inset-bottom));
    background:rgba(7,18,24,.94);
    border-top:1px solid #29414b;
    backdrop-filter:blur(12px);
  }

  .btn{
    min-height:52px;
    border-radius:13px;
    font-size:13px;
    touch-action:manipulation;
  }

  .row{
    grid-template-columns:1fr;
    gap:9px;
  }

  .result-head{
    display:block;
    margin-bottom:10px;
  }
  .result-head h2{font-size:23px}
  .result-head p{
    font-size:12px;
    line-height:1.4;
  }
  .result-img{
    padding:7px;
    border-radius:16px;
  }
  .result-img img{
    max-height:none;
    width:100%;
    border-radius:10px;
  }
  .share-note{
    font-size:10px;
  }

  .footer{
    margin-top:28px;
    padding-bottom:env(safe-area-inset-bottom);
    font-size:8px;
  }
}

/* Extra-small phones such as 320px devices. */
@media (max-width:380px){
  .wrap{padding-left:9px;padding-right:9px}
  h1{font-size:48px}
  .visual{min-height:270px}
  .visual-card{width:270px}
  .generator{padding:12px}
  .tool strong{min-width:100px}
}

/* Desktop should never inherit the mobile sticky action. */
@media (min-width:821px){
  .mobile-generate-bar{display:contents}
}
</style>
</head>
<body>
<div class="wrap">
  <nav class="nav">
    <div class="logo">HH <i>GOA</i> <b>2026</b></div>
    <div class="date">28—31 OCT 2026 · GOA, INDIA</div>
  </nav>

  <section class="hero">
    <div>
      <div class="eyebrow">BUILDER ID / #FRAMEINGOA</div>
      <h1>YOUR BUILD.<br>YOUR <em>ID.</em></h1>
      <p class="hero-copy">Drop a photo. Add your stack. Get a personalized HH Goa 2026 Builder ID in seconds — designed to be shared, not printed.</p>
    </div>
    <div class="visual" aria-hidden="true">
      <div class="visual-card">
        <div class="shapes">
          <span class="s1"></span><span class="s2"></span><span class="s3"></span>
          <span class="s4"></span><span class="s5"></span>
        </div>
        <div class="circle"></div>
        <div class="ribbon"><span>SIGNAL ENGINEER</span></div>
        <div class="vline">LESS NOISE. MORE SIGNAL.</div>
        <div class="zig z1">≋</div><div class="zig z2">≋</div>
      </div>
    </div>
  </section>

  <div class="tools">
    <div class="tool"><strong>⚡ INSTANT</strong><small>Generate your finished ID in seconds.</small></div>
    <div class="tool"><strong>✦ PERSONALIZED</strong><small>Your photo, name, stack and builder title.</small></div>
    <div class="tool"><strong>↗ SHARE</strong><small>Download or share to X with #FrameInGoa.</small></div>
  </div>

  <section class="generator" id="generator">
    <div id="step1" class="step active">
      <div class="step-title">1. UPLOAD YOUR PHOTO</div>
      <label class="upload" id="drop">
        <input id="photo" class="file" type="file" accept="image/*,.heic,.heif">
        <div>
          <div class="upload-icon">⇧</div>
          <strong>Drag & drop your photo here</strong>
          <small>or tap to browse · JPG, PNG, WEBP, HEIC · max 12 MB</small>
        </div>
      </label>
      <div class="photo-preview" id="photoPreview"></div>
      <button class="btn lime full" id="continueBtn" style="margin-top:14px;display:none">CONTINUE →</button>
    </div>

    <div id="step2" class="step">
      <button class="back" id="backBtn">← Change photo</button>
      <div class="step-title">2. YOUR BUILDER DETAILS</div>
      <div class="details">
        <div class="field">
          <label>Full name</label>
          <input id="name" maxlength="38" placeholder="e.g. Pranav Nanda">
        </div>
        <div class="field">
          <label>Stack / role</label>
          <input id="stack" maxlength="48" placeholder="e.g. Aerospace Engineer">
        </div>
        <div class="field">
          <label>Builder mode</label>
          <select id="vibe">
            <option>Shipper</option><option>Hacker</option><option>Explorer</option>
            <option>Designer</option><option>Problem Solver</option><option>Wildcard</option>
          </select>
        </div>
        <div class="field">
          <label>Builder title</label>
          <input id="title" maxlength="34" placeholder="Auto-generated">
        </div>
      </div>
      <label class="check">
        <input id="surprise" type="checkbox" checked>
        Surprise me — automatically generate my builder title
      </label>
      <div class="mobile-generate-bar"><button class="btn lime full" id="generate">✦ GENERATE MY BUILDER ID</button></div>
      <div class="status" id="status"></div>
    </div>

    <div id="result" class="result">
      <div class="result-head">
        <div><h2>Here’s your Builder ID. 🎉</h2><p>Ready for X, profile pics, and #FrameInGoa.</p></div>
      </div>
      <div class="result-img"><img id="resultImage" alt="Generated HH Goa 2026 Builder ID"></div>
      <div class="row" style="margin-top:12px">
        <a class="btn lime" id="download">↓ DOWNLOAD</a>
        <a class="btn dark" id="share" target="_blank" rel="noopener">𝕏 SHARE TO X</a>
      </div>
      <div class="share-note">Tip: on your phone, use your browser menu → “Add to Home Screen” for an app-like shortcut. The share link uses the generated image as its Open Graph / X preview.</div>
    </div>
  </section>

  <footer class="footer"><span>LESS NOISE. MORE SIGNAL.</span><span>HH GOA · 2026</span></footer>
</div>

<script>
const photoInput=document.getElementById('photo');
const drop=document.getElementById('drop');
const preview=document.getElementById('photoPreview');
const continueBtn=document.getElementById('continueBtn');
const step1=document.getElementById('step1');
const step2=document.getElementById('step2');
const result=document.getElementById('result');
const title=document.getElementById('title');
const surprise=document.getElementById('surprise');

function showPhoto(file){
  if(!file)return;
  const img=document.createElement('img');
  img.src=URL.createObjectURL(file); img.alt='Selected photo';
  preview.innerHTML='';
  preview.appendChild(img);
  const b=document.createElement('button');
  b.className='change'; b.textContent='CHANGE PHOTO';
  b.type='button'; b.onclick=()=>photoInput.click();
  preview.appendChild(b);
  preview.classList.add('show');
  continueBtn.style.display='flex';
}
photoInput.addEventListener('change',()=>showPhoto(photoInput.files[0]));
['dragenter','dragover'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add('drag')}));
['dragleave','drop'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove('drag')}));
drop.addEventListener('drop',ev=>{
  const f=ev.dataTransfer.files[0]; if(!f)return;
  const dt=new DataTransfer(); dt.items.add(f); photoInput.files=dt.files; showPhoto(f);
});
continueBtn.onclick=()=>{step1.classList.remove('active');step2.classList.add('active');document.getElementById('name').focus()};
document.getElementById('backBtn').onclick=()=>{step2.classList.remove('active');step1.classList.add('active')};

function autoTitle(stack,vibe){
  const s=(stack||'').toLowerCase();
  const rules=[
    [['python','ai','ml','machine learning','data','analytics'],'SIGNAL ENGINEER'],
    [['aerospace','aviation','aircraft','drone','rocket'],'FLIGHT BUILDER'],
    [['design','ui','ux','creative'],'SYSTEM STYLIST'],
    [['product','pm','founder','startup'],'SHIP ARCHITECT'],
    [['web3','crypto','blockchain','solidity'],'PROTOCOL BUILDER'],
    [['backend','api','server','cloud','devops'],'INFRA BUILDER'],
    [['frontend','react','javascript','typescript','web'],'INTERFACE BUILDER'],
    [['marketing','growth','community'],'ATTENTION ENGINEER'],
    [['robot','hardware','embedded','iot','electronics'],'HARDWARE HACKER']
  ];
  for(const [words,t] of rules) if(words.some(w=>s.includes(w))) return t;
  return {
    'Shipper':'VELOCITY BUILDER','Hacker':'EDGE BREAKER','Explorer':'SIGNAL SEEKER',
    'Designer':'SYSTEM STYLIST','Problem Solver':'SOLUTION ENGINEER','Wildcard':'CHAOS BUILDER'
  }[vibe] || 'BUILDER';
}
function updateTitle(){ if(surprise.checked) title.value=autoTitle(document.getElementById('stack').value,document.getElementById('vibe').value); }
document.getElementById('stack').addEventListener('input',updateTitle);
document.getElementById('vibe').addEventListener('change',updateTitle);
surprise.addEventListener('change',()=>{title.disabled=surprise.checked;updateTitle()});
title.disabled=true; updateTitle();

document.getElementById('generate').onclick=async()=>{
  const file=photoInput.files[0], name=document.getElementById('name').value.trim(), stack=document.getElementById('stack').value.trim();
  if(!file||!name||!stack){document.getElementById('status').textContent='Add your photo, name and stack / role.';document.getElementById('status').classList.add('show');return}
  const st=document.getElementById('status'); st.classList.add('show'); st.style.color='var(--lime)'; st.textContent='BUILDING YOUR ID…';
  const fd=new FormData(); fd.append('photo',file); fd.append('name',name); fd.append('stack',stack); fd.append('vibe',document.getElementById('vibe').value); fd.append('title',title.value.trim());
  try{
    const r=await fetch('/api/generate',{method:'POST',body:fd}); const data=await r.json();
    if(!r.ok) throw new Error(data.error||'Generation failed');
    document.getElementById('resultImage').src=data.image_url;
    document.getElementById('download').href=data.download_url;
    document.getElementById('download').download='HH_Goa_2026_FrameInGoa.png';
    document.getElementById('share').href=data.x_url;
    step2.classList.remove('active'); result.classList.add('show');
    result.scrollIntoView({behavior:'smooth',block:'start'});
    st.textContent='READY — your HH Goa Builder ID is live.';
  }catch(e){st.textContent=e.message;st.style.color='#ff8b73'}
};
</script>
</body>
</html>
"""

SHARE_HTML = r"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>HH Goa 2026 — {{title}}</title>
<meta property="og:type" content="website">
<meta property="og:title" content="HH Goa 2026 — {{title}}">
<meta property="og:description" content="Generated with #FrameInGoa">
<meta property="og:image" content="{{image_url}}">
<meta property="og:image:width" content="1080">
<meta property="og:image:height" content="1350">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="HH Goa 2026 — {{title}}">
<meta name="twitter:description" content="Generated with #FrameInGoa">
<meta name="twitter:image" content="{{image_url}}">
<style>
body{margin:0;background:#071218;color:#f8f5eb;font-family:system-ui,sans-serif;text-align:center}
main{max-width:680px;margin:auto;padding:20px}
img{width:100%;display:block;border-radius:18px}
a{display:inline-block;margin-top:14px;padding:14px 20px;border-radius:12px;background:#cdef23;color:#071218;text-decoration:none;font-weight:900}
</style>
</head>
<body><main><img src="{{image_url}}" alt="HH Goa 2026 Builder ID"><a href="/">MAKE YOUR BUILDER ID</a></main></body>
</html>
"""


# ============================================================
# IMAGE GENERATION
# ============================================================

def get_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def fit_font(draw, text, max_width, start, minimum=16):
    size=start
    while size >= minimum:
        f=get_font(size, True)
        if draw.textbbox((0,0), text, font=f)[2] <= max_width:
            return f
        size-=2
    return get_font(minimum, True)


def open_image(storage):
    try:
        raw=storage.read()
        if not raw: raise ValueError("Empty image.")
        im=Image.open(io.BytesIO(raw))
        im=ImageOps.exif_transpose(im)
        im.load()
        return im.convert("RGB")
    except Exception as exc:
        raise ValueError("Unsupported or damaged image. Use JPG, PNG, WEBP or HEIC.") from exc


def smart_crop(image, size=1080):
    image=image.convert("RGB")
    w,h=image.size
    if w==h:
        return image.resize((size,size),Image.Resampling.LANCZOS)
    crop=min(w,h)
    if h>w:
        # Portrait: bias crop upward for faces.
        left=0
        top=int((h-crop)*0.28)
    else:
        # Landscape: centered crop.
        left=int((w-crop)*0.5)
        top=int((h-crop)*0.5)
    left=max(0,min(left,w-crop)); top=max(0,min(top,h-crop))
    return image.crop((left,top,left+crop,top+crop)).resize((size,size),Image.Resampling.LANCZOS)


def circle_photo(photo, center, diameter):
    photo=ImageOps.fit(photo,(diameter,diameter),Image.Resampling.LANCZOS)
    mask=Image.new("L",(diameter,diameter),0)
    d=ImageDraw.Draw(mask); d.ellipse((0,0,diameter-1,diameter-1),fill=255)
    out=Image.new("RGBA",(diameter,diameter),(0,0,0,0))
    out.paste(photo,(0,0),mask)
    return out


def line(d, coords, fill, width=5):
    d.line(coords,fill=fill,width=width)


def draw_geometric_frame(photo,name,stack,vibe,title):
    W,H=1080,1350
    canvas=Image.new("RGBA",(W,H),CREAM)
    d=ImageDraw.Draw(canvas)

    # Soft paper-like base.
    d.rectangle((0,0,W,H),fill=CREAM)

    # Decorative diagonal bands — the main visual language.
    bands=[
        (780,80,1060,155,PINK if False else MAGENTA,-8),
        (820,145,1090,180,ORANGE,-8),
        (755,205,1060,235,CYAN,-48),
        (0,620,210,650,CYAN,-48),
        (55,710,245,740,ORANGE,-48),
        (110,760,300,790,MAGENTA,-48),
        (710,70,925,88,BLUE,-48),
    ]
    for x1,y1,x2,y2,color,ang in bands:
        # Draw rotated rectangle on transparent layer.
        bw=abs(x2-x1)+50; bh=max(14,abs(y2-y1)+30)
        layer=Image.new("RGBA",(bw,bh),(0,0,0,0))
        ld=ImageDraw.Draw(layer)
        ld.rectangle((0,0,bw,bh),fill=color)
        layer=layer.rotate(ang,resample=Image.Resampling.BICUBIC,expand=True)
        canvas.alpha_composite(layer,(x1,y1))

    # Fine cyan/orange line accents.
    line(d,(82,0,28,120),ORANGE,4)
    line(d,(955,0,850,130),MAGENTA,5)
    line(d,(1010,210,1078,142),ORANGE,4)
    line(d,(0,720,110,610),ORANGE,4)

    # Tiny visual motifs.
    for x,y in [(90,95),(990,1040),(85,1050)]:
        d.ellipse((x,y,x+26,y+26),outline=CYAN,width=4)
        d.ellipse((x+5,y-5,x+25,y+20),fill=ORANGE)
    for x,y in [(76,180),(945,335),(930,1140)]:
        f=get_font(30,True); d.text((x,y),"≋",font=f,fill=CYAN)
    for x,y in [(60,470),(930,220),(80,1180)]:
        d.text((x,y),"⌃",font=get_font(31,True),fill=MAGENTA)

    # Circular photo assembly.
    cx,cy=540,515
    r=305

    # Orange / blue offset rings.
    d.ellipse((cx-r-22,cy-r-8,cx+r-22,cy+r-8),outline=ORANGE,width=5)
    d.ellipse((cx-r+20,cy-r+16,cx+r+20,cy+r+16),outline=CYAN,width=5)
    d.ellipse((cx-r-10,cy-r-10,cx+r+10,cy+r+10),outline=NAVY,width=13)
    d.ellipse((cx-r+10,cy-r+10,cx+r-10,cy+r-10),outline=WHITE,width=5)

    # Photo.
    p=circle_photo(smart_crop(photo,650),(cx,cy),580)
    canvas.alpha_composite(p,(cx-290,cy-290))

    # Reassert clean outer circle.
    d=ImageDraw.Draw(canvas)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=NAVY,width=11)
    d.ellipse((cx-r+14,cy-r+14,cx+r-14,cy+r-14),outline=WHITE,width=3)

    # Ribbon shadow / offsets.
    ribbon_y=735
    d.polygon([(170,ribbon_y+38),(285,ribbon_y-2),(910,ribbon_y-2),(820,ribbon_y+78),(105,ribbon_y+78)],fill=ORANGE)
    d.polygon([(205,ribbon_y+16),(300,ribbon_y-20),(930,ribbon_y-20),(835,ribbon_y+52),(160,ribbon_y+52)],fill=BLUE)
    d.polygon([(225,ribbon_y+8),(310,ribbon_y-27),(900,ribbon_y-27),(820,ribbon_y+42),(180,ribbon_y+42)],fill=CYAN)

    tf=fit_font(d,title,700,31,18)
    tb=d.textbbox((0,0),title,font=tf)
    tw=tb[2]-tb[0]
    d.text(((W-tw)//2,ribbon_y-15),title,font=tf,fill=WHITE)

    # Name / identity hierarchy.
    nf=fit_font(d,name.upper(),920,65,28)
    nb=d.textbbox((0,0),name.upper(),font=nf)
    d.text(((W-(nb[2]-nb[0]))//2,835),name.upper(),font=nf,fill=NAVY)

    sf=fit_font(d,stack.upper(),850,28,16)
    sb=d.textbbox((0,0),stack.upper(),font=sf)
    d.text(((W-(sb[2]-sb[0]))//2,920),stack.upper(),font=sf,fill=MAGENTA)

    # Builder mode pill.
    vf=get_font(18,True)
    vt=f"BUILDER MODE : {vibe.upper()}"
    vb=d.textbbox((0,0),vt,font=vf); vw=vb[2]-vb[0]+46
    d.rounded_rectangle(((W-vw)//2,970,(W+vw)//2,1018),radius=20,outline=CYAN,width=3)
    d.text(((W-(vb[2]-vb[0]))//2,982),vt,font=vf,fill=BLUE)

    # Brand footer.
    d.text((65,1105),"HH",font=get_font(43,True),fill=NAVY)
    d.text((120,1116),"GOA",font=get_font(27,True),fill=LIME)
    d.text((185,1117),"2026",font=get_font(27,True),fill=MAGENTA)
    d.text((755,1118),"#FRAMEINGOA",font=get_font(20,True),fill=BLUE)
    d.text((65,1175),"LESS NOISE. MORE SIGNAL.",font=get_font(16,True),fill=NAVY)
    d.text((855,1175),"28—31 OCT",font=get_font(16,True),fill=NAVY)

    # Technical micro-grid / registration marks.
    for i in range(5):
        d.ellipse((925+i*18,1080,932+i*18,1087),fill=ORANGE)
        d.ellipse((925+i*18,1095,932+i*18,1102),fill=ORANGE)
        d.ellipse((925+i*18,1110,932+i*18,1117),fill=ORANGE)

    # Outer border.
    d.rounded_rectangle((28,28,W-28,H-28),radius=25,outline=NAVY,width=6)
    d.rounded_rectangle((45,45,W-45,H-45),radius=20,outline=ORANGE,width=2)

    return canvas.convert("RGB")


# ============================================================
# STORAGE / X SHARE
# ============================================================

def save_image(image,title):
    token=uuid.uuid4().hex
    image.save(GENERATED/f"{token}.png","PNG",optimize=True)
    (GENERATED/f"{token}.json").write_text(json.dumps({"title":title}),encoding="utf-8")
    return token


def public_url(endpoint,**values):
    if PUBLIC_BASE_URL:
        return PUBLIC_BASE_URL + url_for(endpoint,**values)
    return url_for(endpoint,_external=True,**values)


def payload(token,title):
    share=public_url("share",token=token)
    image=public_url("image",token=token)
    download=public_url("download",token=token)
    caption=f"Goa, I'm in. 🌴⚡ {title} #FrameInGoa"
    x="https://x.com/intent/post?text="+quote(caption)+"&url="+quote(share,safe="")
    return {"image_url":image,"download_url":download,"share_url":share,"x_url":x}


def get_path(token):
    if not re.fullmatch(r"[a-f0-9]{32}",token or ""): abort(404)
    p=GENERATED/f"{token}.png"
    if not p.exists(): abort(404)
    return p


# ============================================================
# ROUTES
# ============================================================

@app.get("/")
def home():
    return render_template_string(HOME_HTML)


@app.post("/api/generate")
def generate():
    if "photo" not in request.files:
        return jsonify(error="Photo missing."),400

    name=request.form.get("name","").strip()
    stack=request.form.get("stack","").strip()
    vibe=request.form.get("vibe","Shipper").strip()
    title=request.form.get("title","").strip() or VIBE_TITLES.get(vibe,"BUILDER")

    if not name or not stack:
        return jsonify(error="Name and stack / role are required."),400

    try:
        photo=open_image(request.files["photo"])
        image=draw_geometric_frame(photo,name,stack,vibe,title)
        token=save_image(image,f"{name} · {title}")
        return jsonify(payload(token,f"{name} · {title}"))
    except ValueError as exc:
        return jsonify(error=str(exc)),400
    except Exception as exc:
        return jsonify(error="Could not generate the graphic. Try another photo."),500


@app.get("/share/<token>")
def share(token):
    get_path(token)
    meta=GENERATED/f"{token}.json"
    title="HH Goa 2026 Builder ID"
    if meta.exists():
        try:
            title=json.loads(meta.read_text(encoding="utf-8")).get("title",title)
        except Exception:
            pass
    return render_template_string(
        SHARE_HTML,
        title=title,
        image_url=public_url("image",token=token)
    )


@app.get("/image/<token>")
def image(token):
    return send_file(get_path(token),mimetype="image/png",max_age=86400)


@app.get("/download/<token>")
def download(token):
    return send_file(
        get_path(token),
        mimetype="image/png",
        as_attachment=True,
        download_name="HH_Goa_2026_FrameInGoa.png"
    )


@app.get("/health")
def health():
    return jsonify(status="ok",service="HH Goa 2026 Builder ID Generator")


if __name__=="__main__":
    port=int(os.getenv("PORT","5000"))
    app.run(host="0.0.0.0",port=port,debug=False)
