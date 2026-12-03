# UI 设计审查报告

- 日期：2026-12-02
- 对象：`ai-news` 静态站（资讯流 / 周报 / 资料库 / 看板 / 实体页 / 抽屉）
- 版本：B「编辑台 + 研究台」混合风
- 方法：WrongStack `design-critique` 的「证据 + 分轴 + 排序修复」框架，gstack `design-review` 的 AI Slop 与 App UI 检查项，WCAG 2.2 AA，中文排版行长规范
- 结论：**视觉身份成立；最大问题不是“像 AI”，而是排版系统太碎、可访问性语义不足。**

## 参考规范

- [design-critique](https://github.com/wrongstack/wrongstack/blob/6c4b19d50fbe3eb07975f7672c3ebcae6ee56c58/packages/core/skills/design-critique/SKILL.md)：结构 / 排版 / 颜色 / 表面 / 状态 / 文案六轴，证据优先
- [design-review](https://github.com/garrytan/gstack/blob/9487d4c270fb0af8b2ab3e96846a80500deefb1f/design-review/SKILL.md)：AI Slop 黑名单、App UI 规则、响应式与状态检查
- [WCAG 2.2 AA](https://wcag22aa.org/conformance/)：重点看 2.5.8 Target Size（24×24 CSS px）
- [中文排版规范](https://github.com/joeseesun/qiaomu-design/blob/main/references/chinese-typography.md)：中文正文一行 22–38 字，最佳 28–32 字
- [News Design System](https://www.npmjs.com/package/@hysterical/news-design-system)：衬线标题、无衬线 UI、等宽时间/数据

> DSH 官方插件目录中没有 UI 设计类 skill；外部 skill 只作为审查规范阅读，没有安装来源不明的第三方执行型 skill。

## 执行结果（2026-12-02）

五项建议已全部落地：

| 项 | 结果 |
|---|---|
| 字号 token + 触控目标 | 可见文字字号从 16 种收到 **8 种**（10.5/11/12/14/16/18/21/24）；10.5px 节点 309 → **10**；星标 20 → 28/36，文字操作 ≥24，移动端顶栏 44 |
| 标题结构 + skip link | 增加 skip link；日期/速览为 h2，卡片标题为 h3，侧栏补隐藏 h2；视图 Tab 加 `aria-current` |
| 手机正文 + 周报行长 | 手机 body 15px、summary 14px；周报正文 583px → 476px（34em） |
| 清理旧 CSS | 删除首套旧 root 与 `.logo` 规则；旧紫/青字面量归零；body 双层渐变删除 |
| 左侧筛选 progressive disclosure | 时间/排序/来源默认折叠，点「更多筛选」展开；初始左栏只保留常用项 |
| 头条按重要度 | 每日按 `score` 选 1 条 lead（排除 codeUpdate），移到当天第一条；其余统一无衬线 |
| 真实可访问性 | Chrome AX 树：无未命名控件；landmarks 完整；Tab 第一项为 skip link；移动端关闭筛选不再把离屏 rail 放进 Tab 序 |
| CSS token 单源 | 所有 root / 主题 / 字号 token 合并到文件顶部；旧 root、logo、渐变、紫/青字面量清零 |

修复后自评：**Craft B+（8.4/10），Accessibility B，AI Slop A-**。

仍保留：`index.html` 末尾仍有一层组件修正；10.5px 还有 10 个边缘标签；NVDA 未安装（本机只有 Narrator），未做真实语音走查；已用 Chrome Accessibility Tree 和真实 Tab 走查替代。

> 下面的 Top 10 是修复前基线，修复结果以本节和上方执行表为准。

## 评分

| 维度 | 分数 | 依据 |
|---|---:|---|
| 结构 | 4.0 / 5 | 三栏、报头、速览、双列资讯有明确层级；筛选栏信息量偏大 |
| 排版 | 2.5 / 5 | 16 种字号；10.5px 节点 309 个；周报行长 44 字 |
| 颜色 | 4.5 / 5 | 纸/墨/砖红稳定；对比度通过；旧紫色仍在源码中 |
| 表面与深度 | 4.0 / 5 | 细线、无阴影、统一纸面；覆盖层规则过多 |
| 状态与边界 | 4.0 / 5 | 空态、过期、新内容、焦点、禁用均有；缺 skip link |
| 文案与语气 | 4.5 / 5 | 领域化，非通用营销词；少数空态可更具体 |
| 可访问性 | 2.5 / 5 | 标题结构断层、触控目标偏小、无 skip link |
| AI Slop | 4.0 / 5 | 无紫色渐变/三列卡片/玻璃；彩色左边线是语义化例外 |

**综合：Craft B（7.6/10），Accessibility D+。**
**一句话：它已经不像 AI 生成页，但还不像一套被严格治理过的设计系统。**

## 三项快速测试

- **灰度**：通过。去掉颜色后，报头、今日速览、前两条衬线标题仍形成层级。
- **眯眼**：通过。每个屏幕段有一个焦点：报头 / 速览 / 当天第一条。
- **替换品牌名**：通过。`今日 62 条 / 官方 2 / 模型 / 昇腾` 换到别的产品不成立，文案是领域化的。

## Top 10 发现

### 1. 字号没有形成系统（Blocking）

实测 16 种字号：

```text
9px 104 个 · 9.5px 125 个 · 10px 113 个 · 10.5px 309 个
11/11.5/11.8/12/12.5/12.7/13/15/16/18.5/21/24px
```

10.5px 成为事实上的“万能字号”，9–10.5px 承担了大部分元信息。

**替换**：收敛为 7 级 token：

```css
--fs-caption: 11px;
--fs-meta: 12px;
--fs-body: 14px;
--fs-card: 16px;
--fs-lead: 18px;
--fs-section: 21px;
--fs-brand: 24px;
```

分类、来源、时间、kind 标签统一从 9/9.5 提升到 10.5–11px，宁可减少信息，不要继续压字号。

### 2. 触控目标低于 WCAG 2.2 最小值（Blocking）

实测：

```text
收藏星标 20×20
标为已读 40×17
来源包 chip 高 20
顶栏按钮 44×34
```

WCAG 2.2 2.5.8 要求至少 24×24 CSS px，或满足间距例外。星标和文字按钮明显偏小。

**替换**：桌面最小 24×24，移动端 44×44 命中区；`.star-btn` 视觉可保持 20px，但用伪元素/内边距扩大点击区；`.read-btn` 增加上下 padding；pack chip 高度 24。

### 3. 标题结构断层（Blocking）

实测：

```text
h1：AI 雷达
h3：分类 / 焦点 / 来源包 / 状态 / 我的视图 / 时间 / 排序 / 来源 / 数据状态 / 来源健康度
h2：0
```

日期头是 `div`，卡片标题是 `a`，今日速览是 `span`。屏幕阅读器无法按“日期/新闻”跳读，且 h1 直接跳到 h3。

**替换**：

- 日期头改为 `<h2>`（或 `role="heading" aria-level="2"`）
- 卡片标题改为 `<h3><a>`，article 用 `aria-labelledby`
- 侧栏分组 h3 改为 h2，或整组用 `aria-label`
- 新增 skip link，直跳 `#mainContent`

### 4. 手机正文与摘要仍偏小（High）

```text
body 14px
summary 12.7px
card meta 10.5px
```

桌面可接受，手机长读偏累。

**替换**：移动端 body 15px、summary 13.5–14px、meta 11.5px；只在桌面保留 12.7 的摘要。

### 5. 周报正文行长过长（High）

实测 `.wk-overview`：

```text
宽度 583px
字号 13.2px
中文约 44 字 / 行
```

中文舒适区 28–32 字，44 字明显偏长。

**替换**：`max-width: 34em`（约 450px），不要用 `82ch` 这种拉丁字符度量；实体页说明、简报必读段落同样处理。

### 6. 没有 skip link 和真正的导航 landmark（High）

```text
header 3 个 · main 1 个 · nav 0 个 · aside 3 个 · footer 2 个
skip link：无
```

键盘用户从页首进入后，需要穿过搜索、设置、主题、导出、全部筛选控件才能到正文。

**替换**：

- 第一条可聚焦元素：`跳到正文`
- 顶层 Tab 包进 `<nav aria-label="视图">`，当前项 `aria-current="page"`
- 顶栏改 `<header>`，内容区 `id="mainContent"`
- 过滤栏的每个分组用 `aria-labelledby`

### 7. “头条”由时间决定，不是重要度（High）

桌面每天前两条使用衬线 18.5px，但顺序是发布时间倒序，不是重要度。最新的一条可能是低价值代码提交，却获得了头条视觉权重。

**替换**：两种方案选一：

- 视觉头衔改成“最新”，只给 1 条，避免暗示重要性
- 或按 `score` 选择当天第 1 条作为 lead，其余统一无衬线

不能既按时间排，又用头条样式。

### 8. 分类/kind 标签仍偏小（Medium）

`cat-tag` 9px、`kind-chip` 9px、`official` 9px；在 1440px 截图中需要凑近看。

**替换**：统一 10.5px；官方标记单独用 11px 墨色左边线，与普通标签区分。

### 9. 设计 token 被覆盖层稀释（Medium）

`index.html` 仍保留旧的紫色/青色字面量，最终视觉靠末尾约 20KB 覆盖层修正；颜色、圆角、间距不是单一来源。

**替换**：

- 保留一份 `:root` / `[data-theme]` token，删除旧组件里的字面量
- 覆盖层中的规则合并回组件段
- 增加一个简单的 token lint：禁止组件段出现 `#` 颜色和裸 `13px/14px` 字号

### 10. 左侧筛选栏认知负担偏高（Medium）

桌面左栏同时有分类、焦点、来源包、3 个开关、快捷键、我的视图、时间、排序、来源、重置。常用任务（今天/未读/昇腾）被埋在多个分组里。

**替换**：

- 第一屏只保留：分类、焦点、状态
- 「来源包 / 时间 / 排序 / 来源」折叠到「更多筛选」
- 移动端保持现在的抽屉结构

## 已经做得好的

- 纸/墨/砖红的颜色方向明确，没有 AI 紫和渐变
- 前两条衬线、其余无衬线的 B 方案在灰度下层级成立
- 卡片无边框、细线分隔，不是通用 SaaS 卡片网格
- 报头日期 + 今日条数 + 官方数，日报身份清楚
- 焦点可见、抽屉/弹窗焦点循环、减少动态效果都已补
- 文案领域化，不是“赋能/一站式”模板话

## 未验证

- 真实屏幕阅读器（NVDA / VoiceOver）走查
- 200% 浏览器缩放
- Safari / Firefox 下 SimSun 回退与 `color-mix` 支持
- 734 个 dim 文本节点的逐项对比度（抽样通过）

## 建议顺序

1. 字号 token + 触控目标
2. 标题结构与 skip link
3. 手机正文字号 + 周报行长
4. 清理旧 CSS 与紫色字面量
5. 左侧筛选 progressive disclosure

前 3 项是真正影响每天使用和无障碍的，不需要再换视觉方向。
