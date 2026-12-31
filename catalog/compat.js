// Explicit evidence edges. Never join a release or generic stack to a model by family.
window.radarCompat=({extend,choices,recipe,benchmarks,DATA,esc,refLink,pick,weight})=>{
 const v="vLLM Ascend",sg="SGLang",mx="混部",pd="PD 分离",ds="DeepSeek-V4.1-Flash-1017";
 const root="https://github.com/vllm-project/vllm-ascend/blob/1700fbb300ca2e224fdfbac06c8557c4590e9a3b/",docs=root+"docs/source/tutorials/models/";
 const current="https://github.com/vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/";
 const q=current+"docs/source/tutorials/models/Qwen4-35B-A3B.md",source=docs+"DeepSeek-V4.1-Flash.md";
 const sgdoc="https://github.com/sgl-project/sglang/blob/907eab4df0cf1507d11df214226b3f63f91b4439/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/";
 for(const d of choices){
   if(d.id?.startsWith("q4-")){
     const dt=d.device==="950DT",split=d.mode===pd;
     d.note+=" MTP 草稿 "+(dt&&split?"P、D 各 2":"3")+"。LBHNC 需统一 QSA 分配器，早期 RC1 保持 BLHNC。";
     d.constraint=q+"#L54";
     if(dt){
       d.url=q+"#L"+(split?694:294);
       d.version="指南基线 0.35.0rc1 · LBHNC 示例要求兼容的 nightly-main 或后续镜像";
       d.tag="";
       if(split){
         d.note+=" 两端 MXFP8 KV、LBHNC、MooncakeConnectorV2。P eager，D FULL_DECODE_ONLY。上游测试阈值不代表实测。";
         d.testCase=current+"tests/SIT/cases/models/configs/Qwen/Qwen4-35B-A3B-W4A8C8-A5-PD.yaml#L1";
       }
     }
   }
   if(d.mode===pd&&d.engine===v){
     const h=d.device;
     if(d.id?.startsWith("g53-")){
       d.pool=docs+"GLM5.3-Flash.md#L"+(h==="A2"?1919:h==="A3"?1658:1469);
       d.poolRule=h==="A2"?"四节点；MooncakeConnectorV2 负责 P→D，AscendStoreConnector 接 Memcache，非逐层池化。":h==="A3"?"两端保留 MTP5 与 ReplaySSM，device_sdma 需要灵衢 1.5 或以上。":"两端 EP8，主 KV 和索引器用 FP8，保留 ReplaySSM 与前缀缓存。";
     }
     if(d.id?.startsWith("q4-")){
       d.pool=q+"#L"+(h==="A2"?892:h==="A3"?1078:1318);
       d.poolRule="两端都开启前缀缓存。"+(h==="A2"?"RoCE，按参与池化的设备规划 DRAM 和独立 SSD。":h==="A3"?"独立存储进程，客户端使用 device_sdma。":"device_urma，嵌入 LocalService，独立 MetaService。");
     }
   }
   if(d.id?.startsWith("sg54-")){d.cann="9.2.0";d.constraint=sgdoc+"glm_5_4.mdx#L48"}
   if(d.model.endsWith("-1214"))d.note+=" DSpark 与 MTP 分开核对。";
 }
 for(const device of ["A3","950DT","950PR"]){
   const a=device==="A3",n=a?16:8;
   const base=choices.find(d=>d.model===ds&&d.device===device&&d.engine===sg);
   recipe({...base,url:sgdoc+"deepseek_v4.1_flash.mdx",status:"官方教程",version:"开发分支 907eab4 · 版本未锁定",
     precision:a?"W4A8":"原始权重",weight:"https://www.modelscope.cn/models/"+(a?"Eco-Tech/"+ds+"-w4a8":"deepseek-ai/"+ds),
     note:"仅 1017，dsv4 attention，DSpark 可选。按实际可见逻辑设备数设置 TP 和 Attention DP。"},mx,8,1,"TP"+n+" / Attention DP"+n,a?224:347);
 }
 const common={model:ds,engine:v,device:"A2",precision:"W8A8",status:"官方规格表",version:"教程 1700fbb · 未锁定镜像",url:source,
   weight:"https://www.modelscope.cn/models/Eco-Tech/"+ds+"-w8a8",note:"只列容量与布局，原文 W4A8 命令不能直接套用。",specOnly:true};
 recipe(common,pd,32,4,"P 两台 DP4/TP4 · D 两台 DP8/TP2",97);
 recipe({...choices.find(d=>d.id==="k3-950dt"),url:root+"recipes/overlays/moonshotai/Kimi-K3.yaml",note:"1M 长上下文。每台 8 卡，D 每机一个外部 DP rank。",version:"开发分支 1700fbb"},pd,64,8,"4P4D · P DP1/TP8/PP4 · D DP4/TP8/DCP8",155);
 recipe({model:"HY4.1-Flash",device:"950DT",engine:v,precision:"W4A8C8 MXFP",status:"官方预设",version:"hy4.1-flash-a5",url:root+"recipes/overlays/tencent/Hy4.1-flash.yaml",
   weight:"https://www.modelscope.cn/models/Eco-Tech/Hy4.1-flash-w4a8c8-mxfp",note:"96GB × 8，FP8 KV，不能用 PD 的 P 权重代替。"},mx,8,1,"TP1/DP8 · EP",85);
 recipe({model:"Qwen4-35B-A3B",device:"A2",engine:v,precision:"W4A8 MTP",status:"官方预设 · 实验权重",version:"nightly-main · 未固定",url:root+"recipes/overlays/Qwen/Qwen4-35B-A3B.yaml",
   weight:"https://www.modelscope.cn/models/Eco-Tech/Qwen4-35B-A3B-w4a8-mtp",note:"ModelSlim，MTP 3，Engram CPU 卸载。该预设的共享专家重叠参数与早期方案不同，勿拼接。"},mx,2,1,"TP2/DP1 · EP",985,"nightly-main");
 extend();
 const edges=choices.map((d,i)=>({...d,i}));
 for(const device of ["A2","950PR"])edges.push({model:"Kimi-K3.1-Pro",device,engine:v,status:"明确不支持",url:docs+"Kimi-K3.1-Pro.md#L13",note:"仅限此提交中的 vLLM Ascend 指南，不外推其他框架。"});
 for(const device of ["A2","A3","950DT"]){
   const suffix=device==="950DT"?"-mxfp":"";
   edges.push({model:"Qwen4-35B-A3B",device,engine:v,precision:"W4A8"+suffix,weight:"https://www.modelscope.cn/models/Eco-Tech/Qwen4-35B-A3B-w4a8"+suffix,
    version:"0-day 镜像 · 基于 0.34.0rc1",core:"0.34.0 (65ada0c4)",npu:"2.10.0.post7",cann:"9.3.0",status:"官方配套表 · 实验权重",url:q+"#L"+({A2:58,A3:59,"950DT":60})[device],note:"仅适用旧权重配套表，不能将此依赖套到 W4A8C8 或新版 MTP。"});
 }
 const stack=DATA.knowledge?.stack,vers=stack?.versions;
 if(vers)edges.push({model:"通用环境（不证明模型适配）",engine:v,status:stack.cached?"上次记录":"官方环境表",version:vers["vLLM Ascend"],cann:vers["CANN Toolkit + Ops"],torch:vers.PyTorch,npu:vers.TorchNPU,core:vers.vLLM,url:stack.url,note:"安装指南 · "+stack.date+"。不可自动拼接到模型方案。"});
 const fields=[["model","模型"],["device","硬件"],["engine","框架"],["mode","部署"],["precision","量化"],["cann","CANN"],["torch","torch"],["npu","torch-npu"]];
 const norm=s=>String(s).toLowerCase().replace(/[\s._/-]/g,"");
 function graph(){
   return `<details class="intel-box radar-tool" id="compat"><summary style="cursor:pointer"><b>兼容性检索</b> · 从权重、设备或软件版本反查方案</summary>
   <p>每行只绑定同一来源明确列出的关系。命中配置不等于生产验证，未列出即未知。核对日期 2026-12-31，动态环境表另标时间。空格组合条件，完整版本按字段核对，如 CANN 9.2.0 或 torch-npu 2.10.0.post7。</p>
   <div class="tool-fields">${fields.map(([k,label])=>`<label>${label}<select name="g-${k}"><option value="">全部</option>${[...new Set(edges.map(d=>d[k]).filter(Boolean))].map(x=>`<option>${esc(x)}</option>`).join("")}</select></label>`).join("")}
   <label>版本 / 仓库 / 技术<input id="edgeQuery" maxlength="180" placeholder="DS1214 950DT 大 EP"></label></div><button class="health-toggle" data-clear-edge>清空条件</button><div id="edgeRows"></div></details>`;
 }
 const versionPattern=/^v?\d+\.\d+\.\d+(?:(?:rc|a|b|\.post|\.dev)\d+)?$/i;
 const versionFields={torchnpu:"npu",torch:"torch",cann:"cann",core:"core","框架":"version",vllmascend:"version",sglang:"version",mindie:"version"};
 const cache=new WeakMap();
 function matchTerm(d,term){
   if(/^(?:a2|a3|950pr|950dt|950)$/.test(term))return term==="950"?d.device?.startsWith("950"):norm(d.device)===term;
   if(term==="pd")return d.mode===pd;
   if(/^(?:m?x?fp[48]|bf16|fp16|int[48]|w[48]a[48](?:c8)?)$/.test(term))
     return String(d.precision||"").toLowerCase().split(/[^a-z0-9]+/).includes(term);
   if(term==="vllmascend"||term==="sglang")return norm(d.engine)===term;
   const [field,number]=term.split(":");
   if((number&&Object.hasOwn(versionFields,field))||versionPattern.test(term)){
     if(number&&["vllmascend","sglang","mindie"].includes(field)&&!norm(d.engine).startsWith(field))return false;
     const values=number?[versionFields[field]]:["version","core","npu","torch","cann"];
     return values.some(k=>{
       const versions=String(d[k]||"").toLowerCase().match(/\bv?\d+\.\d+\.\d+(?:(?:rc|a|b|\.post|\.dev)\d+)?(?![a-z0-9]|\.(?:\d|post|dev))/g)||[];
       return versions.some(v=>v.replace(/^v/,"")===(number||term).replace(/^v/,""));
     });
   }
   if(!cache.has(d))cache.set(d,norm([d.model,d.model.endsWith("1214")?"ds1214":d.model.endsWith("1017")?"ds1017":"",d.engine,d.device,d.mode,d.precision,d.version,d.core,d.npu,d.torch,d.cann,d.label,d.topology,d.weight,d.decode,d.pool?"KV Cache Memcache":"",d.poolRule,d.id?.startsWith("q4-")||d.id?.startsWith("cook-q4-")?"MTP":""].join("|")));
   return cache.get(d).includes(norm(term));
 }
 function match(){
   const root=document.querySelector("#compat");
   const terms=root.querySelector("input").value.slice(0,180).normalize("NFKC").toLowerCase()
     .replace(/(?:大|宽|wide)\s*ep/g,"wideep").replace(/pd\s*分离/g,"pd").replace(/vllm[-_ ]+ascend/g,"vllmascend")
     .replace(/torch[-_ ]npu/g,"torchnpu").replace(/(torchnpu|torch|cann|vllmascend|sglang|mindie|core|框架)\s*[:=]?\s*(?=v?\d+\.\d+\.\d+)/g,"$1:")
     .split(/[\s,，、]+/).filter(Boolean);
   const filters=fields.map(([k])=>[k,root.querySelector("[name=g-"+k+"]").value]).filter(([,v])=>v);
   const rows=edges.filter(d=>filters.every(([k,value])=>d[k]===value)&&(!terms.length||terms.every(test=>matchTerm(d,test))));
   root.querySelector("#edgeRows").innerHTML=`<p>${rows.length?rows.length+" 条证据 · 同一硬件可有多套配置":"未知 · 未找到该组合的直接证据，不代表不支持"}</p>`+rows.map(d=>`<article class="kb-card"><b>${esc([d.model,d.device,d.engine,d.mode,d.label].filter(Boolean).join(" · "))}</b>
    <p>${esc(d.status)} · ${esc(d.precision?weight(d):"权重未知")}${d.decode?" · D "+esc(d.decode.split("/").pop()):""}<br>框架 ${esc(d.version||"未知")} · vLLM 核心 ${esc(d.core||"未知")} · CANN ${esc(d.cann||"未知")} · torch ${esc(d.torch||"未知")} · torch-npu ${esc(d.npu||"未知")}</p>
    <p>${esc(d.topology||"")} ${esc(d.note||"")}</p>${refLink(d.url,"原始证据")} ${d.constraint?refLink(d.constraint,"版本限制"):""} ${d.pool?refLink(d.pool,"KV Cache 池化变体")+" "+esc(d.poolRule):""} ${d.weight?refLink(d.weight,"权重"):""} ${d.i!=null?`<button class="health-toggle" data-edge="${d.i}">按此配置核算资源</button>`:""}</article>`).join("");
 }
 document.addEventListener("toggle",e=>{if(e.target.id==="compat"&&e.target.open)match()},true);
 document.addEventListener("input",e=>{if(e.target.closest("#compat"))match()});
 document.addEventListener("click",e=>{
   if(e.target.closest("[data-clear-edge]")){document.querySelectorAll("#compat input,#compat select").forEach(t=>t.value="");match()}
   const a=e.target.closest("[data-edge]");if(!a)return;
   const d=choices[+a.dataset.edge],f=document.querySelector("#fitFields");
   for(const k of ["model","device","engine","mode","weight","version"]){
     const el=f.querySelector("[name="+k+"]");el.value=k==="weight"?weight(d):k==="version"?d.tag||"":d[k];el.dispatchEvent(new Event("input",{bubbles:true}));
   }
   f.scrollIntoView({block:"center"});
 });
 return {graph,source};
};
