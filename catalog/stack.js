window.RADAR_PAIRS=[["2.15.0.post1", "2.15.0", "9.3.0", 29], ["2.14.0.post2", "2.14.0", "9.3.0", 30], ["2.13.0.post2", "2.13.0", "9.3.0", 31], ["2.12.0.post5", "2.12.0", "9.3.0", 32], ["2.11.0.post5", "2.11.0", "9.3.0", 33], ["2.10.0.post9", "2.10.0", "9.3.0", 34], ["2.14.0", "2.14.0", "9.2.0", 35], ["2.13.0", "2.13.0", "9.2.0", 36], ["2.12.0.post3", "2.12.0", "9.2.0", 37], ["2.11.0.post3", "2.11.0", "9.2.0", 38], ["2.10.0.post7", "2.10.0", "9.2.0", 39], ["2.9.0.post9", "2.9.0", "9.2.0", 40], ["2.7.1.post11", "2.7.1", "9.2.0", 41], ["2.12.0", "2.12.0", "9.1.0", 47], ["2.11.0", "2.11.0", "9.1.0", 48], ["2.10.0.post4", "2.10.0", "9.1.0", 49], ["2.9.0.post6", "2.9.0", "9.1.0", 50], ["2.7.1.post8", "2.7.1", "9.1.0", 51], ["2.10.0", "2.10.0", "9.0.0", 52], ["2.9.0.post2", "2.9.0", "9.0.0", 53], ["2.8.0.post4", "2.8.0", "9.0.0", 54], ["2.7.1.post4", "2.7.1", "9.0.0", 55]];
window.radarStack=({DATA,esc,refLink,src,v,release})=>{
 const ops="https://github.com/hicann/ops-transformer/blob/91de0d9959ab57be7fcbef8b0592d16c242c5955/";
 const matrix="https://github.com/Ascend/pytorch/blob/f9958b21aa1c31383be44f345330658e2ecd2ee8/COMPATIBILITY.md";
 const records=[
 ["flash","FlashAttention · FlashAttentionScore","长序列训练的注意力显存压力","A2/A3 训练系列与 950PR/DT；文档明确排除 A2/A3 推理系列。推理应另查 FIA。","固定 batch、头数、掩码及 dtype，对照普通注意力的峰值、耗时和误差。","attention/flash_attention_score"],
 ["fia","FusedInferAttentionScore · FIA","Prefill 与增量注意力路径","A2/A3、950PR/DT，按实际接口核对布局、KV 数据类型和掩码约束。","分别测长输入 TTFT 和单步 Decode TPOT，保持序列长度、头数和分页方式一致。","attention/fused_infer_attention_score"],
 ["moe","MoE · MoeDistributeDispatchV2","专家路由不均或 All-to-All 通信等待","A2、A3、950DT，950PR 未在此表确认。A2 对照配套 CombineV2，勿混接不同代接口。","固定 EP、专家数、top-k、有效 token 和路由分布，观察最慢 rank、收发字节和尾延迟。","mc2/moe_distribute_dispatch_v2"],
 ["gemm","GEMM / AllReduce 通信融合 · MatmulAllReduce","TP 切分后矩阵乘与归约串行","该接口表列 A2、950PR/DT，A3 标为不支持，仅限此算子。A2 注意 MC2 通信域一致。","固定 M/N/K、TP、dtype 和通信域，与独立 matmul + all-reduce 对照端到端耗时、正确性和通信等待。","mc2/matmul_all_reduce"],
 ["quant","量化 · INT4 KV 打包","容量受限的长上下文推理","FIA 的 INT4 伪量化分支。INT32 打包时每个元素含 8 个 INT4，需按布局重算实际存储维度；具体芯片子路径待核。","对照未量化 KV，记录量化尺度、精度回归、长上下文命中率与峰值。","attention/fused_infer_attention_score"],
 ["kv","KV Cache · GatherPaKvCache","分页 KV 非连续读","A2、A3、950PR/DT，检查 block table、序列长度与实际分配的块边界。","固定 block size、并发和有效长度，对比不同碎片率的读带宽与 P95。","attention/gather_pa_kv_cache"],
 ["format","算子格式 · ND / FRACTAL_NZ","首请求转格式与常驻内存","A2 MatmulAllReduce 输入需按接口核对，ND 有二维约束。不要全局强制 NZ。","保持 dtype 和逻辑 shape，分离转置、转格式、预热与稳态 GEMM 时间。","mc2/matmul_all_reduce"],
 ["graph","图模式 · ACLGraph / Npugraph_ex","Decode 形状稳定但提交开销较高","vLLM Ascend 开发分支。候选 FULL_DECODE_ONLY、FULL 或分段捕获，芯片和发行版需查目标镜像。","同一请求集与 eager 对照，分开记录首次编译、重捕次数、峰值显存和稳态 P99。",src+"docs/source/user_guide/feature_guide/graph_mode.md"]
 ].map(([id,title,scope,condition,trial,path])=>({id:"lab-"+id,title,scope,condition,trial,lab:true,url:path.startsWith("https:")?path:ops+path+"/README.md"}));
 const body=x=>`<p>场景　${esc(x.scope)}<br>限制　${esc(x.condition)}<br>验证　${esc(x.trial)}</p>${refLink(x.url,"原始接口和参数约束")} · ${x.id==="lab-graph"?"vLLM Ascend 27658d8":"CANN ops-transformer 91de0d9"} · 具体框架与发布版映射未知`;
 function library(){
   return `<section class="intel-box radar-tool"><h2>算子优化与测量</h2><p>2026-12-31 源码快照。仅列验证方法，未作实测。固定权重、驱动、CANN、框架、卡数、并发和输入输出；记录预热、轮数与分位数。</p>${records.map(x=>`<details class="kb-card"><summary>${esc(x.title)}</summary>${body(x)}<button data-share-hit="${x.id}">复制直达链接</button></details>`).join("")}</section>`;
 }
 const pairs=window.RADAR_PAIRS;
 const rc={
 "0.35.0rc1":["9.3.0_20261203200000","2.13.0","2.13.0.post1+dev20261216",37],
 "0.35.0rc2":["9.3.0_20261222201300","2.13.0+cpu","2.13.0.post1+dev20261216",3]
 };
 const fields=["框架","CANN","PyTorch","torch-npu"];
 const parts=["version","cann","torch","npu"];
 const known=Object.entries(DATA.knowledge?.releases||{}).flatMap(([,r])=>r.url?[{org:r.name,title:r.tag,url:r.url,time:r.published,kind:"发布版"}]:[]);
 const releases=[...(DATA.upstream?.rows||[]).filter(x=>["RC","发布版"].includes(x.kind)),...known];
 const clean=s=>s.trim().replace(/^v(?=\d)/,"");
 const find=(org,s)=>releases.find(x=>x.org===org&&clean(x.title.split("→").at(-1))===s);
 function compare(org,a,b){
   const supported=org==="vLLM Ascend";
   const link=(u,t)=>refLink(u,t);
   const row=(args,name)=>{
     const [tag,cann,torch,npu]=args,entry=tag&&find(org,tag),env=supported&&Object.hasOwn(rc,tag)&&rc[tag];
     const parts=pairs.filter(r=>r[0]===npu);
     const exact=parts.find(r=>r[1]===torch&&r[2]===cann);
     let result=`<b>${name} · ${esc(org+" "+(tag||"版本未知"))}</b><br>`;
     result+=entry?link(entry.url,entry.kind+" · "+String(entry.time).slice(0,10))+" "+esc((entry.note||"").slice(0,280)):env?link(release+"#L"+env[3],"官方 RC 记录"):"未定位该精确发布标签，能力与修复未知";
     if(env){
       const diff=[cann,torch,npu].flatMap((x,i)=>x&&x!==env[i]?[fields[i+1]]:[]);
       result+="<br>参考组合　"+env.slice(0,3).join(" / ")+" · "+link(release+"#L"+env[3],"配套原表");
       result+=diff.length?"<br>风险　"+diff.join("、")+" 与参考版本不同，未证实可替换。":args.every(Boolean)?" · 与该 RC 表一致":" · 部分输入缺失";
     }
     result+="<br>独立软件包矩阵　"+(exact?link(matrix+"#L"+exact[3],"命中精确三元组，未证明框架适配"):parts.length?"未精确命中。参考 "+parts.map(x=>link(matrix+"#L"+x[3],"torch "+x[1]+" / CANN "+x[2])).join(" "):link(matrix,"该组合未知 · 核对官方矩阵"));
     return "<p>"+result+"</p>";
   };
   const delta=fields.flatMap((k,i)=>a[i]&&b[i]&&a[i]!==b[i]?[esc(k+" "+a[i]+" → "+b[i])]:[]);
   let effect="缺完整的跨版本证据。新增、破坏性变化及修复归属未知，不能把已合并 PR 当成已发版。";
   if(supported&&b[0]==="0.35.0rc1"&&a[0]!==b[0])effect=`目标 RC1 记录新增 Qwen4、Hy4-Flash 支持，精确硬件仍看模型指南。A3 AscendStoreConnector 需独立 LocalService；检查旧 Mooncake 连接器弃用和自定义算子改名。${link(release+"#L103","迁移说明")} · ${link(v+"pull/25068","A3 变更")}。不能据此认定任意起点均缺少这些能力。`;
   if(supported&&b[0]==="0.35.0rc2"&&a[0]!==b[0])effect=`RC2 相对 RC1 没有新增模型。CANN 基础镜像变化；检查 Qwen4 变长预填充 OOM、DeepSeek V4.1 首请求 NZ 转换与 36 核 950DT FlashMLA。${link(v+"pull/28269","Qwen4 PR")} · ${link(v+"pull/28575","NZ 修复")} · ${link(v+"pull/27824","FlashMLA PR")}。${a[0]==="0.35.0rc1"?"未确认另有破坏性变化。":"跨版差异不全，另查 "+link(release+"#L103","RC1 破坏性变化与弃用项")+"。"}`;
   const target=find(org,b[0]);
   return `<p>${delta.join(" · ")||"没有可确认的版本差异"}</p>${row(a,"当前")}${row(b,"目标")}<p><b>升级影响</b>　${effect} ${target?.compare&&clean(target.title.split("→")[0])===a[0]?link(target.compare,"这两个版本的差异"):""}</p>
   <p>验证　保留当前镜像，在隔离环境使用相同权重、并行和负载，测首请求、长序列显存、精度和 P95。PD 两侧逐项核对连接器与传输协议。缺少依据时保留原版本或选择矩阵列出的配套包。仅分析，不执行升级。</p>`;
 }
 function panel(){
   return `<section class="intel-box radar-tool"><h2>升级影响分析</h2><p>精确匹配当前快照。独立软件包矩阵节选只核对 torch-npu、PyTorch、CANN。预发行版与通用发行版分开判断。</p>
   <div id="upgrade" class="tool-fields"><label>组件<select id="upOrg">${["vLLM Ascend","vLLM","SGLang","MindIE Motor","CANN / torch-npu"].map(x=>`<option>${x}</option>`).join("")}</select></label>
   ${fields.map((k,i)=>["当前","目标"].map((t,j)=>`<label>${t} ${k}<input id="up${j}${i}" maxlength="72" autocomplete="off" placeholder="${i===0?"如 0.35.0rc2":"精确版本"}"></label>`).join("")).join("")}</div>
   <div class="rank-tools"><button id="upDemo">载入 RC1 → RC2 示例</button><button id="upRun">分析版本差异</button></div><div id="upResult" aria-live="polite" style="overflow-wrap:anywhere"></div></section>`;
 }
 const el=id=>document.getElementById(id);
 document.addEventListener("input",e=>{if(e.target.closest("#upgrade"))el("upResult").replaceChildren()});
 document.addEventListener("click",e=>{
   if(!["upDemo","upRun"].includes(e.target.id))return;
   if(e.target.id==="upDemo"){
     el("upOrg").selectedIndex=0;
     Object.entries(rc).forEach(([tag,r],j)=>[tag,...r.slice(0,3)].forEach((x,i)=>el("up"+j+i).value=x));
   }
   el("upResult").innerHTML=compare(el("upOrg").value,...[0,1].map(j=>parts.map((_,i)=>clean(el("up"+j+i).value))));
 });
 return {library,records,body,panel,compare};
};
