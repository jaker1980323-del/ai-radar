window.radarStatus=({$,DATA,esc,refLink,health,catalog})=>{
  let displayedRefresh=null;
  function drawRefresh(snapshot){
    if(!snapshot?.rows)return;
    displayedRefresh=snapshot;
    const expanded=new Set(Array.from(document.querySelectorAll("#refreshInfo details[open]"),el=>el.dataset.group));
    const names={news:"AI 资讯与热点",signals:"公告与适配矩阵",upstream:"官方 PR、提交与依赖",releases:"稳定版 Release",models:"模型目录与热度",usage:"OpenRouter 用量榜",docs:"部署文档与模板",performance:"推理基准原文",hardware:"硬件资料",links:"部署资料链接"};
    const date=x=>x&&Number.isFinite(Date.parse(x))?new Date(Date.parse(x)+28800000).toISOString().slice(0,16).replace("T"," "):"尚无成功记录";
    const severity=(row,h)=>row.status==="failed"?4:row.status==="review"?3:row.status==="partial"?2:
      !row.success||Date.now()-Date.parse(row.success)>h*3600000+1800000?1:0;
    const line=(row,hours)=>{
      const flag=({ok:"成功",review:"待核实",partial:"部分成功",failed:"失败，沿用旧数据"})[row.status]||"未核实";
      const late=row.success&&Date.now()-Date.parse(row.success)>hours*3600000+1800000;
      return esc(date(row.success)+" · "+flag+(row.status==="failed"&&row.attempt?" · 尝试于 "+date(row.attempt):"")+(late?" · 已过期":"")+(row.detail?" · "+row.detail:""));
    };
    const labels=new Map(health.map(h=>[h.id,h.name]));
    for(const card of catalog.hardware||[])labels.set(card.id,card.name);
    $("#refreshPanel").hidden=false;
    $("#refreshInfo").innerHTML=`<p>北京时间 · 最近检查 ${esc(date(snapshot.checked))}。以下为最近成功检查时间，部分成功可展开查看单源。超出周期 30 分钟标记过期。无内容变化时保留原发布版本。</p>`+
      Object.entries(names).sort(([a],[b])=>severity(snapshot.rows[b]||{},snapshot.intervals[b])-severity(snapshot.rows[a]||{},snapshot.intervals[a])).map(([k,title])=>{
        const r=snapshot.rows[k]||{},h=Number(snapshot.intervals[k]);
        const list=Object.entries(snapshot.rows).filter(([n])=>n.startsWith(k+"/"));
        list.sort((a,b)=>severity(b[1],h)-severity(a[1],h));
        const flags=list.filter(([,v])=>severity(v,h)>0);
        const summary=`<b>${title} · ${h}h</b>${flags.length?" · 需关注 "+flags.length+" 项":""}　${line(r,h)}`;
        if(!list.length)return `<div>${summary}</div>`;
        return `<details data-group="${k}" ${expanded.has(k)?"open":""}><summary style="cursor:pointer">${summary}</summary>${list.map(([n,row])=>{
          const id=n.slice(k.length+1),target=k==="performance"?DATA.evidence?.performance?.[id]?.source:k==="hardware"?(DATA.evidence?.hardware?.[id]?.source||catalog.hardware?.find(x=>x.id===id)?.sources?.[0]):k==="links"?id:"";
          return `<div>${target?refLink(target,labels.get(id)||id):esc(labels.get(id)||id)}　${line(row,h)}</div>`;
        }).join("")}</details>`;
      }).join("")+"<p>硬件与性能检测到变动后保留已审核配置，待人工复核。资讯和关联事件同步重算。GitHub 排队可能延迟。</p>";
  }
  const monitorNames={news:"资讯",signals:"公告与矩阵",upstream:"上游动态",releases:"正式版本",models:"模型",usage:"用量榜",docs:"部署资料",performance:"性能",hardware:"硬件",links:"资料链接"};
  function showMonitor(s){
    const brief=$("#monitorBrief"),detail=$("#monitorDetail");
    const stamp=v=>Number.isFinite(Date.parse(v))?new Date(Date.parse(v)+28800000).toISOString().slice(5,16).replace("T"," "):"暂无记录";
    const list=keys=>(keys||[]).map(k=>monitorNames[k]||k).join("、");
    const actions="https://github.com/jaker1980323-del/ai-radar/actions/";
    const run=(id,title)=>/^\d+$/.test(String(id))?refLink(actions+"runs/"+id,title):esc(title);
    if(!s?.checked){
      brief.textContent=detail.textContent=location.protocol==="file:"?"离线快照 · 无实时监控连接":"监控记录暂不可用，以下为站点快照";
      brief.classList.add("warn");detail.classList.add("warn");return;
    }
    const old=Date.now()-Date.parse(s.checked)>90*60000;
    const hints={busy:"采集任务运行中，等待结果",cooldown:"已请求补采，等待下次复查",remaining:"补采后仍有缺口",mismatch:"发布版本与检查记录不一致，已暂停补采",unavailable:"监控数据不完整，已暂停补采",recovering:"正在请求补采"};
    const outcomes={success:"补采完成",partial:"部分成功",incomplete:"仍有失败",failure:"补采失败",cancelled:"已取消",pending:"等待补采结果",unconfirmed:"结果待确认",superseded:"常规采集已覆盖",skipped:"跳过"};
    const issues=[];
    if(Date.parse(s.lastRun)<Date.parse(DATA.refresh?.checked)&&s.signature!==DATA.runState)
      issues.push("监控尚未覆盖本页版本");
    if(old)issues.push("超过 90 分钟未收到监控记录");
    if(hints[s.issue])issues.push(hints[s.issue]);
    if(s.due?.length)issues.push("待补采 · "+list(s.due));
    if(s.sourceErrors?.length)issues.push("来源异常 "+s.sourceErrors.length+" 项");
    if(s.failedRuns?.length)issues.push("近 24 小时未成功任务 "+s.failedRuns.length+" 次");
    if(s.duplicates)issues.push("疑似重复发布 "+s.duplicates+" 次");
    if(s.gaps?.length)issues.push("历史缺口 "+s.gaps.length+" 个时段");
    if(s.pageStatus&&!["success","unknown","queued","in_progress"].includes(s.pageStatus))issues.push("最近一次 Pages 发布异常");
    if(s.attempts?.some(a=>["failure","unconfirmed","incomplete","cancelled"].includes(a.result)))issues.push("存在未完成的补采记录");
    const headline=issues.join(" · ")||"当前无待补采项";
    for(const el of [brief,detail])el.classList.toggle("warn",!!issues.length);
    const head=`<b>24 小时调度监控 · ${stamp(s.checked)}</b><br>${esc(headline)}`;
    brief.innerHTML=head+`<br>${run(s.run,"GitHub 监控记录")}`;
    const historyOpen=!!detail.querySelector("details[open]");
    const events={schedule:"定时",push:"推送",workflow_dispatch:"手动",recovery:"补采"};
    const history=(s.timeline||[]).map(r=>{
      const label=stamp(r.start)+" · "+(events[r.event]||"其他");
      const result=r.changed?(r.tasks.length?"采集后发布":"仅发布 · 未采集"):r.tasks.length?"采集无变化":"未采集";
      const dep=r.deployment;
      const status=({success:"成功",failure:"失败",cancelled:"取消",queued:"排队",in_progress:"进行中"})[dep?.result]||"状态待核";
      const trace=!r.changed?"":!dep?" · Pages 未匹配":" · "+run(dep.id,"Pages "+status)+
        (Number.isFinite(dep.elapsed)?" · 启动至提交 "+dep.toPages+" 秒，Pages "+dep.pages+" 秒，共 "+dep.elapsed+" 秒":"");
      return `<div>${run(r.id,label)} · ${result}${trace}${r.tasks.length?" · "+esc(list(r.tasks)):""}${r.degraded.length?" · 需关注 "+esc(list(r.degraded)):""}</div>`;
    }).join("");
    detail.innerHTML=head+`<p>北京时间 · 最近采集 ${stamp(s.timeline?s.lastCollection:s.lastCheck)} · 自然调度 ${+s.scheduled||0} 次 · 发布更新 ${+s.changed||0} 次 · 采集无变化 ${+s.skipped||0} 次${s.timeline?" · 未采集 "+Number(s.idle)+" 次":""} · 补采请求 ${s.attempts?.length||0} 次</p>
      <p>已观察 ${+s.checkedSlots||0} 个到期时段，宽限 ${+s.grace||45} 分钟。定时采集启动距最近一个 17 分最久 ${s.maxOffset==null?"未知":Number(s.maxOffset)+" 分钟"}，其中 ${+s.late||0} 次达到 30 分钟。跨小时排队时偏移可能低估实际延迟。</p>
      ${history?`<details ${historyOpen?"open":""}><summary>近 24 小时运行明细 · ${s.timeline.length} 次</summary><p>按发布提交中的运行号关联。耗时从检查启动至 Pages 成功记录更新，不含此前排队及 CDN 缓存。未匹配时不估算。</p>${history}</details>`:""}
      ${(s.gaps||[]).map(g=>`<div>${stamp(g.time)} · 当时缺少 ${esc(list(g.missing))}</div>`).join("")}
      ${(s.attempts||[]).slice().reverse().map(a=>`<div>${stamp(a.time)} · ${run(a.id,outcomes[a.result]||"结果待核")} · ${esc(list(a.tasks))}</div>`).join("")}
      ${s.sourceErrors?.length?`<p>异常来源　${esc(s.sourceErrors.join("、"))}</p>`:""}
      ${(s.failedRuns||[]).map(id=>run(id,"查看未成功任务")).join("　")}
      <p>补采恢复最新数据，历史缺口保留。${run(s.run,"本次监控")}　${refLink(actions+"workflows/monitor.yml","监控历史")}</p>`;
  }
  let monitorCache=null,monitorBusy=false,lastPoll=0;
  const monitorRoot="https://raw.githubusercontent.com/jaker1980323-del/ai-radar/";
  async function statusJSON(path){
    // All visitors to a release use the same five-minute public cache key.
    const key=String(DATA.runState).slice(0,12)+"-"+Math.floor(Date.now()/300000);
    const r=await fetch(monitorRoot+path+"?v="+encodeURIComponent(key),{credentials:"omit",referrerPolicy:"no-referrer",cache:"no-cache",signal:AbortSignal.timeout(12000)});
    if(!r.ok)throw Error();
    return r.json();
  }
  async function pollMonitor(){
    if(document.hidden||monitorBusy||Date.now()-lastPoll<30000)return;
    monitorBusy=true;
    lastPoll=Date.now();
    let note="";
    try{
      const next=await statusJSON("radar-monitor/status.json");
      if(!Number.isFinite(Date.parse(next.checked))||Date.parse(next.checked)<Date.parse(monitorCache?.checked))throw Error();
      monitorCache=next;
      const newer=next.signature&&next.signature!==DATA.runState&&Date.parse(next.lastRun)>Date.parse(DATA.refresh?.checked);
      const ready=!!newer&&next.pageStatus==="success"&&!["mismatch","unavailable"].includes(next.issue);
      $("#reloadRadar").hidden=!ready;
      $("#dataBtn").classList.toggle("has-update",ready);
      $("#dataBtn").title=ready?"有新版本，打开数据状态刷新":"数据状态与来源健康度";
      if(newer)note=ready?"有新版本，以下来源详情仍对应当前页面":"发布状态待确认，保留当前页面";
      else if(Date.parse(next.lastCheck)>Date.parse(displayedRefresh?.checked)){
        try{
          const state=await statusJSON("radar-state/checkpoint.json");
          if(state?.signature===DATA.runState&&Date.parse(state.refresh?.checked)>=Date.parse(next.lastCheck))displayedRefresh=state.refresh;
          else note="来源明细同步中，保留当前快照";
        }catch{note="来源明细暂不可用，保留当前快照"}
      }
      showMonitor(next);
    }catch{
      showMonitor(monitorCache);
      if(monitorCache)note="监控刷新失败，显示上次结果";
    }finally{
      monitorBusy=false;
      if(note)for(const id of ["#monitorBrief","#monitorDetail"])$(id).append(" · "+note);
      drawRefresh(displayedRefresh);
    }
  }
  let statusStarted=false;
  function refreshStatus(){
    if(statusStarted)return;
    statusStarted=true;
    drawRefresh(DATA.refresh);
    if(DATA.refresh){
      const b=$("#openRefresh");b.hidden=false;
      b.onclick=()=>{
        $("[data-data-close]").click();
        $("#refreshPanel").open=true;
        $("#refreshPanel").scrollIntoView({block:"center"});
        $("#refreshPanel summary").focus({preventScroll:true});
      };
    }
    if(location.hash==="#refreshPanel")$("#refreshPanel").open=true;
    if(location.hostname!=="jaker1980323-del.github.io"||!DATA.runState){showMonitor(null);return;}
    pollMonitor();
    setInterval(pollMonitor,300000);
    document.addEventListener("visibilitychange",()=>{if(!document.hidden)pollMonitor()});
    $("#dataBtn").addEventListener("click",pollMonitor);
    $("#reloadRadar").onclick=()=>{
      const url=new URL(location.href);
      url.searchParams.set("rev",monitorCache.signature.slice(0,12));
      location.replace(url.href);
    };
  }
  return refreshStatus;
};
