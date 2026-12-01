# AI 雷达 · AI 资讯总结

一个跑在 PC 本地的 AI 资讯聚合页：**模型 / 硬件 / 技术 / 实践 / 框架** 五条主线，外加昨日推荐、单条解读与按自然周聚合的**周总结**。
纯静态页面 + 一个 Python 采集脚本，不依赖服务器、不需要安装前端依赖，双击即可阅读。

![资讯流](preview.png)

![单条新闻解读](preview-drawer.png)

![周总结](preview-weekly.png)

## 快速开始

**只想看，不更新**：双击 `index.html`（或 `打开页面.bat`）。压缩包自带一份完整快照，不需要 Python、不需要联网。

**要更新数据**：

1. 确认本机有 Python 3.9+（安装时勾选 Add to PATH）
2. 双击 **`更新资讯.bat`**
3. 脚本会抓取一轮资讯，然后自动打开 `index.html`
4. 以后每天点一次这个 bat 即可，数据时间看右侧栏「数据状态」

> 第一次运行约 40–80 秒（含影响分析）；页面本身是本地快照，刷新网页不会产生新数据，必须重新运行采集脚本。
> 没有 Python 也能正常阅读，只是数据停留在打包日期；也可以把绿色版 Python 放到 `runtime\python\python.exe`，脚本会自动识别。

## 分发给同事

直接发压缩包即可，解压后是一个 `AI雷达` 文件夹：

- 阅读零依赖：`index.html` + `data.js` 已经包含打包时的全部数据
- 更新才需要 Python：`更新资讯.bat` 会检查 3.9+，找不到时提示并给出替代方案
- 更新失败不会覆盖快照：采集失败时仍会打开上一次的数据
- 内附 `使用说明.txt`（纯文本）和 `使用指南.pdf`（一页速查，可打印），给不熟悉命令行的同事看

注意：压缩包从网络下载后，Windows 可能锁定 `.bat`。右键压缩包 → 属性 → 解除锁定，再解压即可。

## 文件说明

| 文件 | 作用 |
|---|---|
| `index.html` | 单文件前端（样式、脚本全部内联），双击即可打开 |
| `data.js` | 采集结果，页面通过 `<script src>` 读取，避免 `file://` 的 CORS 限制 |
| `data.json` | 同内容 JSON 版，方便二次处理或接入其他工具 |
| `collector.py` | 采集器：抓取 → 清洗 → 去重 → 分类 → 打分 → 生成周报与影响分析 |
| `sources/` | 每个主题一个包文件：模型、硬件、国产芯片、专家、框架、媒体、论文 |
| `sources/_global.json` | 全局过滤词、影响分析、保留天数 |
| `proxy.json` | 可选；页面 ⚙ 生成，采集器自动套用到所有源 |
| `catalog/hardware.json` | 硬件规格卡，人工维护，每个数字附来源链接 |
| `catalog/models.json` | 模型卡，每次采集从 OpenRouter 公开接口生成 |
| `catalog/model-reviews.json` | 模型测评与反馈快照（BenchGecko / AA / LMArena / 公开报道） |
| `config.example.json` | 可选的 LLM 润色配置（默认关闭） |
| `更新资讯.bat` | 一键采集并打开页面（自动检测 Python） |
| `同步到GitHub.bat` | 把本地源码同步到 `ai-radar` 仓库，触发 Pages 重建 |
| `恢复上次数据.bat` | 把 `data.js` / `data.json` 回滚到最近一次自动备份 |
| `backup/` | 每次更新自动保留最近 5 次数据，出问题可回滚 |
| `打开页面.bat` | 只打开页面，不抓取 |
| `使用说明.txt` | 给非技术同事的简明说明 |
| `使用指南.md` / `使用指南.pdf` | 一页速查，PDF 可直接打印或转发 |

## 页面功能

**资讯流**

- 今日速览：按重要度自动挑 4 条
- 按自然日分组，卡片展示标题、摘要、来源、时间、标签
- 分类（模型 / 硬件 / 技术 / 实践 / 框架）、时间（今天 / 3 天 / 7 天 / 30 天）、来源、只看未读 / 收藏
- **来源包**：左侧可按模型厂商 / 硬件 / 国产芯片 / 专家 / 框架 / 媒体 / 论文筛选，勾选状态本地保存
- 内容类型标签：发布、评测、爆料、论文、实测、教程、访谈、观点；爆料会标「未证实」
- 排序：最新优先 / 重要度优先
- 搜索标题、摘要、标签、来源；快捷键 `/` 聚焦，`Esc` 清空
- 收藏、已读状态保存在浏览器 localStorage，更新数据不丢
- **我的视图**：把分类 + 时间 + 来源 + 未读/收藏/关注 + 关键词存成快捷视图
- **只看关注**：在实体页关注模型/芯片后，首页可只显示相关动态
- 导出：当前筛选结果为 Markdown，或整份数据为 JSON

**界面与阅读**

- 桌面资讯流改为双列，昨日推荐 4 列、今日速览 2×2
- 「今日 / 昨日精选」合并成切换条，默认今日，首屏直接进入当天资讯
- 来源包改为可多选标签；来源健康默认展示 8 个，可展开全部
- 日期头吸顶；长列表有「回到顶部」；搜索支持一键清空
- 筛选生效后，资讯流上方显示可单独移除的筛选标签，避免“不知道为什么不显示”
- 非今天的日期默认折叠，点日期行展开；搜索或筛选时自动全部展开
- 刷新页面会恢复上次阅读位置（7 天内），并提示已恢复
- 键盘：`J/K` 上下移动、`O` 打开解读、`S` 收藏、`R` 切换已读、`?` 查看提示
- 收藏、关注、保存视图、复制 Markdown、导出都有 toast 反馈
- 从资料库进入实体页再返回，会恢复原来的滚动位置
- 看板 / 资料库 / 实体页统一与顶栏左边距对齐；实体页先看测评、再看参数与时间线
- 移动端筛选收进抽屉，顶部搜索独占一行，资讯流单列，不再出现“打开就是筛选面板”

![移动端](preview-mobile.png)

**昨日推荐**

- 顶部每天自动汇总昨天：条数、分类结构、一条总览，再给 4 条推荐
- 每条推荐带理由：`5 家媒体跟进`、`HN 182 分`，没有外部信号时退化为标签（如 `开源`、`Agent · 对齐`）
- 点击推荐卡片直接打开「解读」抽屉

**单条新闻「解读」**

- 摘要 + 影响判断：社区热度、情绪倾向、关注点（价格、性能、安全、算力等）
- 社区讨论：Hacker News 分数/评论数与高赞评论原文；Lobsters 评分；B 站相关视频（实验性，默认关闭）
- 多方报道：用 Bing 检索同一事件的其他媒体，合并站内跨源结果，标注来源与标题
- 本站其他来源：同一事件被多个源收录时保留的其余链接
- 抽屉里可直接收藏，`Esc` 关闭

**资料库**

- 模型卡（约 30 个，每次采集按新闻匹配生成）：厂商、上下文、输入/输出/缓存价格、上线日期、相关资讯；卡片直接显示综合测评分，实体页有**测评结果**（BenchGecko / AA / LMArena）与**评价反馈**（优点、槽点、公开报道与社区讨论）
- 测评快照在 `catalog/model-reviews.json`；只收录有可核验来源的型号，未收录的显示“暂无可靠公开测评”
- 硬件卡（14 个）：GPU / NPU / PPU 的定位、制程、显存、带宽、算力、功耗、互联、价格、发布状态与官方来源
- **硬件仪表盘**：按 GPU / NPU / PPU / 系统 / 加速器统计与筛选，并列出本月硬件事件
- 点卡片进入**实体页**：关键参数、相关资讯时间线、同类资料、信息来源；支持 `#entity/models/<id>` 深链
- **对比模式**：选中 2–4 个模型，并排比较上下文、输入/输出/缓存价格、上线日期与资讯量
- 支持搜索、模型/硬件切换

![资料库](preview-catalog.png)

![硬件仪表盘](preview-hardware.png)

**看板**

- **日历**：按月看模型/硬件发布与新闻里的发布、传闻事件；左侧圆点区分类型，点日期看当天记录
- **简报**：模型 / 硬件 / 工程实践三个角色，各 5 条 + 1 条今日必读，可导出 Markdown 发群
- **事件**：按“实体 + 标题相似度 + 72 小时窗口”聚合多源报道，展开看同一事件的不同来源
- **基准**：OpenRouter 周用量榜（token 量、份额、环比），标注数据日期与来源；LMArena / Artificial Analysis 需代理，暂未接入
- **实践**：专家流，按实测 / 教程 / 访谈 / 观点 / 有代码或数据 / 播客视频筛选

![发布日历](preview-calendar.png)

![每日简报](preview-briefs.png)

![事件聚类](preview-stories.png)

![基准追踪](preview-benchmarks.png)

![模型对比](preview-compare.png)

![实体页](preview-entity.png)

**周总结**

- 按 ISO 周（周一到周日）自动聚合，本周标「进行中」
- 每周包含：概览、每日收录柱状图、模型 / 技术 / 框架三栏精选、本周论文、自动观察、高频主题（带环比）
- 顶部展示累计收录、周均、最近一周和近 6 周趋势
- 每周可单独导出 Markdown 周报
- 数据会滚动累积：每次运行都会合并历史条目（保留 45 天），周报会越来越完整

> 首次使用时，早于采集器上线时间的周只有零星回溯数据，会标注「回溯片段」，属于正常现象。

## 影响分析是怎么来的

「解读」抽屉不是让模型凭空点评，而是把几类可核查的信号拼起来：

| 信号 | 来源 | 说明 |
|---|---|---|
| 多方报道 | Bing 检索 + 站内跨源合并 | 按标题检索同一事件的其他媒体；同域名、工具文档、百科/词典类结果会被剔除 |
| 社区讨论 | Hacker News（Algolia API） | 分数、评论数、高赞评论原文 |
| 社区讨论 | Lobsters | 评分与评论数 |
| 站内热度 | 本站数据 | 同一事件被几个源收录、重要度评分 |
| 视频讨论 | B 站（实验） | 相关视频播放量与热门评论，默认关闭 |

在 `sources/_global.json` 的 `impact` 段控制采集范围：

```json
"impact": {
  "enabled": true,
  "days": 3,          // 富化最近 3 天的条目
  "maxPerDay": 5,     // 每天最多 5 条
  "weekPicks": 3,     // 另外补 3 条本周重点
  "maxRelated": 5,
  "bing": true,
  "hn": true,
  "lobsters": true,
  "bilibili": false
}
```

只富化头部条目，单次约 15–30 秒；结果会写进 `data.js` 并在后续运行中复用，不会重复抓取。

**网络说明**：Hacker News 在部分网络下会超时，采集器会在连续失败后自动跳过，并在页面提示「本轮没有抓取到公开社区讨论」，不影响资讯流和周报。要更稳定的社区数据，可点页面右上角 ⚙ 填写本机代理，保存为 `proxy.json` 后下一次更新生效。

## 信息源

默认 26 个源，按 `pack` 分组，国内可直连的为主：

| Pack | 源 |
|---|---|
| 模型厂商 | OpenAI、Anthropic、Google AI、OpenRouter 新模型 |
| 硬件 / 算力 | TechPowerUp、Chips and Cheese、Phoronix、ServeTheHome、DigiTimes |
| 国产芯片 | 芯东西、雷峰网、DigiTimes |
| 专家 / 实践 | Simon Willison、Interconnects、Ahead of AI、Latent Space、One Useful Thing、Eugene Yan |
| 论文 | arXiv cs.CL / cs.LG |
| 框架 | PyPI 版本（vLLM、SGLang、Transformers、LangChain、LiteLLM、Triton）、PyTorch Blog |
| 中文媒体 | 量子位、36氪、IT之家、InfoQ、Solidot |

配置拆成 `sources/` 目录，一个主题一个文件，`_global.json` 放全局过滤与影响分析：

```text
sources/
├── _global.json       过滤词、影响分析、保留天数
├── models.json        模型厂商（含 Hugging Face / DeepMind 可选）
├── hardware.json      硬件 / 算力（含 VideoCardz 可选）
├── china-chips.json   国产芯片
├── experts.json       专家实践（含 Import AI / TheZvi 可选）
├── framework.json     框架与版本
├── media.json         中文媒体
└── papers.json        arXiv
```

每个包文件都有 `enabled` 开关；`sources` 里可以：

- 增删源、调整 `weight`（影响重要度）、`maxItems`
- 用 `requireAi` 只保留标题命中的 AI 资讯（泛科技源用）
- 用 `requireKeywords` 只保留硬件相关条目（TechPowerUp / Phoronix 等）
- 用 `excludeUrl` 排除栏目页 / 视频页
- `_global.json` 的 `filters.noise` 里加词，过滤招聘、融资、促销、活动等噪声

页面左侧「来源包」可以按包只看某一类来源；勾选状态存在浏览器本地。

### 海外源（可选）

`optionalSources` 里预置了 Hugging Face、DeepMind、VideoCardz、Import AI、TheZvi，国内直连会超时或被 403。若本机有代理：

1. 点页面右上角 ⚙，填写代理地址，保存为 `proxy.json`（放在 AI雷达 根目录）
2. 打开对应的 `sources/models.json`、`sources/hardware.json` 或 `sources/experts.json`，把该源的 `enabled` 改为 `true`
3. 重新运行 `更新资讯.bat`

![代理设置](preview-settings.png)

也可以给单个源写死代理：

```json
{
  "id": "videocardz",
  "enabled": true,
  "proxy": "http://127.0.0.1:7890"
}
```

把 `enabled` 改为 `true`，`proxy` 改成本机代理端口即可。抓取失败的源不会影响其他源，右侧「来源健康度」会体现。

## 可选的 LLM 润色

默认关闭，只用规则生成周报。若想让「概览」和「观察」更自然：

```bash
copy config.example.json config.json
set DEEPSEEK_API_KEY=sk-xxxx
python collector.py
```

`config.json` 里可改 `base_url` / `model`，兼容任何 OpenAI 风格的 `/v1/chat/completions` 接口。
每次只对最近的 4 个周报各发一次请求（约 26 条标题+摘要），成本可以忽略。接口失败会自动回退到规则总结。

## 同步到 GitHub

在线页面：https://jaker1980323-del.github.io/ai-radar/

本地改完代码或页面后，把源码推到 `main`，GitHub Actions 会自动重建 Pages：

1. 新建一个 Fine-grained Token（只需要 Contents + Workflows 的 Read and write，有效期建议 90 天）
2. 把 Token 保存到本目录的 `github-token.txt`（已被 `.gitignore` 忽略）
3. 双击 `同步到GitHub.bat`

脚本会：

- 对比本地和仓库的树，内容没变就不提交
- 有变化时创建一个提交并更新 `main`
- 触发 Pages 工作流，1–3 分钟后线上页面更新

Token 只存在本地，不要提交到仓库；如果怀疑泄露，去 GitHub 撤销后重新生成。

## 发布成链接

页面是纯静态的，可以放到任意静态托管，让其他电脑直接用浏览器打开：

- `AI雷达-单文件.html`：数据已内联，单个文件即可打开/上传
- `dist/index.html`：站点入口，适合 Netlify Drop / GitHub Pages / 公司 Web 服务器
- `AI雷达-网页发布包.zip`：直接拖到 [Netlify Drop](https://app.netlify.com/drop) 即可得到 `https://xxx.netlify.app`

更新链接内容：重新采集 → `python scripts/build_singlefile.py` → 重新上传 `dist/index.html`。详细步骤和临时隧道说明见 [发布说明.md](发布说明.md)。

## 测试

```bash
python -m unittest discover -s tests -v
```

覆盖分类、内容类型、别名边界、事件聚类与中文分词；改规则后先跑一遍再重新采集。

## 采集规则

- **去重**：URL 规范化 + 标题归一化；跨源近似标题（同一事件）合并，保留权重更高的来源并标注「+N 家报道」；版本号不同（如 gpt-5 / gpt-5.1）不会被误合并
- **分类**：模型 / 硬件 / 技术 / 实践 / 框架；`pack` 决定来源倾向（硬件包直接进硬件，专家包直接进实践），其余按关键词加权
- **内容类型**：发布 / 评测 / 爆料 / 论文 / 实测 / 教程 / 访谈 / 观点 / 硬件 / 商业；爆料单独标记「未证实」
- **硬件源过滤**：TechPowerUp、Phoronix 等用 `requireKeywords` 只保留 GPU / NPU / HBM / 加速器相关，促销与游戏内容直接丢弃
- **写入**：先写临时文件再原子替换；每次更新前把旧数据备份到 `backup/`，保留最近 5 次
- **来源噪声**：OpenRouter 的 `Latest` 别名不进入资讯流；它只是同一模型的入口，不是新发布
- **打分**：来源权重 + 分类 + 标签数 + 时效衰减 + 发布类动词，用于今日速览和周报精选
- **过滤**：招聘、融资、财报、促销、活动报名、纯商务合作等噪声直接丢弃
- **时间**：统一按北京时间（Asia/Shanghai）显示；源时间明显超前（如 +2 小时）会被修正为当前时间

## 常见问题

**双击 index.html 打开是空白 / 没有数据？**
说明 `data.js` 还没生成，先运行一次 `更新资讯.bat`。页面所有内容都来自这个文件。

**页面上的「更新」按钮点了没反应？**
它只会弹出说明：页面是静态快照，需要运行采集脚本重新生成数据。

**「解读」里没有社区讨论 / 多方报道？**
影响分析只覆盖最近几天的头部条目；如果 Hacker News 或 Bing 当时不可达，也会显示为空。重新运行一次采集即可补上（已抓到的会缓存，不会重复请求）。

**提示 Python 未找到？**
安装 Python 3.9+ 并勾选「Add to PATH」；或直接编辑 `更新资讯.bat`，把 `PY` 改成 python.exe 的完整路径。

**想每天自动更新？**
用 Windows「任务计划程序」新建任务，操作为 `更新资讯.bat`，起始位置填本目录，设定每天 08:30 触发即可。

**换电脑 / 备份？**
整个文件夹拷走即可。`data.js` 自带历史（45 天），收藏和已读状态存在浏览器里，不随文件夹迁移。

**数据版权**
只保存标题、短摘要和原文链接，正文请点击卡片跳转原站阅读。
