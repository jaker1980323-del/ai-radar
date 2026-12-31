# AI 雷达迭代记录

## 2026-12-31 · 第 1 批 · 精度证据

- 已复查 vLLM Ascend c2a3e11、SGLang b57aaa8、Motor 0c3b648 的官方主线目录和变动文件。未找到能消除 41 项未知的新配置。HY4.1-Flash A2/A3 未验证，PR 28375 仍为草稿。Kimi K3.1 Pro 的 A2、950PR 排除范围未变。固定 29/72，样本外新增 0。
- 推理性能页新增 5 个模型 17 条精度结果，支持按硬件和指标筛选。来源目录为 [vLLM Ascend 固定提交](https://github.com/vllm-project/vllm-ascend/tree/c2a3e11113a7e94f441cfa1073531686ee519f37/docs/source/tutorials/models)。在仓库根目录运行 `python scripts/accuracy.py 本地官方文档模型目录` 可从该提交重建。测试日期未知，未复测。禁止把精度转为吞吐或推断部署配置。
- 下一步让评测原文从全站搜索直达，避免结果跨权重串联。再检查资讯及管理简报的排序和重复事件。

每批核验可按对应提交在 [Actions](https://github.com/jaker1980323-del/ai-radar/actions) 查看构建、独立监控和 Pages 结果。