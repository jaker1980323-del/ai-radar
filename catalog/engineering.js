window.radarEngineering=({weight,esc,refLink,choices,recipe,pick,faults,DATA})=>{
 const gh="https://github.com/",v=gh+"vllm-project/vllm-ascend/",src=v+"blob/27658d855e52396f106c635c2347bd3b51dafa8a/",sg=gh+"sgl-project/sglang/blob/1a2aede72951529063e3f5aff4540892108dbd1b/",motor=gh+"Ascend/MindIE-Motor/",mb="e0ec2b038e0b226836d53ff092229d320507716c";
 const model=src+"docs/source/tutorials/models/",release=src+"docs/source/user_guide/release_notes.md";
 const qdt="https://github.com/vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/tutorials/models/Qwen4-35B-A3B.md";
 const endpoint={id:"fix-endpoint",fault:true,title:"HIXL · No endpoint edges generated",scope:"Qwen4-35B-A3B · 950DT 单机 1P1D · 单设备进程隔离",state:"官方教程 c2a3e11，适用镜像需另核",steps:"先确认 HIXL 自动发现是否受进程隔离影响，再核对主机端点文件、容器 /etc/hixlep 挂载与 kv_connector_extra_config 中 ascend_local_comm_res_path。不要直接套用其他机器的端点文件。",url:qdt+"#L706"};
 const refs={qdt:qdt+"#L694",qmx:qdt+"#L294",matrix:gh+'Ascend/pytorch/blob/f9958b21aa1c31383be44f345330658e2ecd2ee8/COMPATIBILITY.md#L29',thinking:v+"pull/13146",motor:motor+"blob/"+mb+"/model_configs/vllm/models/glm_5.3_flash/A2/user_config.json",ds:model+"DeepSeek-V4.1-Flash.md#L56",wide:model+"DeepSeek-V4.1-Flash.md#L1260",glm:src+"recipes/overlays/zai-org/GLM-5.3-Flash.yaml#L21",qwen:src+"recipes/overlays/Qwen/Qwen4-35B-A3B.yaml#L973"};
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
 const kvGuide=gh+"vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/developer_guide/performance_and_debug/kv_cache_pool_troubleshooting.md#L";
 const pool=[
   ["mmc",90,"MMC_LOCAL_CONFIG_PATH is not set · rc=-3000","MemCache · LocalService","本地配置未加载","核对实际 worker 环境中的 MMC_LOCAL_CONFIG_PATH 和 mmc-local.conf 字段，确认配置与容器挂载一致。",/MMC_LOCAL_CONFIG_PATH is not set|Invalid key <ock\.mmc\.log_path>/i],
   ["qos",91,"kv_connector_extra_config.qos_priority must be an integer in [0, 7]","KV Connector · 参数解析","优先级类型或取值异常","检查 kv_connector_extra_config 中的 qos_priority 是否为 0–7 的整数。不要把字符串当成整数。",/qos_priority must be an integer in \[0,\s*7\]/i],
   ["protocol",96,"protocol_desc conflicts with InterconType · 503900","Mooncake / HIXL · CANN plog","传输协议声明和互联类型冲突","检查两端 ASCEND_GLOBAL_RESOURCE_CONFIG 与实际互联类型，先确认冲突所在 rank。",/protocol_desc=.*conflicts with InterconType=/i],
   ["handshake",97,"SocketHandShakePlugin · Connection refused [111]","Mooncake TransferEngine · RPC","对端拒绝连接","核对对端 RPC 地址、监听端口、HCCL_IF_IP 和网络访问规则。区分连接拒绝与等待超时。",/SocketHandShakePlugin.*Connection refused/i],
   ["engine",99,"TransferEngine initialization previously failed","Mooncake · 初始化","可能是先前失败的连带症状","向前定位首次初始化异常，保留首次错误和时间戳。修正根因后再评估重启。",/TransferEngine initialization previously failed/i],
   ["capacity",100,"MMC_NOT_ENOUGH_MEMORY (-3016) · insufficient space rc=-200","KV 池 · 元数据与存储容量","外部池容量不足，不能直接归因于 NPU 显存","核对 Master 的 /metrics/summary 或 MetaService 的 /metrics，区分池可用空间和设备 HBM。",/MMC_NOT_ENOUGH_MEMORY|insufficient space.*rc\s*=\s*-200\b/i],
   ["buffer",101,"FileStorage::AllocateBatch · BUFFER_OVERFLOW (-10)","Mooncake · Offload","本地卸载缓冲区可能不足","在客户端日志核对分配批次和 MOONCAKE_OFFLOAD_LOCAL_BUFFER_SIZE_BYTES，检查是否有足够主机内存。",/FileStorage::AllocateBatch.*BUFFER_OVERFLOW|BUFFER_OVERFLOW.*FileStorage::AllocateBatch/i],
   ["heartbeat",102,"OffloadObjectHeartbeat failed · SEGMENT_NOT_FOUND (-101)","Mooncake · 客户端心跳","分段注册可能过期","查 mooncake_master 的 client_ttl 与 enable_cpu_binding，对齐服务端和客户端心跳时间。",/OffloadObjectHeartbeat failed.*SEGMENT_NOT_FOUND/i],
   ["hybm",104,"507018 HybmBatchWrite · 107020 HYBM NOTIFY_WAIT","MemFabric · CANN plog","写入或通知等待异常","对照主机 plog 和 device_fw.log 的首次错误，核查 MemFabric 内核与设备状态。",/\b507018\b.*HybmBatchWrite|HybmBatchWrite.*\b507018\b|\b107020\b.*HYBM/i],
   ["hixl",105,"507046 / 103901 · HIXL NOTIFY_WAIT","HIXL · CANN plog","传输等待超时","对齐两端 plog 和设备日志，核对超时设置及 PFC、DSCP。仅凭数值不能确定故障链路。",/\b(?:507046|103901)\b.*HIXL|HIXL.*\b(?:507046|103901)\b/i]
 ].map(([id,line,title,scope,reason,steps,pattern])=>({id:"fix-pool-"+id,title,scope,reason,steps,pattern,url:kvGuide+line,state:"官方排障指南 · c2a3e11 · 发行版范围未知",fault:true}));
 function diagnose(s){
   if(!s.trim()||s.length>131072)return "请提供不超过 128 Ki 字符的脱敏日志。";
   const list=[];
   function hit(id,signal,reason,exact){
     const d=faults.find(f=>f.id==="fix-"+id);
     list.push({exact,html:`<article class="kb-card"><b>${exact?"特征命中":"待核实"} · ${signal}</b>
       <p>可能原因　${reason}</p><p>核查　${esc(d.steps)}</p><p>来源限定　${esc(d.scope)} · ${esc(d.state)} · 修复发行版本未知</p>${refLink(d.url,"上游记录")} ${id==="thinking"?thinkLinks():""}</article>`});
   }
   if(/No endpoint edges generated/i.test(s))hit("endpoint","HIXL · No endpoint edges generated","端点自动发现可能受进程隔离影响。",/HIXL/i.test(s));
   for(const d of pool)if(d.pattern.test(s))hit(d.id.slice(4),d.title,d.reason,true);
   if(/external_prefix_cache_hits_total/i.test(s)&&!/external_prefix_cache_hits_total[^\n]*\s[1-9]\d*(?:\.\d+)?\s*$/im.test(s))
     list.push({exact:false,html:'<article class="kb-card"><b>待核实 · 外部前缀缓存命中</b><p>单次读数无法确定命中率。确认池中已写入同前缀的键，排除本地 HBM 命中。对照重复请求前后计数增量，再查 PYTHONHASHSEED、lcm_block_size 与 KV 事件。</p>'+refLink(kvGuide+103,"官方排查步骤")+'</article>'});
   s=s.replace(/^\s*(?:export\s+)?HCCL_(?:CONNECT|EXEC)_TIMEOUT\s*=\s*["']?\d+["']?\s*(?:#.*)?$/gim,"");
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
 return {extend,box,audit,pool,endpoint,thinking,thinkLinks,stack:window.radarStack({DATA,esc,refLink,src,v,release})};
};
