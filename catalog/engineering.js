window.radarEngineering=({weight,esc,refLink,choices,recipe,pick,faults,DATA})=>{
 const gh="https://github.com/",v=gh+"vllm-project/vllm-ascend/",src=v+"blob/27658d855e52396f106c635c2347bd3b51dafa8a/",sg=gh+"sgl-project/sglang/blob/1a2aede72951529063e3f5aff4540892108dbd1b/",motor=gh+"Ascend/MindIE-Motor/",mb="e0ec2b038e0b226836d53ff092229d320507716c";
 const model=src+"docs/source/tutorials/models/",release=src+"docs/source/user_guide/release_notes.md";
 const refs={matrix:gh+'Ascend/pytorch/blob/f9958b21aa1c31383be44f345330658e2ecd2ee8/COMPATIBILITY.md#L29',thinking:v+"pull/13146",motor:motor+"blob/"+mb+"/model_configs/vllm/models/glm_5.3_flash/A2/user_config.json",ds:model+"DeepSeek-V4.1-Flash.md#L56",wide:model+"DeepSeek-V4.1-Flash.md#L1260",glm:src+"recipes/overlays/zai-org/GLM-5.3-Flash.yaml#L21",qwen:src+"recipes/overlays/Qwen/Qwen4-35B-A3B.yaml#L973"};
 function extend(){
   const add=(model,device,precision,weight,url,version,topology,cards,note,tag="")=>recipe({model,device,engine:"vLLM Ascend",precision,weight,url,status:"官方配置 · 固定提交",version,note}, "混部",cards,1,topology,0,tag);
   add("Qwen4-35B-A3B","A2","BF16","https://huggingface.co/Qwen/Qwen4-35B-A3B",refs.qwen,"nightly-main · 未锁定","TP2 · MTP 3",2,"使用原始权重；不继承 W4A8 的量化与 Engram 配置。","nightly-main");
   add("GLM-5.3-Flash","950PR","原生 FP8","https://huggingface.co/zai-org/GLM-5.3-Flash",refs.glm,"nightly-main-a5 + vLLM #53906 与 Ascend #15127","TP8 · 无 EP",8,"只适用该预设，block size 512，不能传 --quantization ascend。补丁需另行核验。");
   for(const [device,topology,line] of [["A2","TP8/DP1 · DSpark 7",220],["A3","TP1/DP4/PCP4 · DSpark 7",176],["950DT","DP8 · 开启 EP · DSpark 5",136]]){
     const a=device==="950DT";
     add("DeepSeek-V4-Flash-0731",device,a?"原始权重":"W8A8","https://www.modelscope.cn/models/"+(a?"deepseek-ai/DeepSeek-V4-Flash-0731":"Eco-Tech/DeepSeek-V4-Flash-0731-w8a8"),model+"DeepSeek-V4-Flash.md#L"+line,
       "指南基线 0.30.0 · "+(device==="A2"?"镜像为变量":"容器示例 0.30.0rc2"+(a?"-a5":"-a3")),topology,8,"仅 0731，不适用 V4.1。镜像与指南基线需分别核查。");
   }
 }
 const causes={template:"未定位精确 Motor 模板",a5:"仅 A5 模板，不能区分 DT / PR",hardware:"缺该硬件的完整配置",ambiguous:"A3 标签与 910B3 实测对象不一致，验证中",pending:"仅 PR 线索，缺固定主线配置",negative:"指南明确不支持 · 仅限该提交"};
 const links={template:motor+"tree/"+mb+"/model_configs",a5:motor+"tree/"+mb+"/model_configs/vllm/models/glm_5.3_flash/A5",ambiguous:sg+"docs/src/snippets/configs/Qwen/qwen4.jsx#L2340",pending:v+"pull/28375",negative:model+"Kimi-K3.1-Pro.md#L13"};
 const gaps=window.RADAR_GAPS;
 function audit(){
   const menu=(k,title,values)=>`<label>${title}<select id="ga${k}"><option value="">全部</option>${[...new Set(values)].map(s=>`<option>${esc(s)}</option>`).join("")}</select></label>`;
   return `<details class="intel-box radar-tool" id="gapPanel"><summary>跟踪部署缺口 · 29/72 基线 · 43 项待复核</summary>
   <p>2026-12-31 审计 · 热门模型 Qwen、GLM 优先，再查混元和 Kimi。缺配置表示本轮未定位，不代表厂商不支持。算子支持不能替代整模验证。匹配近期官方动态后仍需逐项复核。</p>
   <div class="tool-fields">${["模型","硬件","框架"].map((t,i)=>menu(i,t,gaps.map(g=>g[i]))).join("")}${menu(3,"分类",Object.values(causes))}</div><div id="gapsFound"></div></details>`;
 }
 function drawGaps(){
   const key=s=>s.toLowerCase().replace(/[-_.\s]/g,"");
   const selected=gaps.filter(g=>g.every((x,i)=>{const a=document.getElementById("ga"+i).value;return !a||a===(i===3?causes[x]:x)}));
   const rows=selected.map(([m,h,f,c])=>{
     const latest="https://github.com/vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/tutorials/models/";
     const guide=m==="HY4.1-Flash"&&f==="vLLM Ascend"&&["A2","A3"].includes(h);
     const target=c==="negative"?latest+"Kimi-K3.1-Pro.md#L13":links[c]||(f==="SGLang"?sg+"docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials":src+"recipes/overlays");
     const recent=(DATA.upstream?.rows||[]).find(x=>key(x.org)===key(f)&&key(x.title+" "+x.note).includes(key(m)));
     return `<p><b>${esc(m+" · "+h+" · "+f)}</b><br>${c==="negative"?"":"未知 · "}${causes[c]}　${refLink(target,"核查来源")} ${guide?refLink(latest+"HY4.1-Flash.md#L8","本版仅验证 950DT，A2/A3 尚未验证"):""} ${recent?refLink(recent.url,"同模型动态 · 未核硬件"):""}</p>`;
   });
   document.querySelector("#gapsFound").innerHTML=`<b>${rows.length} 个基线缺口</b>`+rows.join("");
 }
 document.addEventListener("toggle",e=>{if(e.target.id==="gapPanel"&&e.target.open)drawGaps()},true);
 document.addEventListener("change",e=>{if(e.target.closest("#gapPanel"))drawGaps()});
 const samples={cfg:'vllm serve DeepSeek-V4.1-Flash-1214 --role prefill --tp 1 --dp 8 --ep 8 --nodes 1\nvllm serve DeepSeek-V4.1-Flash-1214 --role decode --tp 1 --dp 16 --ep 16 --nodes 2',log:'MTP enabled; thinking_token_budget=128; reasoning exceeded budget\nHCCL_CONNECT_TIMEOUT'};
 function box(id){
   const cfg=id==="cfg";
   return `<section class="intel-box local-engine"><h3>${cfg?"本地配置检查":"本地日志定位"}</h3><p>${cfg?"按上方选型和预算检查。支持单行或续行命令、JSON、缩进 YAML 子集。用 prefill / decode 分段；合成示例含检查标记，不是启动脚本。变量、锚点、复杂脚本和未知字段不求值。":"按特征定位多个候选，命中不等于确认根因。建议仅粘贴脱敏的首个异常和上下文。"} 仅在浏览器内处理，检查后清空原文。请勿输入凭据。</p>
   <textarea id="${id}Text" aria-label="${cfg?"配置原文":"日志原文"}" spellcheck="false" autocomplete="off" autocorrect="off" autocapitalize="off" rows="5" style="width:100%;max-width:100%;resize:vertical;color:inherit;background:var(--panel);border:1px solid var(--line);padding:10px;border-radius:8px"></textarea>
   <div class="rank-tools"><button data-local="${id}" data-do="demo">填入合成示例</button><button data-local="${id}" data-do="run">${cfg?"检查配置":"定位异常"}</button><button data-local="${id}" data-do="clear">清除</button></div><div id="${id}Report" aria-live="polite" style="overflow-wrap:anywhere"></div></section>`;
 }
 const thinking={id:"fix-thinking",title:"MTP · thinking_token_budget 未生效",fault:true,scope:"vLLM 0.19.0-cu130 的 B300 报告，不直接证明 NPU 存在同一问题",state:"vLLM #34668 与 vLLM Ascend #13146 已合并",url:refs.thinking,steps:"确认请求实际传入预算、思考模板与起止 token 一致。固定输入、采样种子、推理解析器与最大生成长度，分别开关 MTP，比对推理段 token 数，检查 Runner 分支和安装包是否含改动。"};
 const thinkLinks=()=>[["issues/39573","原始个案"],["pull/34668","核心 PR"],["pull/46727","Runner V2 PR"],["issues/54906","另一环境报告"]].map(([p,t])=>refLink(gh+"vllm-project/vllm/"+p,t)).join(" · ");
 function diagnose(s){
   if(!s.trim()||s.length>131072)return "请提供不超过 128 Ki 字符的脱敏日志。";
   const list=[];
   function hit(id,signal,reason,exact){
     const d=faults.find(f=>f.id==="fix-"+id);
     list.push({exact,html:`<article class="kb-card"><b>${exact?"特征命中":"待核实"} · ${signal}</b>
       <p>可能原因　${reason}</p><p>核查　${esc(d.steps)}</p><p>来源限定　${esc(d.scope)} · ${esc(d.state)} · 修复发行版本未知</p>${refLink(d.url,"上游记录")} ${id==="thinking"?thinkLinks():""}</article>`});
   }
   const sameLine=s.split(/\r?\n/).some(line=>/\bmtp\b/i.test(line)&&/thinking[_ -]token[_ -]budget/i.test(line)&&/exceed|ignored|not enforced|未生效|超过|超出/i.test(line));
   const mtp=/\bmtp\b|num_draft_layers|multi.token.prediction/i.test(s),budget=/thinking[_ -]token[_ -]budget/i.test(s);
   const disabled=/\bmtp\b["'\s:=]+(?:false|off|disabled|0)\b/i.test(s);
   if(budget)hit("thinking","thinking_token_budget"+(mtp?" 与 MTP":""),
     disabled?"出现关闭 MTP 的标记，先区分不同请求与进程。":"推测解码或 Runner 可能未按预期处理预算；同时出现参数并不能证明冲突。",mtp&&!disabled&&sameLine);
   if(/out of memory|\boom\b|allocat(?:e|ion).*failed/i.test(s))hit("oom","显存分配","权重、预留 KV 或捕图空间可能相互挤占，区分主机内存和 NPU。",/npu out of memory|out of memory|\boom\b/i.test(s));
   if(/\bhccl|HCCL_/i.test(s))hit("comm","HCCL 建链或集合通信","可能有 rank 提前退出，也可能是连通性或通信域不一致。",/HCCL_CONNECT_TIMEOUT|HCCL.*(?:error|timeout|failed)/i.test(s));
   if(/kv[ _-]?cache|block[_ ]size/i.test(s))hit("cache","KV Cache","检查容量与块对齐，混合注意力场景另核实填充浪费。",/no available memory for the cache blocks|KV cache.*(?:insufficient|not enough|too small)/i.test(s));
   if(/aclgraph|graph.*(?:captur|compil)|图捕获|图编译|torch\.compile/i.test(s))hit("capture","图编译 / 捕获","先固定 shape 做 eager 对照。仅 LoRA 且堆栈匹配时再看该专项 PR。",/LoRA/i.test(s)&&/wo_a|compressor/i.test(s));
   if(mtp&&(!budget||/num_draft_layers|MooncakeConnector/i.test(s)))hit("draft","MTP 草稿层","模型草稿层配置或 P/D 切分可能不一致。",/num_draft_layers/i.test(s)&&/MooncakeConnector/i.test(s));
   if(/_detect_quant_type|W8A16/i.test(s))hit("w16","W8A16 量化识别","检查压缩权重的格式与激活配置。仅出现精度名称时无法定位异常。",/_detect_quant_type/i.test(s)&&/NotImplementedError/i.test(s));
   if(/model\.layers\.92\.head\.weight/.test(s))hit("quant","量化层索引","权重索引可能与加载器期望不一致。",/KeyError/.test(s));
   return list.sort((a,b)=>Number(b.exact)-Number(a.exact)).map(r=>r.html).join("")||"未知 · 未命中已有证据。请核实首个异常、设备和完整版本。";
 }
 function inspect(raw){
   const report=window.radarLocal.check(raw,pick);
   const docs=choices.filter(x=>(pick.weight==="不限"||weight(x)===pick.weight)&&x.model===pick.model&&x.device===pick.device&&(pick.engine==="不限"||x.engine===pick.engine)&&(pick.mode==="不限"||x.mode===pick.mode));
   const ver=pick.version.trim().replace(/^v/,"");
   if(ver&&!docs.some(d=>d.tag===ver))report.push(["未知","未核到选型中的精确框架版本，不能据此判为不支持。"]);
   return `<p>${esc([pick.model,pick.device,pick.engine,pick.mode,pick.version||"版本未锁定"].join(" · "))} · 只核对可解析字段，不代表实机通过。</p>`+report.map(([level,text,ref])=>`<p><b>${level}</b>　${esc(text)} ${ref?refLink(refs[ref],"约束来源"):""}</p>`).join("")+docs.slice(0,4).map(d=>refLink(d.url,d.precision+" · "+d.version)).join("　");
 }
 document.addEventListener("click",e=>{
   const b=e.target.closest("[data-local]");if(!b)return;
   const id=b.dataset.local,t=document.getElementById(id+"Text"),r=document.getElementById(id+"Report");
   const text=t.value;t.value="";r.replaceChildren();
   if(b.dataset.do==="demo")t.value=samples[id];
   if(b.dataset.do==="run")r.innerHTML=id==="cfg"?inspect(text):diagnose(text);
 });
 document.addEventListener("input",e=>{
   if(e.target.closest("#fitFields")||e.target.id==="cfgText")document.querySelector("#cfgReport")?.replaceChildren();
   if(e.target.id==="logText")document.querySelector("#logReport")?.replaceChildren();
 });
 window.addEventListener("pagehide",()=>document.querySelectorAll(".local-engine textarea").forEach(t=>t.value=""));
 return {extend,box,audit,thinking,thinkLinks,stack:window.radarStack({DATA,esc,refLink,src,v,release})};
};
