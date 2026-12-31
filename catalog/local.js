// Bounded data-only parser. No shell, YAML object construction, DOM echo, storage or network.
window.radarLocal=(()=>{
 const norm=x=>String(x).replace(/^--?/,"").replaceAll("-","_").toLowerCase();
 const aliases={vllm_kv_cache_layout:"layout",kv_cache_dtype:"kvtype",cann_version:'cann',torch_version:'torch',torch_npu_version:'torch_npu',tensor_parallel_size:"tp",tp_size:"tp",data_parallel_size:"dp",dp_size:"dp",expert_parallel_size:"ep",ep_size:"ep",pipeline_parallel_size:"pp",pp_size:"pp",prefill_context_parallel_size:"pcp",enable_expert_parallel:"expert",num_speculative_tokens:"draft",thinking_token_budget:"budget",model_path:"model",hardware_type:"device",vllm_ascend_version:"version",engine_type:"engine",kv_role:"role",disaggregation_mode:"role",gpu_memory_utilization:"util",num_instances:"instances",ascend_rt_visible_devices:"devices"};
 const keys="layout kvtype cann torch torch_npu tp dp ep pp pcp role model device engine version draft budget expert quantization mode mtp method block_size instances pods npu cards nodes devices util max_model_len max_num_seqs dtype".split(" ");
 const role=x=>/^(p|prefill|kv_producer)$/i.test(x)?"P":/^(d|decode|kv_consumer)$/i.test(x)?"D":"";
 const container=/^(?:motor_(?:deploy|engine_\w+)_config|engine_config|speculative_config|kv_transfer_config|config|p|d|prefill|decode|roles|deployments|sampling_params|extra_body|vllm)$/i;
 function parse(raw){
   const rows=[],issues=[],meta=Object.create(null);
   let unknown=0,motor=false,uncertain=false;
   const dimensions=["tp","dp","ep","pp","pcp","instances","pods","npu","nodes","cards","role","engine","device"];
   function decode(text){
     // JSON.parse keeps the last duplicate key. Detect ambiguity before resource arithmetic.
     const stack=[];
     for(const match of text.matchAll(/"(?:[^"\\]|\\.)*"\s*:?|[{}]/g)){
       const token=match[0];
       if(token==="{")stack.push(new Set());
       else if(token==="}")stack.pop();
       else if(token.endsWith(":")&&stack.length){
         const name=JSON.parse(token.slice(0,-1));
         if(stack.at(-1).has(name))uncertain=true;
         stack.at(-1).add(name);
       }
     }
     return JSON.parse(text);
   }
   const warn=(level,msg)=>issues.push([level,msg]);
   function group(r=""){
     const o=Object.create(null);if(r)o.role=r;rows.push(o);return o;
   }
   function add(o,k,v){
     k=norm(k);if(Object.hasOwn(aliases,k))k=aliases[k];
     if(typeof v==="string")v=v.trim().replace(/^(['"])(.*)\1$/,"$2");
     if((typeof v==="string"&&/[\x60$<>]/.test(v))||v==null){
       if(dimensions.includes(k)||/_pod_npu_num|_instances_num|_instance_pod_num/.test(k))uncertain=true;
       unknown++;return
     }
     if(typeof v==="string"&&v.startsWith("{")&&["speculative_config","kv_transfer_config","config"].includes(k)){
       try{walk(decode(v),o,1);return}catch{unknown++;return}
     }
     const pair=k.match(/^(?:single_)?([pd])_(instances_num|instance_pod_num|pod_npu_num)$/);
     if(pair){
       motor=true;
       o=rows.find(x=>x.role===pair[1].toUpperCase())||group(pair[1].toUpperCase());
       k=({instances_num:"instances",instance_pod_num:"pods",pod_npu_num:"npu"})[pair[2]];
     }
     if(!keys.includes(k)){unknown++;return}
     if(k==="role")v=role(v)||v;
     if(k==="version"&&motor&&/^v?2\.0$/.test(v))return;
     if(Object.hasOwn(o,k)&&String(o[k])!==String(v)){
       warn("错误",k+" 在同一段有不同取值，无法唯一解释");
       if(dimensions.includes(k))uncertain=true;
     }
     o[k]=v;
   }
   function child(k,o){
     const name=norm(k);
     if(name.startsWith("motor_"))motor=true;
     const r=role(name)||role(name.match(/^motor_engine_(prefill|decode)_config$/)?.[1]);
     if(r)return rows.find(x=>x.role===r)||group(r);
     if(name==="motor_deploy_config")return meta;
     return o;
   }
   function walk(obj,o,n){
     if(n>12||rows.length>64)throw Error();
     if(Array.isArray(obj)){for(const x of obj)if(x&&typeof x==="object")walk(x,group(),n+1);else unknown++;return}
     for(const [k,v] of Object.entries(obj)){
       if(v&&typeof v==="object"){
         if(container.test(norm(k)))walk(v,child(k,o),n+1);
         else unknown++;
       }
       else add(o,k,v);
     }
   }
   const text=raw.trim();
   if(!text||text.length>65536)throw Error();
   const root=group();
   if(/^[{[]/.test(text)){
     walk(decode(text),root,0);
   }else if(/^\s*(?:[\w.-]+\s*:|-\s+\w+\s*:)/m.test(text)&&!/(?:vllm\s+serve|--[\w-]+\s)/.test(text)){
     const stack=[[-1,root]];
     for(const line of text.split(/\r?\n/)){
       if(!line.trim()||line.trim().startsWith("#"))continue;
       const m=line.match(/^( *)(-\s+)?([\w.-]+)\s*:\s*(.*)$/);
       if(!m||/^[!&*|>]/.test(m[4])){unknown++;continue}
       const depth=m[1].length;
       while(stack.at(-1)[0]>=depth)stack.pop();
       if(stack.length>12)throw Error();
       if(!stack.at(-1)[1]||(!m[4]&&!container.test(norm(m[3])))){unknown++;stack.push([depth,null]);continue}
       if(m[2])stack.push([depth,group()]);
       const o=stack.at(-1)[1];
       if(m[4])add(o,m[3],m[4].replace(/\s+#.*$/,""));else stack.push([depth+(m[2]?1:0),child(m[3],o)]);
     }
   }else{
     const env=Object.create(null);
     for(const line of text.replace(/\\\r?\n/g," ").split(/\r?\n/)){
       if(!line.trim()||line.trim().startsWith("#"))continue;
       if(/[\x60;|&]|\$\(/.test(line)){unknown++;uncertain=true;continue}
       const tokens=line.match(/(?:[^\s"']+|"[^"]*"|'[^']*')+/g)||[];
       if(tokens.length>2000||line.length>12000)throw Error();
       if(tokens[0]==="export"&&tokens[1]?.startsWith("VLLM_KV_CACHE_LAYOUT=")&&tokens.length===2){
         delete env.layout;add(env,"layout",tokens[1].split("=")[1]);continue
       }
       const o=group();
       if(env.layout&&tokens.includes("serve"))o.layout=env.layout;
       for(let j=0;j<tokens.length;j++){
         let tok=tokens[j];
         if(tok.startsWith("#"))break;
         if(tok==="serve"&&tokens[j+1]&&!tokens[j+1].startsWith("-")){add(o,"model",tokens[++j]);continue}
         if(!tok.startsWith("-")&&!tok.includes("=")){if(!/^(vllm|python3?|sglang\.launch_server|export)$/.test(tok))unknown++;continue}
         const eq=tok.indexOf("="),k=eq<0?tok:tok.slice(0,eq);
         const val=eq>=0?tok.slice(eq+1):tokens[j+1]&&!/^--|^-[a-z]/i.test(tokens[j+1])?tokens[++j]:true;
         if(k==="ASCEND_RT_VISIBLE_DEVICES")add(meta,k,val);else add(o,k,val);
       }
     }
   }
   if(rows.length>64)throw Error();
   if(motor&&/^v?2\.0$/.test(root.version))delete root.version;
   const active=rows.filter(o=>Object.keys(o).length);
   if(active.length>1&&!root.role&&Object.keys(root).every(k=>["model","cann","torch","torch_npu","version","device","mode","engine","budget","quantization"].includes(k))){
     Object.assign(meta,root);if(active.includes(root))active.splice(active.indexOf(root),1);
   }
   return {active,unknown,issues,meta,motor,uncertain};
 }
 function check(raw,pick){
   let parsed;
   try{parsed=parse(raw)}catch{return [["未知","请输入有效的 JSON、缩进 YAML 或静态命令，最多 64 KiB、64 段、12 层。"]]}
   const {active,issues,meta,motor,unknown}=parsed;
   const put=(level,msg,ref="")=>issues.push([level,msg,ref]);
   if(unknown||!active.length)put("未知","存在未识别字段、变量、脚本语句或占位符，已跳过。仅对列出的静态字段判断。");
   if(parsed.uncertain){
     put("未知","并行或资源字段含动态值、重复键或复杂语句，无法唯一确定拓扑。请展开变量、消除重复后再核算。");
     return issues;
   }
   const roles=new Set(active.map(x=>x.role).filter(Boolean));
   const split=roles.has("P")||roles.has("D");
   if(split&&/混部|mixed|colocat/i.test(pick.mode))put("风险","检测到 P/D 角色，与当前混部选型不同。");
   if(split&&(!roles.has("P")||!roles.has("D")))put("未知","只提供了单侧配置，无法校验完整 PD 拓扑。");
   if(!split&&pick.mode==="PD 分离")put("未知","缺少显式 P / D 角色，不会把单段命令推断为完整 PD。");
   let total=0,complete=true,wide=false,physical=0,declaredNodes=0;
   const enabled=x=>/^(true|1|yes|mtp)$/i.test(String(x));
   const pos=x=>/^[1-9]\d{0,8}$/.test(String(x));
   for(const [j,row] of active.entries()){
     const x={...meta,...row},name=(x.role==="P"?"Prefill":x.role==="D"?"Decode":"段 "+(j+1))+" · ";
     const out=(l,t,ref)=>put(l,name+t,ref);
     const checkpoint=String(x.model||"").split("/").pop().toLowerCase();
     const explicitQwen=pick.model==="Qwen4-35B-A3B"&&pick.device==="950DT"&&checkpoint==="qwen4-35b-a3b-w4a8c8-mxfp"&&pick.weight==="不限";
     const mismatch=!explicitQwen&&checkpoint&&checkpoint!==pick.model.toLowerCase()&&checkpoint!==pick.weight?.split("/").pop().toLowerCase();
     if(mismatch)out("未知","模型标识与选型未对齐，不套用模型约束。");
     if(x.device&&!String(x.device).toLowerCase().includes(pick.device.toLowerCase()))out("风险","配置硬件与选型不同，先确认物理卡与逻辑设备口径。");
     if(x.role&&!role(x.role))out("未知","角色未识别，仅识别 P、D、prefill 和 decode。");
     if(x.role&&/混部|mixed|colocat/i.test(x.mode))out("错误","混部声明与分离角色冲突。");
     if(x.version&&pick.version&&String(x.version).replace(/^v/,"")!==pick.version.replace(/^v/,""))out("风险","声明版本不同于选型，不能沿用目标配置。");
     if(x.torch_npu||x.cann||x.torch){
       const options=(window.RADAR_PAIRS||[]).filter(r=>r[0]===String(x.torch_npu));
       if(!options.length||!x.torch||!x.cann)out("未知","缺精确三元组或矩阵未收录该 torch-npu。","matrix");
       else if(options.some(r=>r[1]===String(x.torch)&&r[2]===String(x.cann)))out("核算","torch-npu / torch / CANN 命中配套表，框架需独立验证。","matrix");
       else out("风险","与收录的 torch-npu 配套不同，请核对 torch / CANN "+options.map(r=>r[1]+" / "+r[2]).join("、")+"。","matrix");
     }
     if(x.util!=null&&!(+x.util>0&&+x.util<=1))out("错误","显存比例应在 (0, 1] 内。");
     if(x.budget!=null&&!/^\d+$/.test(String(x.budget)))out("未知","推理预算不是普通非负整数，请按当前请求接口核对。");
     if(x.version&&!pick.version)out("未知","配置声明了版本，选型未锁定版本。请在上游动态核对版本配套。");
     if(x.method==="mtp"||enabled(x.mtp)){
       if(x.budget!=null)out("风险","MTP 与 thinking_token_budget 同时声明，核查预算是否在推测路径生效。不是通用互斥关系。","thinking");
       if(!x.draft)out("未知","MTP 未给出正数草稿长度，核对模型默认值。");
     }
     const invalid=["tp","dp","ep","pp","pcp","instances","pods","npu","cards","nodes","draft","block_size","max_model_len","max_num_seqs"].filter(k=>x[k]!=null&&!pos(x[k]));
     if(invalid.length){out("错误",invalid.join("、")+" 需为正整数，超大数值超出检查范围。");complete=false;continue}
     const tp=+(x.tp||1),dp=+(x.dp||1),pp=+(x.pp||1),pcp=+(x.pcp||1);
     const ranks=tp*dp*pp*pcp;
     if(x.nodes)declaredNodes+=Number(x.nodes);
     if(!Number.isSafeInteger(ranks)){out("未知","并行规模超出安全计算范围。");complete=false;continue}
     const vllm=/^vllm(?:[ _-]?ascend)?$/i.test(x.engine||pick.engine);
     const pods=+x.pods*(+x.npu);
     const allocation=pods*+(x.instances||1);
     const aligned=!mismatch&&(!x.device||String(x.device).toLowerCase()===pick.device.toLowerCase())&&vllm;
     const qdt=aligned&&pick.model==="Qwen4-35B-A3B"&&pick.device==="950DT"&&pick.engine==="vLLM Ascend"&&
       (checkpoint==="qwen4-35b-a3b-w4a8c8-mxfp"||pick.weight?.startsWith("W4A8C8-MXFP"));
     if(qdt){
       const kind=split?"qdt":"qmx";
       if((x.method==="mtp"||enabled(x.mtp))&&pos(x.draft)&&+x.draft!==(split?2:3)&&(split||pick.mode==="混部"))
         out("风险","与 950DT W4A8C8-MXFP 示例的 MTP 草稿数不同。混部 3，普通和池化 PD 两侧各 2。仅限该示例。",kind);
       if(x.kvtype&&String(x.kvtype).toLowerCase()!=="mxfp8")out("风险","示例使用 MXFP8 KV。请分别核对权重格式与 KV 类型。",kind);
       if(x.layout&&String(x.layout).toUpperCase()!=="LBHNC")out("风险","新版示例使用 LBHNC，早期 RC1 需核实 BLHNC 与镜像限制。",kind);
     }
     const ds=aligned&&pick.model==="DeepSeek-V4.1-Flash-1214"&&pick.device==="950DT"&&pick.engine==="vLLM Ascend";
     if(x.ep>1&&String(x.expert)==="false")out("风险","EP 大于 1 但显式关闭专家并行，检查实际后端。");
     if(ds&&split&&role(x.role)){
       const large=x.role==="D"&&dp===16;
       if(large)wide=true;
       const expected=large?16:8;
       if(tp!==1||dp!==expected||pp!==1||pcp!==1||x.ep&&+x.ep!==expected||String(x.expert)==="false")
         out("风险","偏离 DS1214 普通或 Wide EP 参考。P 固定 DP8/TP1/EP8，D 可为 DP8 或 DP16，保持 TP1，EP 与 DP 一致。","wide");
       if(!x.ep&&!enabled(x.expert))out("未知","未明确开启专家并行。","wide");
       if(x.nodes&&+x.nodes!==(large?2:1))out("风险","角色节点数与上游示例不同。","wide");
     }
     if(aligned&&pick.engine==="vLLM Ascend"&&pick.model==="GLM-5.3-Flash"&&pick.device==="950PR"&&pick.weight.startsWith("原生 FP8")){
       if(x.block_size&&+x.block_size!==512||x.quantization==="ascend"||enabled(x.expert)||x.ep>1)out("错误","与 950PR 原生 FP8 预设冲突，block size 512，禁用 EP，不传 ascend 量化。仅此预设。","glm");
     }
     if(aligned&&pick.model==="Qwen4-35B-A3B"&&pick.device==="A2"&&pick.weight.startsWith("BF16")&&x.quantization==="ascend"&&pick.engine==="vLLM Ascend")out("风险","BF16 原始权重与此量化参数不符，核对实际加载器。","qwen");
     if(x.quantization)out("未知","无法从参数验证权重文件与量化描述是否配套。");
     if(x.devices&&active.length===1&&+x.nodes===1&&vllm&&ranks>String(x.devices).split(",").length)out("风险","单节点可见设备少于所需 rank，核对进程范围。");
     if(!vllm||(!x.tp&&!x.dp&&!x.pp&&!x.pcp)){out("未知","后端或并行信息不足，不套用 vLLM 的 rank 公式。");if(!allocation)complete=false}
     else{
       out("核算","按 vLLM TP × DP × PP × PCP = "+ranks+" 个逻辑 rank / 实例，省略维度暂按 1，EP 不重复乘。","ds");
       if(pods&&ranks>pods)out("错误","每实例 Pod 仅提供 "+pods+" 个 NPU，少于并行需求。","motor");
     }
     if(allocation)out("核算","实例 × Pod × 每 Pod NPU = "+allocation+" 个逻辑设备。","motor");
     else if(motor){out("未知","缺实例 Pod 或 NPU 配额。");complete=false}
     const used=allocation||(vllm?ranks*+(x.instances||1):0);
     if(x.cards&&+x.cards*(pick.device==="A3"?2:1)<used)out("风险","本段声明的卡数不足。");
     if(x.device&&!String(x.device).toLowerCase().includes(pick.device.toLowerCase()))complete=false;
     physical+=Math.ceil(used/(pick.device==="A3"?2:1));
     total+=used;
   }
   if(split&&active.length===2&&roles.has("P")&&roles.has("D")){
     const [a,b]=active;
     for(const [key,label] of [["layout","KV 布局"],["kvtype","KV 数据类型"]]){
       if(a[key]&&b[key]&&String(a[key]).toLowerCase()!==String(b[key]).toLowerCase())put("风险","P/D 两端"+label+"声明不同，需核对连接器与转换能力。");
       if(Boolean(a[key])!==Boolean(b[key]))put("未知","仅单侧声明"+label+"，无法确认两端一致。");
     }
   }
   if(split&&roles.size!==active.length||!split&&active.length>1){complete=false;put("未知","多个进程的资源是否重叠不明，不合计。")}
   if(total&&complete&&Number.isSafeInteger(total)&&pos(pick.cards)){
     const cards=physical;
     put(cards>+pick.cards?"错误":"核算","独占合计 "+total+" 个逻辑设备，折合 "+cards+" 卡，预算 "+Number(pick.cards)+" 卡。A3 暂按 2 个逻辑设备/卡，需核实映射。");
   }
   if(pos(pick.nodes)&&active.some(x=>+x.nodes>+pick.nodes))
     put("错误","单段声明所需节点数超过可用 "+Number(pick.nodes)+" 台。");
   else if(split&&roles.size===2&&active.length===2&&pos(pick.nodes)&&declaredNodes>+pick.nodes)
     put("风险","P/D 分别独占节点时共需 "+declaredNodes+" 台，超过预算 "+Number(pick.nodes)+" 台。核对节点共享及实际放置。");
   else if(wide&&+pick.nodes<3)put("风险","Wide EP 参考需要 3 台节点，当前预算不足。","wide");
   return issues.length?issues:[["未知","未取得足够约束，不能判断可部署。"]];
 }
 return {check,parse};
})();