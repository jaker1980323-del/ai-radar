// Fetch only selected monthly shards, never block the main workspace.
window.openRadarHistory=async function(root,esc,refLink){
 const local=window.RADAR_MONTHS,cache=new Map();
 async function read(file,revision,retry=false){
   const response=await fetch(file,{cache:retry?"reload":"default",credentials:"omit",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(15000)});
   if(!response.ok)throw Error("archive");
   if(!revision)return response.json();
   const bytes=await response.arrayBuffer();
   const hash=await crypto.subtle.digest("SHA-256",bytes);
   const actual=Array.from(new Uint8Array(hash,0,12),v=>v.toString(16).padStart(2,"0")).join("");
   if(actual!==revision)throw Error("revision");
   return JSON.parse(new TextDecoder().decode(bytes));
 }
 const index=local?local.index:await read("history-index.json",null,true);
 const months=Object.keys(index).filter(k=>/^\d{4}-\d{2}$/.test(k)).sort().reverse();
 const quarter=m=>m.slice(0,4)+" Q"+Math.ceil(Number(m.slice(5))/3);
 const quarters=[...new Set(months.map(quarter))];
 if(!months.length){root.textContent="暂无可核验的历史记录";return}
 root.innerHTML=`<p>北京时间 · 按原文日期或文档观测日入档。首批来自保留快照，未收录不代表未发生。仅统计有证据的技术变更，不能代表使用量。</p>
 <details><summary>季度趋势 · 全部已存档变化</summary>${quarters.map(q=>{
   const active=months.filter(m=>quarter(m)===q),kinds={};
   for(const m of active)for(const [k,n] of Object.entries(index[m].kinds||{}))kinds[k]=(kinds[k]||0)+n;
   return `<p><b>${q}</b>　${active.length}/3 个月有记录 · ${index[active.at(-1)].first} 至 ${index[active[0]].last}<br>${Object.entries(kinds).map(([k,n])=>esc(k)+" "+n).join(" · ")}</p>`;
 }).join("")}<p>只计入库变化，所列日期为首末证据日期，中间可能缺失。季度未结束或覆盖不全不做环比。</p></details>
 <div class="tool-fields"><label>季度 / 月份<select id="histPeriod">${[...quarters,...months].map(x=>`<option>${x}</option>`).join("")}</select></label>
 <label>查版本、型号或厂商<input id="histQuery" type="search" placeholder="如 v0.5.23、GLM"></label><label>实体<select id="histOrg"></select></label></div>
 <div id="histStats" aria-live="polite"></div><div id="histRows"></div>`;
 const el=id=>root.querySelector("#hist"+id);
 let rows=[],request=0,selected=[],missing=[],limit=40;
 const stale=new Set(),pending=new Map();
 function render(){
   const text=el("Query").value.trim().toLowerCase();
   const found=rows.filter(x=>(!el("Org").value||el("Org").value===x.entity)&&[x.title,x.org,x.kind,x.url,x.note].join(" ").toLowerCase().includes(text));
   el("Stats").innerHTML=`<p>${selected.map(m=>m+" · "+(!index[m]?"缺档":missing.includes(m)?(stale.has(m)?"版本不一致，未计入":"读取失败"):found.filter(r=>r.date.startsWith(m)).length+" 条")).join("　")} · 所选范围 ${found.length} 条</p>`+
   (missing.length?'<button class="health-toggle" id="histRetry">重新读取</button>':"");
   el("Rows").innerHTML=found.slice(0,limit).map(r=>`<p>${esc(r.date+" · "+r.org+" · "+r.kind)}<br>${refLink(r.url,r.title)} ${r.compare?refLink(r.compare,"版本差异"):""}${r.note?"<br>"+esc(r.note):""}</p>`).join("")+(found.length>limit?'<button id="histMore" class="health-toggle">再看 40 条</button>':"");
 }
 async function shard(m){
   if(pending.has(m))return pending.get(m);
   const task=(async()=>{
     try{
       const r=local?local.shards[m]:await read("history-"+m+".json?v="+encodeURIComponent(index[m].rev),index[m].rev,missing.includes(m)||stale.has(m));
       if(!Array.isArray(r)||r.length!==index[m].count||!r.every(x=>x.date.startsWith(m)&&/^https:\/\//.test(x.url))||new Set(r.map(x=>x.id)).size!==r.length)throw Error("archive");
       cache.set(m,r);stale.delete(m);
     }catch(err){if(err.message==="revision")stale.add(m)}
   })();
   pending.set(m,task);
   try{await task}finally{pending.delete(m)}
 }
 async function load(){
   const seq=++request,value=el("Period").value;
   const parts=value.split(" Q");
   const list=parts.length===1?[value]:[1,2,3].map(i=>parts[0]+"-"+String((Number(parts[1])-1)*3+i).padStart(2,"0"));
   el("Stats").textContent="正在读取所选月份…"; el("Rows").textContent="";
   el("Query").disabled=el("Org").disabled=true;
   await Promise.all(list.filter(m=>index[m]&&!cache.has(m)).map(shard));
   if(seq!==request)return;
   selected=list;missing=list.filter(m=>index[m]&&!cache.has(m));
   rows=Array.from(new Map(list.flatMap(m=>cache.get(m)||[]).map(r=>[r.id,r])).values()).sort((a,b)=>b.date.localeCompare(a.date));
   const org=el("Org").value;
   el("Org").innerHTML='<option value="">全部实体</option>'+[...new Map(rows.map(x=>[x.entity,x.org]))].map(([id,name])=>`<option value="${esc(id)}" ${id===org?"selected":""}>${esc(name)}</option>`).join("");
   el("Query").disabled=el("Org").disabled=false; limit=40;render();
 }
 el("Period").onchange=load;el("Query").oninput=el("Org").onchange=()=>{limit=40;render()};
 root.onclick=e=>{if(e.target.id==="histMore"){limit+=40;render()}if(e.target.id==="histRetry")load()};
 await load();
};
