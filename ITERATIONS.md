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
