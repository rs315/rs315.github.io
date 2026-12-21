(async function(){
const response = await fetch('summary.json');
if(!response.ok) return;

const data = await response.json();

const stats = document.querySelectorAll('.stat');

const values = [
 ['Completed orders','200/200','100% completion'],
 ['Personalized greetings','200','23.4 minutes of speech'],
 ['AI video clips','20','Wan image-to-video'],
 ['Previously saved images redrawn','0','Recovery verified']
];

stats.forEach((el,i)=>{
 if(i>=values.length)return;

 const [title,value,description]=values[i];


 const replacement = document.createElement('div');

 replacement.innerHTML=`
 <small>${title}</small>
 <div style="font-size:clamp(28px,3vw,38px);
 font-weight:750;color:#43e3b0;
 margin:7px 0">${value}</div>
 <small>${description}</small>`;

 Array.from(el.children).forEach(child=>{
   child.style.display="none";
 });

 el.appendChild(replacement);

});

const rows={
 'Completed orders':'200',
 'Reviewed illustrations':'10 / 200',
 'Accepted illustrations':'1 / 10 reviewed',
 'Peak parallel Jobs':'1',
 'Wall-clock time':data.actual_wall_min+' minutes',
 'Estimated GPU time':'1419.66 seconds',
 'Estimated GPU cost':'$0.335195',
 'Estimated review cost':'$0.000884',
 'Estimated total cost':'$'+data.total_cost_usd
};

document.querySelectorAll('tr').forEach(row=>{
 const cells=row.querySelectorAll('td');
 if(cells.length!==2)return;
 const key=cells[0].textContent.trim();
 if(Object.hasOwn(rows,key)){
 const value = document.createElement('span');
 value.textContent=rows[key];
 const old = document.createElement('span');
 old.style.display='none';
 while(cells[1].firstChild){
   old.appendChild(cells[1].firstChild);
 }
 cells[1].append(old,value);
 }
});

const table=[...document.querySelectorAll('table')]
.find(t=>t.textContent.includes('Completed orders'));

if(table){
 const extra=[
 ['Completion rate','100%'],
 ['Initial batch','25 illustrations'],
 ['Follow-up batch','175 illustrations'],
 ['Illustration Jobs including recovery','3'],
 ['Personalized voice greetings','200'],
 ['Total generated speech','23.4 minutes'],
 ['AI-generated video clips','20'],
 ['Total GPU Jobs including extensions','5']
 ];

 for(const [label,value] of extra){
 const row=table.insertRow();
 row.insertCell().textContent=label;
 row.insertCell().textContent=value;
 }

 table.insertAdjacentHTML('afterend',`
 <p style="color:#a7bdd5;font-size:14px;margin-top:20px">
 The illustration cost estimate includes all three illustration
 Jobs, recovery and AI reviews, using the course example rate
 of $0.85 per H100-hour. Job durations include provisioning.
 The elapsed time includes the interval between both phases.
 Audio and video generation costs are excluded from the
 illustration estimate. Actual cloud billing may differ.
 </p>`);
}

const first=document.querySelector('h2');

if(first){
 first.insertAdjacentHTML('beforebegin',`
 <section style="background:#111d30;
 border:1px solid #2b4257;
 border-left:4px solid #43e3b0;
 border-radius:16px;
 padding:25px;margin:35px 0">

 <div style="color:#43e3b0;font-size:12px;
 font-weight:800;letter-spacing:2px">
 FULL COLLECTION · 200 OF 200 ORDERS
 </div>

 <h2 style="margin:12px 0">
 From interrupted batch to complete media collection
 </h2>

 <p>
 The initial batch stopped after 25 illustrations when
 the AI judge approved only one of ten reviewed images.
 The predefined quality threshold was 40%.
 </p>

 <p>
 A separate follow-up experiment used revised prompts
 to complete the remaining 175 orders. All 200 orders
 now have an illustration and a personalized voice greeting.
 Twenty selected illustrations were animated with Wan.
 </p>

 <p>
 The original quality assessment remains documented below.
 The additional 175 illustrations have not been evaluated
 by the AI judge.
 </p>

 <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:22px">

 <a href="#media-explorer" style="background:#43e3b0;
 color:#082b23;padding:12px 20px;
 border-radius:9px;font-weight:700;text-decoration:none">
 Explore 200 greetings ↓</a>

 <a href="gallery/" style="background:#20334c;
 color:#edf5ff;padding:12px 20px;
 border-radius:9px;text-decoration:none">
 Open full gallery ↗</a>

 <a href="summary.json" style="background:#20334c;
 color:#edf5ff;padding:12px 20px;
 border-radius:9px;text-decoration:none">
 Summary JSON ↗</a>

 </div>
 </section>`);
}
})();
