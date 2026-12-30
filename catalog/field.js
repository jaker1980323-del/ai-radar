window.RADAR_FIELD = {
  "checked": "2026-12-30",
  "plans": [
    {
      "id": "q4-a2",
      "model": "Qwen4-35B-A3B",
      "device": "A2",
      "engine": "vLLM Ascend",
      "precision": "W4A8",
      "mode": "混部 / PD 分离 · MTP",
      "note": "A2 单机例 TP2 × DP1，关闭 multistream_overlap_shared_expert。其他卡型不要沿用 A2 的并行度。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Qwen4-35B-A3B.md#L178",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Qwen4-35B-A3B-w4a8",
      "status": "实验性",
      "version": "0.34.0rc1 首次支持，示例按 0.35.0rc1 更新"
    },
    {
      "id": "q4-a3",
      "model": "Qwen4-35B-A3B",
      "device": "A3",
      "engine": "vLLM Ascend",
      "precision": "W4A8C8",
      "mode": "混部 / PD 分离 · MTP",
      "note": "加载前核对镜像是否包含统一 QSA KV 分配器。早期专用镜像与新版 C8 权重不可随意混用。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Qwen4-35B-A3B.md#L235",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Qwen4-35B-A3B-w4a8c8",
      "status": "实验性",
      "version": "0.34.0rc1 首次支持，示例按 0.35.0rc1 更新"
    },
    {
      "id": "q4-950dt",
      "model": "Qwen4-35B-A3B",
      "device": "950DT",
      "engine": "vLLM Ascend",
      "precision": "W4A8C8-MXFP",
      "mode": "混部 / PD 分离 · MTP",
      "note": "加载前核对镜像是否包含统一 QSA KV 分配器。早期专用镜像与新版 C8 权重不可随意混用。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Qwen4-35B-A3B.md#L311",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Qwen4-35B-A3B-w4a8c8-mxfp",
      "status": "实验性",
      "version": "0.34.0rc1 首次支持，示例按 0.35.0rc1 更新"
    },
    {
      "id": "g53-a2",
      "model": "GLM-5.3-Flash",
      "device": "A2",
      "engine": "vLLM Ascend",
      "precision": "W8A8",
      "mode": "PD 分离 / MTP / 混部",
      "note": "混部 2 节点，PD 4 节点，每节点 8 NPU。P TP1/PCP8。 D 侧 PCP1。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.3-Flash.md#L1118",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8",
      "status": "官方支持 · 上游矩阵",
      "version": "0.30.0 起支持，A2 按专用镜像核对"
    },
    {
      "id": "g53-a3",
      "model": "GLM-5.3-Flash",
      "device": "A3",
      "engine": "vLLM Ascend",
      "precision": "W8A8",
      "mode": "PD 分离 / MTP / 混部",
      "note": "单机 16 NPU，PD 2 节点。P TP1/PCP16。 D 侧 PCP1。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.3-Flash.md#L827",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8",
      "status": "官方支持 · 上游矩阵",
      "version": "0.30.0 起支持，PD 教程 0.34.0"
    },
    {
      "id": "sg53-a3",
      "model": "GLM-5.3-Flash",
      "device": "A3",
      "engine": "SGLang",
      "precision": "W8A8",
      "mode": "单机混部 / PD 分离",
      "note": "PD 为同平台两节点，P、D 各一台。DeepEP 的 normal、low_latency 模式应按角色选择。单机 TP16。",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/glm_5_3_flash.mdx#L177",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8",
      "status": "官方教程",
      "version": "SGLang ≥ 0.5.20"
    },
    {
      "id": "g53-950dt",
      "model": "GLM-5.3-Flash",
      "device": "950DT",
      "engine": "vLLM Ascend",
      "precision": "W8A8-MXFP8",
      "mode": "PD 分离 / MTP / 混部",
      "note": "PD 共 2 台，每台 8 NPU，P TP1/PCP8。单机混部只给出 950DT 示例。 D 侧 PCP1。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.3-Flash.md#L580",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8-mxfp8",
      "status": "官方支持 · 上游矩阵",
      "version": "0.30.0 起支持，PD 教程 0.34.0"
    },
    {
      "id": "sg53-950dt",
      "model": "GLM-5.3-Flash",
      "device": "950DT",
      "engine": "SGLang",
      "precision": "W8A8-MXFP8",
      "mode": "单机混部 / PD 分离",
      "note": "PD 为同平台两节点，P、D 各一台。DeepEP 的 normal、low_latency 模式应按角色选择。单机 TP8。",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/glm_5_3_flash.mdx#L227",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8-mxfp8",
      "status": "官方教程",
      "version": "SGLang ≥ 0.5.20"
    },
    {
      "id": "g53-950pr",
      "model": "GLM-5.3-Flash",
      "device": "950PR",
      "engine": "vLLM Ascend",
      "precision": "W8A8-MXFP8",
      "mode": "PD 分离 / MTP",
      "note": "PD 共 2 台，每台 8 NPU，P TP1/PCP8。单机混部只给出 950DT 示例。 D 侧 PCP1。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.3-Flash.md#L580",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8-mxfp8",
      "status": "官方支持 · 上游矩阵",
      "version": "0.30.0 起支持，PD 教程 0.34.0"
    },
    {
      "id": "sg53-950pr",
      "model": "GLM-5.3-Flash",
      "device": "950PR",
      "engine": "SGLang",
      "precision": "W8A8-MXFP8",
      "mode": "单机混部 / PD 分离",
      "note": "PD 为同平台两节点，P、D 各一台。DeepEP 的 normal、low_latency 模式应按角色选择。单机 TP8。",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/glm_5_3_flash.mdx#L227",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.3-Flash-w8a8-mxfp8",
      "status": "官方教程",
      "version": "SGLang ≥ 0.5.20"
    },
    {
      "id": "g54-a2",
      "model": "GLM-5.4",
      "device": "A2",
      "engine": "vLLM Ascend",
      "precision": "INT8",
      "mode": "1M PD 分离 · MTP",
      "note": "8 × 8 NPU · P DP4/TP1/PCP8，D DP8/TP4。各角色的 max-num-seqs 与 MTP 步数不同，使用第 4 节指定镜像。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.4.md#L1787",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.4-w8a8",
      "status": "实验性",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "g54-a3",
      "model": "GLM-5.4",
      "device": "A3",
      "engine": "vLLM Ascend",
      "precision": "INT8",
      "mode": "1M PD 分离 · MTP",
      "note": "4 × 16 NPU · P DP2/TP1/PCP16，D DP32/TP1。各角色的 max-num-seqs 与 MTP 步数不同，使用第 4 节指定镜像。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.4.md#L1120",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/GLM-5.4-w8a8",
      "status": "实验性",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "g54-950dt",
      "model": "GLM-5.4",
      "device": "950DT",
      "engine": "vLLM Ascend",
      "precision": "MXFP8",
      "mode": "1M PD 分离 · MTP",
      "note": "4 × 8 NPU · P DP2/TP1/PCP8，D DP16/TP1。各角色的 max-num-seqs 与 MTP 步数不同，使用第 4 节指定镜像。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/GLM5.4.md#L287",
      "weight": "https://huggingface.co/zai-org/GLM-5.4",
      "status": "实验性",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "sg54-950dt",
      "model": "GLM-5.4",
      "device": "950DT",
      "engine": "SGLang",
      "precision": "MXFP8",
      "mode": "双机混部",
      "note": "双机共 16 NPU，TP16，在两台设置不同 NODE_RANK。",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/glm_5_4.mdx#L240",
      "weight": "https://huggingface.co/zai-org/GLM-5.4",
      "status": "官方教程",
      "version": "CANN 9.2.0 · 镜像 cann9.2.0-950-glm54"
    },
    {
      "id": "sg54-950pr",
      "model": "GLM-5.4",
      "device": "950PR",
      "engine": "SGLang",
      "precision": "MXFP8",
      "mode": "单机 / PD 分离",
      "note": "单机 TP8。双机 PD 需 HCCL、Gloo、MemFabric-Hybrid URMA 与 sgl-router。",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/tutorials/glm_5_4.mdx#L117",
      "weight": "https://huggingface.co/zai-org/GLM-5.4",
      "status": "官方教程",
      "version": "CANN 9.2.0 · 镜像 cann9.2.0-950-glm54"
    },
    {
      "id": "hy41-950dt",
      "model": "HY4.1-Flash",
      "device": "950DT",
      "engine": "vLLM Ascend",
      "precision": "P W4A4 / D W4A8",
      "mode": "PD 分离 · 1P1D",
      "note": "两台主机。P 为 DP4/TP1、BF16 Engram、Eager，D 为 DP8/TP1、INT8 Engram、FULL_DECODE_ONLY、DFly 5。不要用 DP 数直接推断卡数。仅验证 950DT。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/HY4.1-Flash.md#L123",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Hy4.1-flash-w4a4c8-mxfp4",
      "status": "官方教程",
      "version": "Model Runner V2 · 按专用镜像核对"
    },
    {
      "id": "k3-a2",
      "model": "Kimi-K3",
      "device": "A2",
      "engine": "vLLM Ascend",
      "precision": "W4A8",
      "mode": "多机混部",
      "note": "8 台，每台 8 NPU。文档列出混部示例，未据此判为矩阵支持。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Kimi-K3.md#L560",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Kimi-K3-w4a8",
      "status": "官方教程",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "k3-a3",
      "model": "Kimi-K3",
      "device": "A3",
      "engine": "vLLM Ascend",
      "precision": "W4A8",
      "mode": "多机混部",
      "note": "4 台，每台 16 NPU，PD 示例则需 8 台。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Kimi-K3.md#L369",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Kimi-K3-w4a8",
      "status": "官方教程",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "k3-950dt",
      "model": "Kimi-K3",
      "device": "950DT",
      "engine": "vLLM Ascend",
      "precision": "W4A8-MXFP",
      "mode": "多机混部",
      "note": "4 台混部，注意目标权重与 DSpark 草稿模型分开下载。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Kimi-K3.md#L178",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Kimi-K3-w4a8-mxfp-QuaRot",
      "status": "官方教程",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "k31-a3",
      "model": "Kimi-K3.1-Pro",
      "device": "A3",
      "engine": "vLLM Ascend",
      "precision": "W4A8",
      "mode": "PD 分离 / 1M / KV Cache 池化",
      "note": "基础 PD、1M 和池化方案均为 P、D 各 4 台，总计 8 台。教程明确不支持 A2、950PR。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Kimi-K3.1-Pro.md#L171",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Kimi-K3.1-Pro-w4a8",
      "status": "官方教程",
      "version": "0.30.0 起支持，0.34.0 支持 PD 与 W4A8C8"
    },
    {
      "id": "k31-950dt",
      "model": "Kimi-K3.1-Pro",
      "device": "950DT",
      "engine": "vLLM Ascend",
      "precision": "W4A8 MXFP",
      "mode": "PD 分离 / 1M / KV Cache 池化",
      "note": "基础 PD、1M 和池化方案均为 P、D 各 4 台，总计 8 台。教程明确不支持 A2、950PR。",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/Kimi-K3.1-Pro.md#L448",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Kimi-K3.1-Pro-w4a8-mxfp",
      "status": "官方教程",
      "version": "0.30.0 起支持，0.34.0 支持 PD 与 W4A8C8"
    },
    {
      "id": "sgk3-a3",
      "model": "Kimi-K3",
      "device": "A3",
      "engine": "SGLang",
      "precision": "W4A8 INT8",
      "mode": "混部 · 低时延",
      "note": "32 张 A3 卡，注意双 die 与卡数的口径区别。首字时延与逐 token 时延来自不同负载，不能拼成一个测试结果。",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/best-practices/kimi_k3.mdx#L24",
      "weight": "",
      "status": "官方教程",
      "version": "原文未固定，按提交核对"
    },
    {
      "id": "cook-q4-950dt",
      "model": "Qwen4-35B-A3B",
      "device": "950DT",
      "engine": "SGLang",
      "precision": "FP8",
      "mode": "混部",
      "note": "单机 TP1 + MTP。需合入 SGLang #55182、#54155 及 sgl-kernel-npu #1134。另有 BF16 TP2 示例，勿共用权重。",
      "url": "https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/src/snippets/configs/Qwen/qwen4.jsx#L2203",
      "weight": "https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8",
      "status": "官方配置 · 开发分支",
      "version": "Python 源码构建 · 无首发镜像"
    },
    {
      "id": "cook-k3-950dt",
      "model": "Kimi-K3",
      "device": "950DT",
      "engine": "SGLang",
      "precision": "MXFP4",
      "mode": "混部",
      "note": "4 台 × 8 卡，TP32。权重自动识别量化，核对 DSpark 与 DeepEP 调度配置。",
      "url": "https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/src/snippets/configs/moonshotai/kimi-k3.jsx#L2643",
      "weight": "https://modelscope.cn/models/moonshotai/Kimi-K3",
      "status": "官方配置 · 开发分支",
      "version": "nightly main-cann9.2.0-950"
    },
    {
      "id": "cook-q4-950pr",
      "model": "Qwen4-35B-A3B",
      "device": "950PR",
      "engine": "SGLang",
      "precision": "FP8",
      "mode": "混部",
      "note": "单机 TP1 + MTP。需合入 SGLang #55182、#54155 及 sgl-kernel-npu #1134。另有 BF16 TP2 示例，勿共用权重。",
      "url": "https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/src/snippets/configs/Qwen/qwen4.jsx#L2203",
      "weight": "https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8",
      "status": "官方配置 · 开发分支",
      "version": "Python 源码构建 · 无首发镜像"
    },
    {
      "id": "cook-k3-950pr",
      "model": "Kimi-K3",
      "device": "950PR",
      "engine": "SGLang",
      "precision": "MXFP4",
      "mode": "混部",
      "note": "4 台 × 8 卡，TP32。权重自动识别量化，核对 DSpark 与 DeepEP 调度配置。",
      "url": "https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/src/snippets/configs/moonshotai/kimi-k3.jsx#L2643",
      "weight": "https://modelscope.cn/models/moonshotai/Kimi-K3",
      "status": "官方配置 · 开发分支",
      "version": "nightly main-cann9.2.0-950"
    },
    {
      "id": "cook-k31-a3",
      "model": "Kimi-K3.1-Pro",
      "device": "A3",
      "engine": "SGLang",
      "precision": "W4A8",
      "mode": "混部",
      "note": "4 台 × 8 卡共 64 die，TP16/EP16/PP4。仅混部，关闭投机解码和 HiCache。",
      "url": "https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/src/snippets/configs/moonshotai/kimi-k3.1-pro.jsx#L1448",
      "weight": "https://www.modelscope.cn/models/Eco-Tech/Kimi-K3.1-Pro-w4a8",
      "status": "官方配置 · 开发分支",
      "version": "CANN 9.2.0 · B050，核对框架是否含 K3.1 Pro 支持"
    }
  ],
  "refs": [
    {
      "id": "hccl",
      "title": "HCCL_EXEC_TIMEOUT · notify wait 超时 / HCCL_CONNECT_TIMEOUT",
      "org": "CANN 8.0 RC1",
      "date": "版本文档",
      "url": "https://www.hiascend.com/doc_center/source/zh/canncommercial/80RC1/apiref/hcclapiref/hcclapi_07_0007.html",
      "note": "先按 rank 对齐首个异常时间，检查先行失败、阻塞及建链超时。仅适用该版排障思路，超时默认值请查现网对应版本。"
    },
    {
      "id": "rc35",
      "title": "vLLM Ascend v0.35.0rc1 · Qwen4 / 共享专家",
      "org": "GitHub Release",
      "date": "2026-12-22",
      "url": "https://github.com/vllm-project/vllm-ascend/releases/tag/v0.35.0rc1",
      "note": "候选版。additional_config.mix_placement 标为弃用。迁移前分别核对共享专家 DP、多流重叠和 TP 配置，A2 的 Qwen4 例外见 #25999。"
    },
    {
      "id": "post2",
      "title": "vLLM Ascend v0.30.0.post2 · GLM-5.3-Flash",
      "org": "GitHub Release",
      "date": "2026-12-08",
      "url": "https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0.post2",
      "note": "维护分支更新了 GLM-5.3-Flash A2 的分离部署、SSD 卸载和拓扑文档。重用历史配置前对照原文，不由文档变动推断算子提速。"
    },
    {
      "id": "pr25999",
      "title": "Qwen4 A2 · 多流共享专家开关 #25999",
      "org": "GitHub PR · 合并",
      "date": "2026-12-16",
      "url": "https://github.com/vllm-project/vllm-ascend/pull/25999",
      "note": "A2 教程将 multistream_overlap_shared_expert 设为 false。核查旧启动脚本的 additional-config，此为文档修订，不推断 A3 或 950DT 必须同步关闭。"
    },
    {
      "id": "pr22505",
      "title": "DeepSeek V4 · LoRA 适配器静默忽略 / 图捕获失败 #22505",
      "org": "GitHub PR · 合并",
      "date": "2026-12-15",
      "url": "https://github.com/vllm-project/vllm-ascend/pull/22505",
      "note": "核对 compressor 和 wo_a 的 LoRA 是否生效。复查 --max-lora-rank ≥ 128 的预填充图捕获；启用 LoRA 时该修复限制 PCP、DCP 大于 1 的组合。不外推至 V4.1。"
    },
    {
      "id": "hf-glm53",
      "title": "GLM-5.3-Flash · 模型卡 / 权重 / 许可",
      "org": "Hugging Face",
      "date": "权重仓库",
      "url": "https://huggingface.co/zai-org/GLM-5.3-Flash",
      "note": "请核实模型版本和许可。原始权重与 ModelScope 量化转换版分开管理，下载地址不等于硬件支持。"
    },
    {
      "id": "hf-hy41",
      "title": "Hy4.1-flash · 模型卡 / 权重 / 许可",
      "org": "Hugging Face",
      "date": "权重仓库",
      "url": "https://huggingface.co/tencent/Hy4.1-flash",
      "note": "请核实模型版本和许可。原始权重与 ModelScope 量化转换版分开管理，下载地址不等于硬件支持。"
    },
    {
      "id": "hf-k31",
      "title": "Kimi-K3.1-Pro · 模型卡 / 权重 / 许可",
      "org": "Hugging Face",
      "date": "权重仓库",
      "url": "https://huggingface.co/moonshotai/Kimi-K3.1-Pro",
      "note": "请核实模型版本和许可。原始权重与 ModelScope 量化转换版分开管理，下载地址不等于硬件支持。"
    },
    {
      "id": "hf-q4",
      "title": "Qwen4-35B-A3B · 模型卡 / 权重 / 许可",
      "org": "Hugging Face",
      "date": "权重仓库",
      "url": "https://huggingface.co/Qwen/Qwen4-35B-A3B",
      "note": "请核实模型版本和许可。原始权重与 ModelScope 量化转换版分开管理，下载地址不等于硬件支持。"
    },
    {
      "id": "hf-glm54",
      "title": "GLM-5.4 · 模型卡 / 权重 / 许可",
      "org": "Hugging Face",
      "date": "权重仓库",
      "url": "https://huggingface.co/zai-org/GLM-5.4",
      "note": "请核实模型版本和许可。原始权重与 ModelScope 量化转换版分开管理，下载地址不等于硬件支持。"
    },
    {
      "id": "hy-d",
      "title": "HY4.1 Flash · Decode W4A8 INT8 Engram",
      "org": "ModelScope",
      "date": "量化权重",
      "url": "https://www.modelscope.cn/models/Eco-Tech/Hy4.1-flash-w4a8c8-mxfp",
      "note": "仅用于对应的 Decode 示例。Prefill 使用不同权重。"
    },
    {
      "id": "perf-k",
      "title": "Kimi-K3 · A3 32 卡 TTFT / TPOT",
      "org": "SGLang 官方最佳实践",
      "date": "官方案例",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/model-deployment/best-practices/kimi_k3.mdx#L15",
      "note": "W4A8 INT8，PD Mixed。输入 131072、输出 1、并发 1 的示例列 TTFT 20 s。另一组输入 128K、输出 1K、99% 前缀命中的案例列 TPOT 30 ms，原测用 AISBench，等效复现命令并发 6。未给完整版本、批大小、分位数和测试日期，两者不可合并或排名。"
    },
    {
      "id": "perf-h",
      "title": "HY4.1-Flash · 950DT GPQA-Diamond / vLLM Bench",
      "org": "vLLM Ascend",
      "date": "官方评测",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/tutorials/models/HY4.1-Flash.md#L642",
      "note": "950DT 上 GPQA-Diamond 为 90.91%，batch 64，最大输出 131072，temperature 0.9，top_p 1.0。另有独立压测示例，输入 4096、输出 200、最大并发 8。未给同口径实测 token/s 或 TTFT，评测日期与镜像版本未知。"
    },
    {
      "id": "eplb",
      "title": "EPLB 专家均衡",
      "org": "vLLM Ascend",
      "date": "固定提交",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/user_guide/feature_guide/expert_parallelism_load_balancer.md",
      "note": "上游技术说明，版本以链接内提交为准。"
    },
    {
      "id": "spec",
      "title": "MTP 投机解码",
      "org": "vLLM Ascend",
      "date": "固定提交",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/user_guide/feature_guide/speculative_decoding.md",
      "note": "上游技术说明，版本以链接内提交为准。"
    },
    {
      "id": "quantref",
      "title": "量化配置",
      "org": "vLLM Ascend",
      "date": "固定提交",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/user_guide/feature_guide/quantization.md",
      "note": "上游技术说明，版本以链接内提交为准。"
    },
    {
      "id": "offload",
      "title": "KV Cache CPU Offload",
      "org": "vLLM Ascend",
      "date": "固定提交",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/user_guide/feature_guide/kv_cache_cpu_offload.md",
      "note": "上游技术说明，版本以链接内提交为准。"
    },
    {
      "id": "graphref",
      "title": "图模式",
      "org": "vLLM Ascend",
      "date": "固定提交",
      "url": "https://github.com/vllm-project/vllm-ascend/blob/edbb788f328ebf61a8f23df537281883e3b341d9/docs/source/user_guide/feature_guide/graph_mode.md",
      "note": "上游技术说明，版本以链接内提交为准。"
    },
    {
      "id": "opref",
      "title": "算子性能调优",
      "org": "SGLang",
      "date": "固定提交",
      "url": "https://github.com/sgl-project/sglang/blob/5da14ce723b7c3ac6b996e5ebdb27ebdaaa38546/docs/docs/hardware-platforms/ascend-npus/development/operator_performance_optimizing.mdx",
      "note": "上游技术说明，版本以链接内提交为准。"
    },
    {
      "id": "cook-q4-a3",
      "title": "Qwen4-35B-A3B A3 · SGLang 实验性线索",
      "org": "SGLang Cookbook",
      "date": "2026-12-30",
      "url": "https://github.com/sgl-project/sglang/blob/1fb798a7116e6d2941bd506aac3106e2945525fe/docs/src/snippets/configs/Qwen/qwen4.jsx#L2340",
      "note": "上游 A3 标签下的 BF16 示例标为 in-progress，实际设备写的是 910B3。依赖未合入改动，暂不列为 A3 可选配置。"
    }
  ],
  "topics": [
    {
      "id": "pd",
      "title": "PD 分离 · 预填充与解码",
      "tags": "1P1D disaggregated KV transfer Mooncake",
      "scope": "长输入与生成请求相互阻塞时，先看 TTFT 与逐 token 延迟，再算跨机传 KV 的成本。",
      "knobs": "DS1214 在 950DT 的普通方案为 P、D 各 1×8，均 DP8/TP1/EP8。核对两侧 --kv-transfer-config、代理路由与卡间互联。",
      "models": "DS1214、GLM-5.3-Flash",
      "links": [
        "ds1214",
        "g53-950dt"
      ]
    },
    {
      "id": "wide",
      "title": "大 EP · Wide EP 跨机解码",
      "tags": "EP16 专家并行 EPLB MoE",
      "scope": "当 Decode 专家分布失衡或单机容纳不足时，先观测稳态各 rank 的 token 负载，再决定是否扩展。",
      "knobs": "DS1214 的 950DT 示例保留 P 端 8 卡，D 端双机各 8 卡，--dp-size 16，--dp-size-local 8，起始 rank 0 / 8。先验证跨机通信，再比较尾延迟。",
      "models": "DS1214",
      "links": [
        "ds1214",
        "eplb"
      ]
    },
    {
      "id": "mtp",
      "title": "MTP · 多 Token 预测",
      "tags": "speculative decoding speculative_config 投机解码",
      "scope": "低并发生成受解码步数限制时，对比草稿接受率、TPOT 和额外显存。高并发下需重新测吞吐。",
      "knobs": "Qwen4 A2 的 0.35.0rc1 教程示例使用 --speculative-config，method=mtp、num_speculative_tokens=3。GLM-5.3-Flash 的方法为 deepseek_mtp，不能照搬。",
      "models": "Qwen4-35B-A3B、GLM-5.3-Flash",
      "links": [
        "q4-a2",
        "g53-a3",
        "spec"
      ]
    },
    {
      "id": "quant",
      "title": "量化 · 权重与 KV 精度",
      "tags": "W4A8 W8A8 W4A8C8 MXFP8 quantization OOM 显存不足",
      "scope": "权重装不下与长上下文 KV 不足要分开定位。核对权重配置和硬件内核支持再考虑降精度。",
      "knobs": "Qwen4 早期专用镜像不可混用更新的 MTP 或 C8 权重。先核对 QSA 分配器，再检查 --quantization ascend 与校准数据。",
      "models": "Qwen4-35B-A3B、HY4.1-Flash",
      "links": [
        "q4-950dt",
        "hy41-950dt",
        "quantref"
      ]
    },
    {
      "id": "kv",
      "title": "KV Cache · 容量与卸载",
      "tags": "KVCache OOM out of memory 显存不足 MemFabric Mooncake",
      "scope": "长上下文或并发上升触发显存不足时，分开记录权重、KV、图缓存用量；卸载还需核算主机内存与链路瓶颈。",
      "knobs": "核对 --max-model-len、--max-num-seqs、--gpu-memory-utilization。GLM-5.4 1M 实验方案中 A2 使用 device_rdma，A3 使用 sdma，先看版本和拓扑。",
      "models": "GLM-5.4",
      "links": [
        "g54-a2",
        "g54-a3",
        "offload"
      ]
    },
    {
      "id": "graph",
      "title": "图模式 · 捕获失败排查",
      "tags": "graph capture failed ACLGraph eager FULL_DECODE_ONLY 图编译",
      "scope": "固定形状 Decode 可评估图模式。捕获异常时先用相同输入做 eager 对照，排查动态形状、算子兼容与图内存。",
      "knobs": "检查 --compilation-config、--enforce-eager 与并发上限。HY4.1-Flash 的 950DT 教程只在 Decode 使用 FULL_DECODE_ONLY。",
      "models": "HY4.1-Flash、DeepSeek V4 LoRA",
      "links": [
        "hy41-950dt",
        "graphref",
        "pr22505"
      ]
    },
    {
      "id": "comm",
      "title": "通信优化 · HCCL 超时",
      "tags": "HCCL_EXEC_TIMEOUT HCCL_CONNECT_TIMEOUT notify wait timeout rank 建链失败",
      "scope": "多机 PD 或 EP 出现等待时，先找最早异常的 rank，区分建链失败、单卡阻塞和负载不均。",
      "knobs": "CANN 8.0 RC1 的排查顺序需与本机版本核对。先查各节点网卡、路由、rank 配置和同步等待，不把调大超时作为默认修复。",
      "models": "DS1214、GLM-5.4",
      "links": [
        "hccl",
        "ds1214",
        "sg54-950pr"
      ]
    },
    {
      "id": "ops",
      "title": "算子性能 · Triton 与融合",
      "tags": "msprof tiling grouped_matmul_swiglu_quant RMSNorm attention QKV 算子优化",
      "scope": "先用时间线定位热点，区分算力、访存和 Host 下发开销。固定设备、形状、dtype、布局后比较。",
      "knobs": "按 SGLang Ascend 开发指南查看 msProf 计数，逐项调整 tile 和访存；融合前后先对齐数值误差，再测端到端。模型仅作分析场景，未推断已启用特定算子。",
      "models": "Qwen4、GLM MoE",
      "links": [
        "opref",
        "q4-a3",
        "g53-950dt"
      ]
    }
  ]
};
