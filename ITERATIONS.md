# AI 雷达迭代记录

## 2026-12-31 · 第 1 批 · 精度证据

- 已复查 vLLM Ascend c2a3e11、SGLang b57aaa8、Motor 0c3b648 的官方主线目录和变动文件。未找到能消除 41 项未知的新配置。HY4.1-Flash A2/A3 未验证，PR 28375 仍为草稿。Kimi K3.1 Pro 的 A2、950PR 排除范围未变。固定 29/72，样本外新增 0。
- 推理性能页新增 5 个模型 17 条精度结果，支持按硬件和指标筛选。来源目录为 [vLLM Ascend 固定提交](https://github.com/vllm-project/vllm-ascend/tree/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/tutorials/models)。在仓库根目录运行 `python scripts/accuracy.py 本地官方文档模型目录` 可从该提交重建。测试日期未知，未复测。禁止把精度转为吞吐或推断部署配置。
- 下一步让评测原文从全站搜索直达，避免结果跨权重串联。再检查资讯及管理简报的排序和重复事件。

每批核验可按对应提交在 [Actions](https://github.com/jaker1980323-del/ai-radar/actions) 查看构建、独立监控和 Pages 结果。

## 2026-12-31 · 第 2 批 · 评测直达

- 上批 edff5d3 通过 102 项自动化测试、7 组浏览器回归，正式站 17 条筛选已通过。[构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52902483929) · [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52902539866)
- 全站搜索新增性能与精度组。42 条独立评测支持复制直链、刷新恢复。DS1214 950DT GPQA 只命中 91.92，DS1214 TPOT 不借用 DS1017 数据。固定覆盖未变。102 项自动化测试及 7 组浏览器回归通过，单文件搜索 13 词桌面与移动中位数 2.8 / 2.5 ms。
- 下一步复核管理简报聚类、推荐和角色差异。

## 2026-12-31 · 第 3 批 · 多源事件

- 上批 51081e0 [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52902768190) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52902821857) 通过，正式站深链刷新完成。
- 线上 900 条同一快照重放，898 个事件变为 896 个。Qwen-Image-3.5 三篇合为一件，保留 3 个信源，优先模型团队公告，不把端点上线、衍生版、评测或定价并入。管理关注增加授权、分辨率、编辑轮次、时延与显存。旧事件链接可按仍在窗口的报道 ID 归位。103 项测试与 7 组浏览器回归通过。
- 下一步验证按月档案的版本一致性和缓存失败恢复。

## 2026-12-31 · 第 4 批 · 月份版本校验

- 上批 ad93581 [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52903260085) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52903337748) 成功。正式站复核 896 件事件，旧链接正常打开合并后的事件。
- 模拟同月同条数但标题不同的旧文件，修复前误收 1 条，修复后拒绝该月，其他月份仍可读。按既有索引校验 SHA-256 前 12 字节，失败重试跳过缓存，复用在途请求。归档首次展开前 0 次档案请求，离线无外连。103 项自动化与 7 组浏览器测试通过。仅校验缓存和发布版本一致性。
- 下一步复查版本检索边界和硬件组合筛选。

## 2026-12-31 · 第 5 批 · 同行组合查询

- 上批 332a522 [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52903544783) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52903607657) 成功，正式站展开 2026 Q4 的 3 个分片共 148 条。
- DS1214 950DT 大 EP、DS1214 950DT PD 分离、Qwen4 A2 BF16、GLM-5.3-Flash 950PR FP8、Qwen4 2.10.0.post7 五组检索从 0/5 改为 5/5 命中。限制硬件、版本和精度边界。103 项自动化与 7 组浏览器回归通过。证据基数不变。
- 下一步核查 KV 池故障与环境变量假阳性。

## 2026-12-31 · 第 6 批 · KV 池故障定位

- 上批 c5bc4e3 [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52903905687) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52903975788) 成功，正式站 5 组检索全部通过。
- [官方故障分层表](https://github.com/vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/developer_guide/performance_and_debug/kv_cache_pool_troubleshooting.md#L84) 新增 10 项故障规则及外部命中计数提示，HCCL 超时环境赋值不判为故障。全部采用合成或公开日志，无集群测试。固定覆盖 29/72。103 项自动化与 7 组浏览器回归通过。
- 下一步量化首页开销和重复数据，改善在线与离线资源复用。

## 2026-12-31 · 第 7 批 · 快照体积

- 上批 786d89d [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52904196267) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52904253711) 成功，正式站验证了外部池错误和 HCCL 配置。
- 900 条相同输入。在线 2090089 → 1901778 字节，gzip 557937 → 549162，离线 2487809 → 1983149。Edge 交替运行各 6 次，去首轮，DCL 中位 278.4 → 275.7 ms，7 词搜索中位 5.7 → 5.9 ms，未确认提速。保留源数据格式，在线及单文件嵌入数据由 scripts.history.expand 还原。两份文件全量还原与指纹相同。104 项自动化和 7 组回归通过。
- 下一步根据 Pages 提交中的准确采集运行号，分开统计推送、采集、部署耗时。

## 2026-12-31 · 第 8 批 · 发布耗时

- 上批 b72c56a [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52904613272) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52904662836) 成功，线上数据还原与指纹匹配。
- 监控仅用 gh-pages 提交中的运行号关联 Pages，缺失、多义、失败时不计算耗时。检查启动至建部署任务、Pages 至成功记录分别显示。提交 b72c56a 样本为 7 + 46 = 53 秒，无采集。105 项自动化与 7 组回归通过，未更改补采条件。
- 下一步复查上游自动测试中的分离部署配置、性能阈值与实测边界。

## 2026-12-31 · 第 9 批 · Qwen4 950DT 纠偏

- 上批 f0fb478 [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52904919785) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52905105797) 成功，监控快照中已看到按 ID 关联的耗时，正式站存在短时旧监控缓存。
- [950DT 教程](https://github.com/vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/tutorials/models/Qwen4-35B-A3B.md#L694) 和 [双卡测试配置](https://github.com/vllm-project/vllm-ascend/blob/c2a3e11113a7e94f441cfa1073531686ee519f37/tests/SIT/cases/models/configs/Qwen/Qwen4-35B-A3B-W4A8C8-A5-PD.yaml#L1) 核对 W4A8C8-MXFP 混部草稿数 3、普通及池化 PD 各 2。新增 HIXL 端点排查、P/D 布局及类型一致性提示。固定覆盖未变。105 项自动化和 7 组回归通过。
- 下一步优化监控缓存，查北京公告间歇异常。

## 2026-12-31 · 第 10 批 · 采集与监控异常保护

- 上批 6b59ed9 [构建](https://github.com/jaker1980323-del/ai-radar/actions/runs/52905483536) 与 [部署](https://github.com/jaker1980323-del/ai-radar/actions/runs/52905544873) 成功，正式站确认 950DT PD 2、混部 3，实机未验证。
- 状态请求按公开快照与五分钟时段区分缓存，旧监控不作当前页健康证明。模拟 Content-Length 不足、正常限长及重试恢复，106 项测试和 7 组回归通过。北京列表本地 HTTP 200，最近云端检查失败原因尚待细分，保留成功快照。
- 下一步核查发布版本标签误命中、官方文档变动及后续实际采集。
