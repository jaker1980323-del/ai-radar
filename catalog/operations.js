// All quantities are physical cards. A3 examples here use two logical devices per card.
window.radarTools=function({DATA,field,esc,refLink,v41Guide,v41Code,sg41Code,benchmarks}){
 const ds="DeepSeek-V4.1-Flash-1214", vl="vLLM Ascend", mixed="混部", pd="PD 分离", choices=[];
 function recipe(doc,mode,cards,nodes,topology,line,version="",label=""){
   const url=doc.url.split("#")[0]+(line?"#L"+line:doc.url.includes("#")?"#"+doc.url.split("#")[1]:"");
   choices.push({...doc,mode,cards,nodes,topology,url,tag:version||doc.tag,label});
 }
 for(const device of ["950DT","950PR","A2","A3"]){
   const mx=device.startsWith("950"),a2=device==="A2";
   const doc={model:ds,device,engine:vl,precision:mx?"MXFP":"W4A8",status:"官方教程",url:v41Code,
     weight:mx?"https://huggingface.co/deepseek-ai/"+ds:"https://www.modelscope.cn/models/Eco-Tech/"+ds+"-w4a8",
     tag:"0.35.0rc2",version:"2026-12-30 官方教程镜像 0.35.0rc2"+(mx?"-a5":a2?"":"-a3")+" · RC，固定源码中的版本为变量",
     note:mx?"每节点 8 × 96 GiB。FlashMLA 和默认 CANN 两套依赖分开选，P / D 使用同一套。28 Cube 核设备另查预览镜像。":"每节点 8 卡，使用 Model Runner V2。A3 需按 16 个逻辑设备核对。"};
   recipe(doc,mixed,a2?16:8,a2?2:1,mx?"DP8/TP1/EP8":a2?"DP4/TP1/PCP4":"DP4/TP4",mx?334:a2?56:385);
   recipe(doc,pd,16,2,mx?"P、D 各 1 台 8 卡，各 DP8/TP1/EP8":a2?"P DP4/TP1/PCP2 · D DP8/TP1":"P DP4/PCP4/TP1 · D DP16/TP1",mx?477:a2?1819:1540,"","普通 1P1D");
   if(device==="950DT")recipe(doc,pd,24,3,"P 1 台 8 卡 DP8/TP1/EP8 · D 2 台各 8 卡 DP16/TP1/EP16，保持 TP1 并开启专家并行",1260,"","Wide EP");
 }
 for(const device of ["A3","950DT","950PR"]){
   const a3=device==="A3";
   recipe({model:"DeepSeek-V4.1-Flash-1017",device,engine:"SGLang",precision:a3?"W4A8 INT8":"FP4",status:"官方基准配置",url:sg41Code,
    version:"按最佳实践提交核对，版本未知",note:"仅 1017。P、D 各 1 节点，另需 Router。",weight:a3?"https://www.modelscope.cn/models/Eco-Tech/DeepSeek-V4.1-Flash-1017-w4a8":"https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017"},pd,16,2,a3?"P、D 各 TP16/EP16":"P、D 各 TP8/EP8",a3?49:546);
 }
 for(const d of field.plans){
   const a2=d.device==="A2",a3=d.device==="A3";
   if(d.id.startsWith("cook-q4-")){
     recipe(d,mixed,1,1,"TP1 · NEXTN MTP",2210);
     recipe({...d,precision:"BF16",weight:"https://huggingface.co/Qwen/Qwen4-35B-A3B",note:"两设备启用 DP attention 和 MTP。需 SGLang #55182、#54155 与 sgl-kernel-npu #1134。"},mixed,2,1,"TP2 / Attention DP2",2269);
   }else if(d.id.startsWith("cook-k3-"))recipe(d,mixed,32,4,"TP32 · 每卡 1 rank");
   else if(d.id==="cook-k31-a3")recipe(d,mixed,32,4,"TP16/EP16/PP4");
   else if(d.id.startsWith("q4-")){
     recipe(d,mixed,a2?2:1,1,a2||a3?"TP2/DP1":"TP1/DP1",0,"0.35.0rc1");
     recipe(d,pd,a2?4:2,1,a2||a3?"同机 P TP1/PP2/DP1 · D TP1/PP1/DP2":"同机 P、D 各 TP1/DP1",a2?364:a3?533:698,"0.35.0rc1");
   }else if(d.id.startsWith("g53-")){
     recipe(d,pd,a2?32:16,a2?4:2,a2?"P DP2/TP1/PCP8 · D DP8/TP2":a3?"P DP1/TP1/PCP16 · D DP16/TP1":"P TP1/PCP8/DP1 · D TP1/PCP1/DP8，均 EP8，检查 fastokens",0,a2?"":"0.34.0");
     if(d.device!=="950PR")recipe(d,mixed,a2?16:8,a2?2:1,a2?"DP2/TP8 跨两机 16 NPU":a3?"DP1/TP16 单机 16 逻辑 NPU":"TP8/DP1",a2?385:a3?290:264);
   }else if(d.id.startsWith("sg53-")){
     recipe(d,mixed,8,1,a3?"TP16":"TP8，关闭 DP attention",a3?179:229);
     recipe(d,pd,16,2,a3?"P、D 各 TP16/PP1/DP16":"P、D 各 TP8/PP1/DP2",a3?343:463);
   }else if(d.id.startsWith("g54-"))recipe(d,pd,a2?64:32,a2?8:4,"1M PD · 见下方分工",0);
   else if(d.id.startsWith("k3-"))recipe(d,mixed,a2?64:32,a2?8:4,a2?"DP8/TP8/EP64":a3?"DP4/TP16/EP64":"DP4/TP8/EP32");
   else if(d.id==="sgk3-a3")recipe({...d,url:"https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/kimi_k3.mdx",weight:"https://www.modelscope.cn/models/sgl-npu/Kimi-K3-W4A8",version:"cann9.2.0-a3-B091"},mixed,32,4,"TP16/PP4，Attention DP2");
   else if(d.id.startsWith("k31-"))recipe(d,pd,64,8,a3?"P DP1/PP4/PCP16/TP1/DCP16 · D DP4/DCP16/TP16":"P DP1/PP4/PCP8/DCP8/TP1 · D DP4/TP8/DCP8");
   else if(d.id==="hy41-950dt")recipe({...d,decode:"https://www.modelscope.cn/models/Eco-Tech/Hy4.1-flash-w4a8c8-mxfp"},pd,12,2,"1P1D · P 4 卡 / D 8 卡，分角色挂载权重");
   else if(d.id.startsWith("sg54-"))recipe(d,mixed,d.device==="950DT"?16:8,d.device==="950DT"?2:1,d.device==="950DT"?"TP16":"TP8");
   if(d.id==="sg54-950pr")recipe(d,pd,16,2,"P、D 各 TP8，Ascend transfer 后端",155);
 }
 for(const r of DATA.knowledge?.motor?.rows||[]){
   if(!["A2","A3","950DT","950PR"].includes(r.device)||!r.roles?.length)continue;
   const model=r.name==="glm_5.3_flash"?"GLM-5.3-Flash":r.name;
   recipe({model,device:r.device,engine:"MindIE Motor",status:"官方配置 · "+r.engine,version:"按配置提交核对",precision:"权重待核",note:r.variant+" · Pod 数不能直接换算物理节点。",url:r.url},
     r.mode==="split"?pd:mixed,null,null,r.roles.map(x=>x.role+" "+x.instances+" 实例 × "+x.pods+" Pod × "+x.npu+" NPU · "+Object.entries(x.parallel||{}).map(([k,v])=>k+v).join("/")).join(" ／ "));
 }
 const uniq=a=>[...new Set(a.filter(Boolean))];
 const opt=(list,value)=>list.map(x=>`<option${x===value?" selected":""}>${esc(x)}</option>`).join("");
 const any="不限",weight=d=>d.precision+(d.weight?" · "+d.weight.split("/").slice(-2).join("/"):"");
 const pick={model:ds,device:"950DT",engine:vl,mode:pd,cards:16,nodes:2,version:"",weight:any};
 function preset(id){
   const row=choices.find(x=>x.id===id||id==="ds1214"&&x.model===ds&&x.mode===pd||id==="ds1017"&&x.model.endsWith("-1017"));
   if(row)Object.assign(pick,{model:row.model,device:row.device,mode:row.mode,engine:row.engine,version:"",weight:any});
 }
 function fit(){
   const docs=choices.filter(x=>x.model===pick.model);
   const select=(key,name,list)=>`<label>${name}<select name="${key}">${opt(list,pick[key])}</select></label>`;
   return `<section class="intel-box radar-tool"><h2>部署选型</h2><p>按上游示例筛选物理资源。A3 双 die 按每卡两个逻辑设备，需逐机检查容量、互联、镜像和权重。本站未实测。</p>
   ${compat.graph()}${estimate.form(pick.cards)}<div id="fitFields" class="tool-fields">
   ${select("model","精确模型 · DS1214 等",uniq(choices.map(x=>x.model)))}
   ${select("device","硬件",["A2","A3","950DT","950PR"])}
   ${select("engine","框架",[any,vl,"SGLang","MindIE Motor"])}
   ${select("mode","部署方式",[any,mixed,pd])}
   ${select("weight","量化 · 权重仓库",[any,...uniq(docs.map(weight))])}
   <label>框架精确版本<input name="version" placeholder="可留空，如 0.34.0" value="${esc(pick.version)}"></label>
   ${[["cards","可用物理卡"],["nodes","可用节点"]].map(([k,t])=>`<label>${t}<input type="number" name="${k}" min="1" value="${esc(pick[k])}"></label>`).join("")}</div>
   ${engineering.box("cfg")}<div id="fitResult" aria-live="polite">${results()}</div></section>`;
 }
 function results(){
   if(![pick.nodes,pick.cards].every(n=>Number.isSafeInteger(+n)&&+n>0))return "卡数和节点数需为正整数";
   const docs=choices.filter(d=>d.model===pick.model);
   const rows=docs.filter(d=>d.device===pick.device&&[["engine",d.engine],["mode",d.mode],["weight",weight(d)]].every(([k,v])=>pick[k]===any||pick[k]===v));
   const version=pick.version.trim().replace(/^v(?=\d)/i,"");
   const list=rows.map(d=>{
     const lack=[["cards","卡"],["nodes","台节点"]].filter(([k])=>d[k]>+pick[k]).map(([k,t])=>"缺 "+(d[k]-pick[k])+" "+t);
     if(version&&version!==d.tag)lack.push("未核到此精确版本，清空版本可查原例");
     if(!d.nodes||!d.cards)lack.push("资源口径不全，需人工核对");
     return {d,lack};
   }).sort((a,b)=>a.lack.length-b.lack.length);
   const count=list.filter(x=>!x.lack.length).length;
   return `<h3>资源符合示例 · ${count} 项</h3>`+list.map(({d,lack})=>`
    <article class="kb-card"><strong>${esc(d.engine+" · "+d.device+" · "+d.mode+" "+(d.label||""))}</strong>
    <p><b>${esc(lack.join(" ／ ")||"资源符合示例")}</b> · ${d.cards||"未知"} 卡 / ${d.nodes||"未知"} 台 · ${esc(d.status)}</p>
    <p>${esc(d.topology)}<br>${esc(weight(d))} · ${esc(d.version)}<br>${esc(d.note)}</p>
    ${d.testCase?refLink(d.testCase,"官方双卡测试配置 · 未提供跑分"):""}
    ${d.pool?`<p>${refLink(d.pool,"PD + KV Cache 池化变体")} · ${esc(d.poolRule)}</p>`:""}
    ${refLink(d.url,d.specOnly?"资源规格原表":d.engine==="MindIE Motor"?"配置 JSON":"原始配置与命令")}　${d.constraint?refLink(d.constraint,"配套限制"):""} ${d.weight?refLink(d.weight,d.decode?"P 权重":"权重资料")+(d.decode?"　"+refLink(d.decode,"D 权重"):""):""}${d.model===ds?"　"+refLink(v41Guide,"教程与镜像"):""}${d.model===ds&&d.mode===pd?"　"+refLink(v41Code+"#L"+(d.device==="A3"?1540:d.device==="A2"?1947:1116),"P 模板")+"　"+refLink(v41Code+"#L"+(d.device==="A3"?1634:d.device==="A2"?2045:1013),"D 基础模板"):""}</article>`).join("")+
    (!count?`<p>${!rows.length?"所选硬件、框架、权重和模式组合暂无对应证据。":""}未知不代表不支持。可调整条件查同模型原例，不能直接替换设备或权重。</p>`+uniq(docs.map(d=>refLink(d.url,d.device+" "+d.engine+" "+d.mode+" "+d.precision))).join(" · "):"");
 }
 document.addEventListener("input",e=>{
   const t=e.target;
   if(!t.closest("#fitFields"))return;
   pick[t.name]=t.value;
   if(t.name==="cards"&&!document.querySelector("#basis")?.value){
     const el=document.querySelector("#costPanel [data-val=cards]");
     if(el){el.value=t.value;el.dispatchEvent(new Event("input",{bubbles:true}))}
   }
   if(t.name==="model"){
     pick.weight=any;
     document.querySelector("#fitFields [name=weight]").innerHTML=opt([any,...uniq(choices.filter(d=>d.model===pick.model).map(weight))],any);
   }
   document.querySelector("#fitResult").innerHTML=results();
 });
 const repo="https://github.com/vllm-project/vllm-ascend/";
 const faults=[
 ["oom","OOM · Out of memory / 图捕获显存不足","图捕获与 KV Cache 争用显存","RFC 已关闭","分别记录加载、分配 KV 和捕图后的剩余显存。固定输入和权重，对比 eager 与图模式的峰值，再收紧上下文或捕获批次。","issues/8260"],
 ["comm","HCCL runtime error · HCCL_CONNECT_TIMEOUT","GRPO 与 vLLM 多卡共置","Issue 已关闭","按 rank 排列首个异常，先排除远端进程退出，再检查网卡、互通和建链阶段。避免直接放大超时。","issues/486","hccl"],
 ["capture","图捕获失败 · LoRA · max-lora-rank","DeepSeek V4 compressor / wo_a","PR 已合并 · 2026-12-15","核查 LoRA 实际生效与预填充捕图。对照 rank ≥ 128 的复现条件并检查 PCP、DCP 限制，不外推到 V4.1。","pull/22505"],
 ["draft","MooncakeConnector · MTP 草稿层 · num_draft_layers","v0.23.0 · PD 分离","Issue 开放","检查 P 侧 pp_layer_indices 是否包含草稿层。对照关闭 MTP 的 P 侧显存和 max_model_len，保留 D 侧日志。","issues/15467"],
 ["cache","混合 KV Cache · block size · LCM 对齐","异构注意力组的块对齐","PR 关闭未合并","列出每组 block size 与对齐要求，检查全局最小公倍数导致的填充开销。该提案不能作为已修复依据。","pull/11314"],
 ["quant","量化 KeyError · model.layers.92.head.weight","GLM-4.7 W8A8","Issue 开放","对照 checkpoint、quant_model_description.json 的层号和 MTP 设置，确认是否仅覆盖 0–91 层。不要手工补空权重。","issues/5794"],
 ["w16","W8A16 · _detect_quant_type · NotImplementedError","compressed-tensors 仅权重量化","Issue 开放","核查 quantization_config 的格式和激活量化字段，区分 weight-only 与 W8A8。保留检测分支与栈帧后复现。","issues/21112"]
 ].map(([id,title,scope,state,steps,path,extra])=>({id:"fix-"+id,title,scope,state,steps,url:repo+path,extra,fault:true}));
 const engineering=window.radarEngineering({weight,esc,refLink,choices,recipe,pick,faults,DATA});
 faults.push(engineering.thinking,engineering.endpoint,...engineering.pool);
 const compat=window.radarCompat({extend:engineering.extend,choices,recipe,benchmarks,DATA,esc,refLink,pick,weight});
 const estimate=window.radarEstimate(benchmarks,compat.source,esc,refLink);
 const scores=window.RADAR_ACCURACY;
 benchmarks=[...benchmarks,...estimate.trials,...scores];
 function faultBody(d){
   const info=field.refs.find(x=>x.id===d.extra);
   return `<p>${esc(d.scope)} · ${esc(d.state)} · 修复版本未知</p><p>排查建议　${esc(d.steps)}</p>${refLink(d.url,d.pattern?"官方排障原文":"上游讨论与当前状态")}　${info?refLink(info.url,info.org):""}${d===engineering.thinking?engineering.thinkLinks():""}`;
 }
 function troubleshoot(){
   return `<section class="intel-box radar-tool"><h2>故障排查 · ${faults.length}</h2><p>工单状态核对于 2026-12-30，KV 池指南核对于 2026-12-31。按错误关键字筛选，关闭工单不代表已有发行版修复。</p>
   ${engineering.box("log")}<input type="search" id="faultFilter" aria-label="报错关键词" placeholder="OOM、HCCL、MTP、KeyError…">
   ${faults.map(d=>`<details class="kb-card"><summary>${esc(d.title)}</summary>${faultBody(d)}<button data-share-hit="${d.id}">复制直达链接</button></details>`).join("")}<p id="faultEmpty" hidden>未找到对应报错，可改用首个异常或算子名。</p></section>`;
 }
 document.addEventListener("input",e=>{
   if(e.target.id!=="faultFilter")return;
   const list=[...e.target.parentNode.querySelectorAll("details")];
   for(const r of list)r.hidden=!r.textContent.toLowerCase().includes(e.target.value.trim().toLowerCase());
   document.querySelector("#faultEmpty").hidden=list.some(r=>!r.hidden);
 });
 const benchId=x=>"eval-"+[x.model,x.hardware,x.dataset,x.scenario].filter(Boolean).join("-").toLowerCase().replace(/[^a-z0-9.]+/g,"-").replace(/-+$/,"");
 const chipOf=x=>x.hardware.startsWith("A3")?"A3":x.hardware;
 function bench(){
   return `<section class="intel-box radar-tool"><h2>推理性能 · ${benchmarks.length-scores.length} 个性能场景 · ${scores.length} 条精度结果</h2>
    <p>SGLang 最佳实践与 vLLM Ascend 验证记录 · 2026-12-31 核对。以下为上游配置页指标，本站未复测。并发指压测命令上限，吞吐为输出 token/s。仅可对照相同测试条件，测试日期、分位及未列条件未知。精度按原表单位显示，不跨配置排名或参与成本计算。</p>
    ${estimate.form("")}<div class="tool-fields"><label>模型<select id="benchModel">${opt([any,...uniq(benchmarks.map(x=>x.model))],any)}</select></label>
    <label>包含指标<select id="benchMetric">${opt([any,"精度","TTFT","TPOT","Throughput"],any)}</select></label>
    <label>原文硬件<select id="benchChip">${opt([any,...uniq(benchmarks.map(chipOf))],any)}</select></label></div>
    <div id="benchRows">${benchRows(any,any)}</div></section>`;
 }
 function benchRows(model,metric,chip=any){
   const rows=benchmarks.filter(x=>(model===any||x.model===model)&&(chip===any||chipOf(x)===chip)&&(metric===any||x[metric==="精度"?"accuracy":metric.toLowerCase()]));
   return rows.map(x=>benchBody(x,true)).join("")||"<p>当前筛选未披露此项指标。</p>";
 }
 function benchBody(x,share=false){
   const button=share?`<button data-share-hit="${esc(benchId(x))}">复制评测直链</button>`:"";
   return x.accuracy?`<article class="kb-card"><strong>${esc(x.model)} · ${esc(x.hardware)}</strong>
   <p>${esc(x.dataset)} · 原表得分 <b>${esc(x.accuracy+x.unit)}</b> · ${esc(x.mode)} · 量化 ${esc(x.precision)}</p>
   <p>生成参数 ${esc(x.params)} · batch ${x.batch??"未知"}</p>
   <p>vLLM Ascend · 版本、CANN、卡数和测试日期未知 · ${refLink(x.url,"精度原表 · c2a3e11")}</p>${button}</article>`:`
   <article class="kb-card"><strong>${esc(x.weight||x.model)} · ${esc(x.precision)}</strong>
   <p>${esc(x.hardware)} × ${x.cards} 卡 · ${esc(x.mode)} · ${esc(x.framework)} ${esc(x.version||"未知")} / CANN ${esc(x.cann||"未知")}</p>
   <p>最大并发 ${x.concurrency??"未知"} · 输入 / 输出 ${x.input??"未知"} / ${x.output??"未知"} · ${esc(x.dataset)}${x.prefix?" · 共享前缀 "+x.prefix:""}</p>
   <b>TTFT ${esc(x.ttft||"未知")}　TPOT ${esc(x.tpot||"未知")}　输出吞吐 ${esc(x.throughput||"未知")}</b>${x.throughput&&x.cards?" · 单卡平均 "+(parseFloat(x.throughput)/x.cards).toFixed(2)+" 输出 token/s（折算）":""}
   <p>${refLink(x.url,x.scenario+" · 原始记录")}</p>${button}</article>`;
 }
 document.addEventListener("change",e=>{
   if(e.target.matches("#benchModel,#benchMetric,#benchChip"))document.querySelector("#benchRows").innerHTML=benchRows(document.querySelector("#benchModel").value,document.querySelector("#benchMetric").value,document.querySelector("#benchChip").value);
   if(e.target.matches("#feedOrg,#feedKind"))document.querySelector("#feedRows").innerHTML=updates(document.querySelector("#feedOrg").value,document.querySelector("#feedKind").value);
 });
 const feed=DATA.upstream||{}, history=feed.rows||[];
 function migration(x){
   const s=x.title+" "+(x.note||"")+" "+(x.patch||"");
   if(/hccl|alltoall|flashcomm|deepep/i.test(s))return "对照通信组、网卡和 EP 拓扑，复测跨节点尾延时。";
   if(/quant|w[48]a|fp8|int8/i.test(s))return "核对量化描述文件和权重格式，保留原镜像做精度回归。";
   if(/mtp|draft|dspark/i.test(s))return "固定草稿步数，检查接受率、显存与逐 token 时延。";
   if(/cache|mooncake|memfabric/i.test(s))return "逐项对照 P/D 的 KV 格式、连接器版本及块大小。";
   if(/capture|graph/i.test(s))return "用相同输入对照 eager 和图模式的显存峰值与输出一致性。";
   return "核对差异中的目标设备和镜像依赖，确认发行标签包含该提交后再升级。";
 }
 function updates(org,kind){
   return history.filter(x=>(org===any||org===x.org)&&(kind===any||kind===x.kind)).map(x=>`
    <details class="kb-card"><summary>${esc(x.time.slice(0,10))} · ${esc(x.org)} · ${esc(x.kind)}<br>${esc(x.title)}</summary>
    <p>${x.prior?refLink(x.prior,"前版配置")+"　":""}${esc(x.time)}　${esc(x.note||"影响范围待核")}</p>${x.patch?`<details><summary>原文差异节选 · − 移除 / + 新增</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(x.patch)}</pre></details>`:""}<p>迁移建议　${migration(x)}</p>${refLink(x.url,"原文")}　${x.compare?refLink(x.compare,"变更对照"):""}</details>`).join("")||"<p>当前采集窗口无匹配记录。</p>";
 }
 function upstream(){
   return `<section class="intel-box radar-tool"><h2>上游变更 · ${history.length}</h2><p>${esc(feed.checked||"尚无快照")} · 每库检查最近 15 个发布、50 个近期更新的关闭 PR，精选相关条目。版本箭头表示同渠道前次发布。原文摘录仅作定位，未提及的型号和版本待核。关注对应框架或模型可在站内查看更新。</p>
   <details><summary>采集范围 · ${feed.errors?.length||0} 项失败</summary>${esc(Object.entries(feed.stats||{}).map(([k,v])=>k+" "+v).join(" / "))}<p>${esc((feed.errors||[]).join("、"))}　失败时保留旧记录。CANN 为算子仓库及安装依赖。</p></details>
   <div class="tool-fields"><label>来源<select id="feedOrg">${opt([any,...uniq(history.map(x=>x.org))],any)}</select></label>
   <label>状态<select id="feedKind">${opt([any,...uniq(history.map(x=>x.kind))],any)}</select></label></div>
   <div id="feedRows">${updates(any,any)}</div></section>`;
 }
 function profiles(){
   const change=history.find(x=>x.org==="vLLM Ascend"&&x.kind==="发布版");
   const rows=[
    ["昇腾 · 950DT / 950PR","vLLM Ascend · DeepSeek-V4.1-Flash-1214","两款有 16 卡 1P1D 原例。950DT 另有三机 24 卡大 EP 方案，增加的是解码资源。","长输出客户先用同一输入分布测 16 卡基线，再核算第三台机器对每千 token 成本的影响。","若瓶颈在 P 侧，增加 D 节点的收益可能受限。",v41Code+"#L1260"],
    ["英伟达 · H100 80GB HBM3","NIM 2.0.11 · Llama 3.1 8B Instruct","官方矩阵按模型列出验证 GPU 和推理配置。","存量 NIM 客户迁移时，先确认实际 profile、精度和 LoRA 依赖，再复放同请求。","若依赖特定 profile，软件迁移时间可能影响替换周期。","https://docs.nvidia.com/nim/large-language-models/2.0.11/reference/support-matrix/"],
    ["AMD · Instinct MI300X","ROCm 6.3.3 文档 · vLLM","AMD 提供 Llama 3.1 多种规模的推理测试说明。","对批量推理客户固定模型、输入输出和并发后比较有效吞吐，记录镜像与 TP。","短请求基准可能高估长上下文业务的容量。","https://rocm.docs.amd.com/en/docs-6.3.3/how-to/rocm-for-ai/inference/vllm-benchmark.html"],
    ["摩尔线程 · MTT S5000 / PH100","第四代 MUSA · 软件版本待核","产品文档描述训推用途。厂商 2026-06-10 公布 MusaCoder 训练进展，未据此确认该卡推理适配。","国产代码助手项目应索取目标权重、驱动与推理框架组合的现场复现材料。","若缺少算子覆盖清单，迁移工期仍有不确定性。","https://docs.mthreads.com/driver-linux-server/driver-linux-server-doc-online/MTT_S5000/introduction/","https://mthreads.com/news/318"]
   ];
   return `<section class="intel-box radar-tool"><h2>竞争专题 · 客户负载选型</h2><p>2026-12-30 核对 · 以下公开资料均未证明客户到货数量、交付周期或成交价。采购前另核交货单与验收记录。</p>
   ${change?`<p>近期发布　${refLink(change.url,change.org+" "+change.title)} · ${esc(change.time.slice(0,10))}<br>版本评审　${migration(change)} RC 与主线示例需另核。</p>`:""}
   ${rows.map(([name,stack,fact,action,predict,url,more],i)=>`<details class="kb-card" ${i===0?"open":""}><summary>${name}　${stack}</summary>
   <p>事实　${fact}</p><p>昇腾选型建议　${action}</p><p>条件预测　${predict}</p>${refLink(url,"厂商原文")}　${more?refLink(more,"模型公告"):""}</details>`).join("")}</section>`;
 }
 return {benchmarks,benchId,benchBody,stack:engineering.stack,audit:engineering.audit,preset,fit,bench,profiles,upstream,troubleshoot,faults,faultBody};
};
