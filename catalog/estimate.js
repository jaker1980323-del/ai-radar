// All prices and unmeasured capacities are explicit user assumptions.
window.radarEstimate=(benchmarks,source,esc,refLink)=>{
 const trials=[["eager",270.07,34.30],["graph",279.56,33.07]].map(([type,t,p])=>({
   model:"DeepSeek-V4.1-Flash-1017-HW-W8A8",scenario:"DSpark Draft "+type+" · 3 轮中位数",framework:"vLLM Ascend",hardware:"A3（16 逻辑设备）",cards:8,
   precision:"W8A8 · 20261020_01",input:128,output:100,concurrency:10,mode:"混部 DP4/TP4",dataset:"每轮 256 请求，输入为目标长度，5 个推测 token，关闭前缀缓存",throughput:t+" tok/s",tpot:p+" ms",url:source+"#L4069"}));
 const measured=[...trials,...benchmarks.filter(x=>x.throughput&&x.cards&&x.input&&x.output)];
 const num=(k,label,val="",min=0)=>`<label>${label}<input type="number" min="${min}" step="any" data-val="${k}" value="${val}" placeholder="未知"></label>`;
 function form(cards){
   return `<details class="intel-box radar-tool" id="costPanel"><summary style="cursor:pointer"><b>容量与成本试算</b> · 显存下限 / 单卡吞吐 / 百万 token</summary>
   <p>独立假设，未从模型名推算参数。MoE 填总驻留参数，混合精度填平均位数。KV 按全模型每 token 有效字节数填写，含压缩、KV 精度和缓存命中影响。</p>
   <div class="tool-fields"><label>吞吐依据<select id="basis"><option value="">手动假设 · 未实测</option>${measured.map((x,i)=>`<option value="${i}">${esc(x.model+" · "+x.scenario)}</option>`).join("")}</select></label>
   ${num("params","驻留参数量（十亿）")}${num("bits","权重位数")}${num("kv","KV 字节 / token")}${num("cap","每卡 GiB")}${num("reserve","每卡预留 GiB")}${num("input","输入长度",2048)}${num("output","输出长度",512)}${num("conc","并发",1)}${num("cards","计费物理卡",cards)}${num("rate","集群输出 token/s")}${num("price","每卡每小时价格")}
   <label>币种<select data-val="currency"><option>CNY</option><option>USD</option><option>EUR</option></select></label>
   <label>报价日期<input type="date" data-val="date"></label></div>
   <div id="estimateOut" aria-live="polite"></div>
   <p>容量下限 = 向上取整〔(权重 + 峰值 KV) ÷ 每卡可用容量〕。假设均匀切分，不计复制、碎片与卸载，预留需覆盖图和工作区。PD 请分角色估算，不能替代上游最小拓扑。成本按持续满负载整组卡时费折算，不含主机与网络。合计口径假设每请求均达到填写长度。</p></details>`;
 }
 function update(root,reset){
   const el=k=>root.querySelector("[data-val="+k+"]"),id=root.querySelector("#basis").value,x=measured[id];
   if(reset)for(const k of ["input","output","conc","cards","rate"]){
     el(k).value=x?({rate:parseFloat(x.throughput),conc:x.concurrency,...x})[k]:"";
     el(k).disabled=!!x;
   }
   const n=k=>el(k).value===""?NaN:Number(el(k).value),fmt=v=>Number.isFinite(v)?v.toLocaleString("zh-CN",{maximumFractionDigits:5}):"未知";
   const [p,b,kv,cap,res,i,o,c,a,t,h]=["params","bits","kv","cap","reserve","input","output","conc","cards","rate","price"].map(n);
   const lengths=[i,o,c].every(Number.isSafeInteger)&&i>=0&&o>0&&c>0;
   const w=p>0&&b>0?p*1e9*b/8/2**30:NaN,k=kv>=0&&lengths?(i+o)*c*kv/2**30:NaN;
   const min=cap>res&&res>=0?Math.ceil((w+k)/(cap-res)):NaN;
   const rate=Number.isSafeInteger(a)&&a>0&&t>0?t/a:NaN,price=h>=0&&el("date").value&&lengths?h*1e6/3600/rate:NaN;
   root.querySelector("#estimateOut").innerHTML=`<article class="kb-card"><b>理论下限 · ${fmt(min)} 卡</b>　权重 ${fmt(w)} GiB · KV ${fmt(k)} GiB ${min>a?" · 当前卡数不足":""}
    <p>${x?refLink(x.url,"上游公开测试")+" · "+esc([x.hardware,x.precision,x.framework,x.version,x.mode,x.dataset,x.scenario].filter(Boolean).join(" / "))+" · 测试日期未知，条件锁定，修改请切手动":"手动假设"} · 本站未实测</p>
    <b>单卡平均输出 ${fmt(rate)} token/s</b> · 集群吞吐 ÷ 卡数，非单卡独立测试
    <p>估算 ${el("currency").value} / 百万输出 token　${fmt(price)}　／　百万输入输出合计　${fmt(price*o/(i+o))}</p>
    <small>缺失或无效项显示未知，需提供价格、日期和有效负载。切换实测不会代填权重和 KV。不同条件不排名。A3 公开记录按每张物理卡 2 个逻辑设备换算，需核对实际硬件。</small></article>`;
 }
 document.addEventListener("toggle",e=>{if(e.target.id==="costPanel"&&e.target.open)update(e.target,false)},true);
 document.addEventListener("input",e=>{const root=e.target.closest("#costPanel");if(root)update(root,e.target.id==="basis")});
 return {form,trials};
};
