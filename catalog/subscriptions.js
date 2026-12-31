window.radarSubscriptions=({watchOption,watchOptions,followSet,storeGet,storeSet,esc,toast})=>{
 const storage="airadar:impact-v1";
 let mode=storeGet(storage,"all");
 const modes={all:"全部相关",high:"高影响",fix:"修复与风险",support:"新适配与配置",release:"版本发布"};
 if(!Object.hasOwn(modes,mode))mode="all";
 const terms=["OOM","HCCL","MTP","thinking_token_budget","KV Cache","ACLGraph","MoE","FlashAttention","GEMM","MatmulAllReduce","FRACTAL_NZ","DS1214","950DT","950PR","A2","A3"];
 const valid=s=>typeof s==="string"&&/^[a-z0-9一-龥][a-z0-9一-龥 ._+/-]{1,63}$/i.test(s)&&s===s.trim();
 function register(term){
   const id="tech:"+term.toLowerCase();
   const kind=/^v?\d+\.\d+/i.test(term)?"版本":/oom|hccl|budget|error|fail/i.test(term)?"故障":"技术关键词";
   const alias={"ds1214":["DeepSeek-V4.1-Flash-1214"],"oom":["out of memory"],"aclgraph":["graph capture"],"flashattention":["flash_attention_score"]};
   watchOption(id,kind,term,[term,...(alias[term.toLowerCase()]||[])]);
   return id;
 }
 terms.forEach(register);
 for(const k of followSet)if(typeof k==="string"&&k.startsWith("tech:")&&valid(k.slice(5)))register(k.slice(5));
 function classify(r){
   const t=r.title+" "+r.kind;
   const fix=/[修恢]复|故障|不兼容|弃用|崩溃|溢出|回退|\b(?:fix(?:es|ed)?|bugfix|crash|oom|hang|incorrect|deprecate\w*|regression|breaking)\b/i.test(t);
   const support=/适配|矩阵|模板|配置|教程|文档|依赖|support|config|deploy|recipe/i.test(t);
   const high=fix||r.kind==="矩阵变化"||r.type===1&&!/RC|预发布/i.test(r.kind);
   return {fix,support,release:r.type===1,high,score:high?3:support||r.type===1?2:1};
 }
 const accepts=r=>mode==="all"||classify(r)[mode];
 const sort=(a,b)=>classify(b).score-classify(a).score||b.date.localeCompare(a.date);
 function controls(){
   return `<div class="tool-fields"><label>技术关键词 / 精确版本<input id="subWord" maxlength="64" autocomplete="off" placeholder="如 MTP 或 0.35.0rc2"></label>
     <label>提醒筛选<select id="subMode">${Object.entries(modes).map(([k,t])=>`<option value="${k}" ${mode===k?"selected":""}>${t}</option>`).join("")}</select></label></div>
     <div class="rank-tools"><button id="subAdd">订阅关键词</button><button id="subSave">导出订阅</button><button id="subLoad">合并订阅</button><input hidden id="subFile" type="file" accept=".json"></div>
     <small>按标题和原文摘要匹配，优先修复、矩阵变化与正式版本。筛选只作用于提醒，隐藏的未读记录仍会保留。导入合并关注与已读状态。</small>`;
 }
 function keyword(){
   const t=document.getElementById("subWord").value.trim();
   if(!valid(t)){toast("请输入 2–64 个字符的技术名或版本号");return false}
   followSet.add(register(t));return true;
 }
 function set(v){
   if(Object.hasOwn(modes,v)){mode=v;storeSet(storage,v)}
 }
 function backup(rows,unread){
   return {schema:"radar.follow/1",mode,follow:[...followSet],read:rows.filter(r=>!unread.has(r.key)).map(r=>r.key),unread:rows.filter(r=>unread.has(r.key)).map(r=>r.key)};
 }
 async function merge(file,rows,unread,fresh,acknowledged){
   if(!file||file.size>1500000)throw Error();
   const d=JSON.parse(await file.text());
   if(d?.schema!=="radar.follow/1"||!Object.hasOwn(modes,d.mode)||!["follow","read","unread"].every(k=>Array.isArray(d[k])&&d[k].length<=3000&&d[k].every(x=>typeof x==="string"&&x.length<1200)))throw Error();
   const linked=new Set(rows.map(r=>r.key));
   for(const k of d.follow){
     if(k.startsWith("tech:")&&valid(k.slice(5)))followSet.add(register(k.slice(5)));
     else if(watchOptions.has(k))followSet.add(k);
   }
   for(const k of d.unread)if(linked.has(k)&&!acknowledged.has(k))unread.add(k);
   for(const k of d.read)if(linked.has(k)){acknowledged.add(k);unread.delete(k);fresh.delete(k)}
   set(d.mode);
 }
 return {register,accepts,sort,controls,keyword,set,backup,merge,classify};
};
