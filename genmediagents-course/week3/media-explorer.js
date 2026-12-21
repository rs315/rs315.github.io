(async function(){
const host=document.createElement('div');
host.id='media-explorer';

const heading=[...document.querySelectorAll('h2,h3')]
.find(e=>e.textContent.includes('AI Judge — Detailed review'));

if(heading){
 heading.before(host);
}else{
 (document.querySelector('main')||document.body).append(host);
}

const root=host.attachShadow({mode:'open'});

root.innerHTML=`
<style>
*{box-sizing:border-box}
:host{
 display:block;
 margin:50px 0;
 color:#edf5ff;
 font:15px/1.6 system-ui,sans-serif;
 scroll-margin-top:24px;
}
h2{font-size:30px;letter-spacing:-.8px;margin:8px 0}
p{color:#a7bdd5;margin:8px 0 20px}
.label{
 color:#43e3b0;
 font-size:11px;
 font-weight:800;
 letter-spacing:2.5px;
}
.stats{
 display:grid;
 grid-template-columns:repeat(4,1fr);
 gap:12px;
 margin:24px 0;
}
.stat{
 background:#111d30;
 border:1px solid #293b54;
 padding:19px;
 border-radius:14px;
}
.stat b{display:block;font-size:30px;color:#43e3b0}
.stat span{font-size:13px;color:#afc3db}
.stat:nth-child(1) b{color:#76bbff}
.stat:nth-child(3) b{color:#ffd58b}
.toolbar{
 display:flex;gap:8px;flex-wrap:wrap;
 margin:15px 0;
}
button,input,select{
 font:inherit;
 font-size:14px;
 color:#eaf3ff;
 background:#15243a;
 border:1px solid #30445e;
 border-radius:9px;
 padding:10px 15px;
}
button,select{cursor:pointer}
button:hover{border-color:#43e3b0}
button:disabled{opacity:.35;cursor:default}
button.active{
 background:#43e3b0;
 color:#082b23;
 border-color:#43e3b0;
 font-weight:700;
}
input{flex:1;min-width:180px}
input::placeholder{color:#9eb3cc}
input:focus-visible,button:focus-visible{
 outline:2px solid #43e3b0;
}
#status{color:#a7bdd5;font-size:13px;margin:14px 0}
.grid{
 display:grid;
 grid-template-columns:repeat(6,minmax(0,1fr));
 gap:13px;
}
.card{
 padding:0;
 overflow:hidden;
 background:#111d30;
 border-radius:13px;
 text-align:left;
 transition:.2s;
 display:flex;
 flex-direction:column;
}
.card:hover{
 transform:translateY(-4px);
 box-shadow:0 12px 32px #0005;
}
.pic{position:relative;width:100%;overflow:hidden}
.pic img{
 width:100%;
 display:block;
 aspect-ratio:1;
 object-fit:cover;
 transition:transform .3s;
}
.card:hover img{transform:scale(1.05)}
.tag{
 position:absolute;
 top:8px;
 left:8px;
 background:#071222e8;
 border:1px solid #ffffff30;
 border-radius:6px;
 font-size:10px;
 padding:4px 7px;
 font-weight:700;
}
.vid{color:#ffdc91}
.pass{color:#43e3b0}
.retry{color:#ff9588}
.info{padding:12px;width:100%}
.name{font-weight:700;font-size:15px}
.gift{
 color:#a6bad2;
 white-space:nowrap;
 overflow:hidden;
 text-overflow:ellipsis;
 font-size:12px;
 margin:4px 0 10px;
}
.meta{
 display:flex;
 justify-content:space-between;
 gap:4px;
 color:#78baff;
 font-size:11px;
}
.pages{
 display:flex;
 align-items:center;
 justify-content:center;
 flex-wrap:wrap;
 gap:6px;
 margin:25px 0;
}
.pages button{padding:8px 13px}
.viewer{
 background:#111d30;
 border:1px solid #30445e;
 border-radius:18px;
 padding:20px;
 margin:20px 0;
 display:grid;
 grid-template-columns:1.15fr 1fr;
 gap:24px;
 align-items:center;
 scroll-margin-top:20px;
}
.viewer img,.viewer video{
 display:block;
 width:100%;
 max-height:520px;
 object-fit:contain;
 border-radius:12px;
 background:#070d17;
}
.viewer img{cursor:zoom-in}
.viewer h3{font-size:29px;margin:10px 0}
.viewer audio{width:100%;margin:12px 0}
blockquote{
 margin:18px 0;
 padding:15px;
 background:#0a1424;
 border-left:3px solid #43e3b0;
 border-radius:0 10px 10px 0;
 font-size:17px;
}
#verdict{font-weight:750;margin:12px 0}
a{color:#78baff;text-decoration:none}
a:hover{text-decoration:underline}
.links{display:flex;gap:20px;flex-wrap:wrap;margin:20px 0}
[hidden]{display:none!important}
@media(max-width:1050px){
 .grid{grid-template-columns:repeat(4,minmax(0,1fr))}
}
@media(max-width:700px){
 .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
 .stats{grid-template-columns:repeat(2,1fr)}
 .viewer{grid-template-columns:1fr;padding:12px}
 .stat{padding:14px}
 .stat b{font-size:26px}
 button{padding:9px 11px}
}
</style>

<div class="label">EXTENDED EXPERIMENT · INTERACTIVE COLLECTION</div>
<h2>Christmas Media Explorer</h2>

<p>
Browse the complete collection of personalized Christmas gifts.
The original experiment produced 25 illustrations. A separate
follow-up generated the remaining 175 with revised prompts.
</p>

<div class="stats">
<div class="stat"><b>200</b><span>Illustrations · Sana</span></div>
<div class="stat"><b>200</b><span>Voice greetings · Kokoro</span></div>
<div class="stat"><b>20</b><span>AI videos · Wan</span></div>
<div class="stat"><b>23.4 min</b><span>Personalized speech</span></div>
</div>

<div class="toolbar" id="filters">
<button data-filter="all" class="active">All 200</button>
<button data-filter="video">▶ Videos 20</button>
<button data-filter="reviewed">AI Reviewed 10</button>
<button data-filter="pass">PASS 1</button>
<button data-filter="retry">RETRY 9</button>
<button data-filter="new">New batch 175</button>
</div>

<div class="toolbar">
<input id="search" placeholder="Search by name, gift or order ID…">
<select id="sort" aria-label="Sort collection">
<option value="id">Order ID</option>
<option value="name">Name A–Z</option>
<option value="video">Videos first</option>
<option value="duration">Longest greeting</option>
</select>
<button id="random">✦ Surprise me</button>
</div>

<div id="viewer" class="viewer" hidden>
<div>
<img id="large" alt="">
<video id="video" controls playsinline loop hidden></video>
</div>
<div>
<div class="label" id="order"></div>
<h3 id="person"></h3>
<p id="wish"></p>
<div id="verdict"></div>
<blockquote id="greeting"></blockquote>
<audio id="audio" controls preload="metadata"></audio>
<div class="toolbar">
<button id="picture">Image</button>
<button id="movie">▶ Video</button>
<button id="combined">▶ Video + voice</button>
<button id="fullscreen">⛶ Fullscreen</button>
</div>
<div class="toolbar">
<button id="previous">← Previous</button>
<button id="next">Next →</button>
<button id="close">Close ✕</button>
</div>
</div>
</div>

<div id="status">Loading 200 greetings…</div>
<div class="grid" id="grid"></div>
<div class="pages" id="pages"></div>

<div class="links">
<a href="gallery/">Open standalone gallery ↗</a>
<a href="https://github.com/rs315/rs315.github.io/tree/main/genmediagents-course/week3/gallery/code">Generation source code ↗</a>
</div>

<p style="font-size:13px">
Only the first ten illustrations received AI judge verdicts.
The remaining illustrations are included as unreviewed
experimental outputs.
</p>
`;

const $=id=>root.getElementById(id);
let data=[],list=[],page=0,current=0,filter='all';
const size=24;
const audio=$('audio'),video=$('video');

function number(x){
 return Number(x.id.slice(1));
}

function verdict(x){
 const n=number(x);
 return n===7?'PASS':n<=10?'RETRY':'UNREVIEWED';
}

function stop(){
 audio.pause();
 video.pause();
}

function closeViewer(){
 stop();
 $('viewer').hidden=true;
}

function render(){
 closeViewer();
 const q=$('search').value.toLowerCase().trim();

 list=data.filter(x=>{
 const n=number(x);
 if(filter==='video'&&!x.video)return false;
 if(filter==='reviewed'&&n>10)return false;
 if(filter==='pass'&&verdict(x)!=='PASS')return false;
 if(filter==='retry'&&verdict(x)!=='RETRY')return false;
 if(filter==='new'&&n<=25)return false;
 return [x.id,x.name,x.gift].join(' ').toLowerCase().includes(q);
 });

 const sort=$('sort').value;
 if(sort==='name')list.sort((a,b)=>a.name.localeCompare(b.name));
 if(sort==='video')list.sort((a,b)=>Number(b.video)-Number(a.video));
 if(sort==='duration')list.sort((a,b)=>b.seconds-a.seconds);

 const total=Math.ceil(list.length/size);
 page=Math.max(0,Math.min(page,total-1));
 const start=page*size;
 const end=Math.min(start+size,list.length);

 $('status').textContent=list.length?
 `Showing ${start+1}–${end} of ${list.length} · Page ${page+1} of ${total}`:
 'No matching greetings. Try another search.';

 $('random').disabled=!list.length;
 $('grid').replaceChildren();

 list.slice(start,end).forEach((x,i)=>{
 const b=document.createElement('button');
 b.className='card';

 b.innerHTML=`
 <div class="pic">
 <img loading="lazy" decoding="async">
 <span class="tag"></span>
 </div>
 <div class="info">
 <div class="name"></div>
 <div class="gift"></div>
 <div class="meta"><span></span><span></span></div>
 </div>`;

 const img=b.querySelector('img');
 img.src=`gallery/media/${x.id}/thumb.webp`;
 img.alt=x.name+' Christmas illustration';

 const tag=b.querySelector('.tag');

 if(x.video){
 tag.textContent='▶ VIDEO';
 tag.classList.add('vid');
 }else if(number(x)<=10){
 tag.textContent=verdict(x);
 tag.classList.add(verdict(x).toLowerCase());
 }else{
 tag.textContent='♫ AUDIO';
 tag.style.color='#92c9ff';
 }

 b.querySelector('.name').textContent=x.name;
 b.querySelector('.gift').textContent=x.gift;
 b.querySelector('.gift').title=x.gift;
 b.querySelector('.meta span').textContent=x.id.toUpperCase();
 b.querySelector('.meta span:last-child').textContent='♫ '+x.seconds+'s';

 b.onclick=()=>openCard(start+i);
 $('grid').append(b);
 });

 $('pages').replaceChildren();

 function addPage(text,n,active=false,disabled=false){
 const b=document.createElement('button');
 b.textContent=text;
 b.disabled=disabled;
 if(active)b.className='active';
 b.onclick=()=>{
 page=n;
 render();
 host.scrollIntoView({behavior:'smooth'});
 };
 $('pages').append(b);
 }

 if(total>1){
 addPage('←',page-1,false,page===0);
 for(let i=0;i<total;i++)addPage(i+1,i,i===page);
 addPage('→',page+1,false,page===total-1);
 }
}

function showImage(){
 video.pause();
 video.hidden=true;
 $('large').hidden=false;
}

function openCard(i){
 if(!list.length)return;
 stop();
 current=(i+list.length)%list.length;

 const x=list[current];
 const dir=`gallery/media/${x.id}/`;

 $('viewer').hidden=false;
 $('order').textContent=`ORDER ${x.id.toUpperCase()} · ${current+1} / ${list.length}`;
 $('person').textContent=x.name;
 $('wish').textContent=x.gift;
 $('greeting').textContent=x.greeting;
 $('large').src=dir+'illustration.png';
 $('large').alt=x.name+' Christmas illustration';

 const v=verdict(x);
 $('verdict').textContent=v==='UNREVIEWED'?
 'AI judge · Not reviewed':'AI judge · '+v;

 $('verdict').style.color=v==='PASS'?'#43e3b0':
 v==='RETRY'?'#ff9588':'#a7bdd5';

 audio.src=dir+'greeting.wav';

 video.removeAttribute('src');
 video.load();

 $('movie').hidden=!x.video;
 $('combined').hidden=!x.video;

 if(x.video)video.src=dir+'clip.mp4';

 showImage();

 $('viewer').scrollIntoView({
 behavior:'smooth',block:'nearest'
 });
}

function playMovie(combined){
 const x=list[current];
 if(!x||!x.video)return;
 stop();
 $('large').hidden=true;
 video.hidden=false;
 video.muted=true;
 video.currentTime=0;
 video.play().catch(()=>{});
 if(combined){
 audio.currentTime=0;
 audio.play().catch(()=>{});
 }
}

$('filters').querySelectorAll('button').forEach(b=>{
 b.onclick=()=>{
 filter=b.dataset.filter;
 page=0;
 $('filters').querySelectorAll('button')
 .forEach(x=>x.classList.toggle('active',x===b));
 render();
 };
});

$('search').oninput=()=>{page=0;render()};
$('sort').onchange=()=>{page=0;render()};
$('random').onclick=()=>openCard(Math.floor(Math.random()*list.length));
$('previous').onclick=()=>openCard(current-1);
$('next').onclick=()=>openCard(current+1);
$('close').onclick=closeViewer;
$('picture').onclick=showImage;
$('movie').onclick=()=>playMovie(false);
$('combined').onclick=()=>playMovie(true);

$('fullscreen').onclick=async()=>{
 const el=video.hidden?$('large'):video;
 if(el.requestFullscreen){
 try{await el.requestFullscreen()}catch{}
 }else{
 window.open(el.src,'_blank','noopener');
 }
};

$('large').onclick=()=>$('fullscreen').click();

root.addEventListener('keydown',e=>{
 if($('viewer').hidden)return;
 if(['INPUT','SELECT','AUDIO','VIDEO'].includes(e.target.tagName))return;
 if(e.key==='ArrowRight')openCard(current+1);
 if(e.key==='ArrowLeft')openCard(current-1);
 if(e.key==='Escape')closeViewer();
});

try{
 const response=await fetch('gallery/catalog.json');
 if(!response.ok)throw Error('Catalog unavailable');
 data=await response.json();
 render();
}catch(e){
 $('status').textContent='Unable to load gallery: '+e.message;
}
})();
