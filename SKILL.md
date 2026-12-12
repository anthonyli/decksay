---
name: decksay
description: 制作、修订或归档独立 HTML 演示稿，支持从主题、材料或模板创作，转换已有 PPT 或 macOS Keynote 稿件，调整放映目录、讲稿与逐条提示。可按需混合导出 PPTX，或用 PageOn 为 HTML 增加页面内编辑。
---

# DeckSay

先确定要交付的格式、输入文件和用户认定的版本。只改一处时直达对应规则，保留已确认的部分。材料足够就开始，只有影响结果的缺口或冲突才询问。

## 按任务选择

| 用户要做什么 | 从哪里开始 |
|---|---|
| 从主题、文档或代码做 HTML | 按[无模板设计](references/routes/html.md#无模板设计)确定受众、时长、逐页大纲与视觉风格，无需先做 PPT。 |
| 沿用模板或将已有演示稿转为 HTML | 按[模板与源稿](references/routes/html.md#沿用模板或源稿)区分布局和内容。涉及 PPT 时先[检查输入](references/routes/ppt.md#输入检查)。 |
| 修改现有 HTML | 先比对成品与源码，沿用[项目结构和构建流程](references/routes/html.md#项目与构建)。 |
| 只改放映界面、快捷键或给旧稿升级 | 直达[放映界面](references/common/controls.md)。沿用固定的中性界面，保留正文设计。 |
| 从 HTML 导出 PPTX，或给 PPT 换模板 | 按[混合转换](references/routes/ppt.md)保留原稿布局和备注，文字与简单图形优先可编辑，复杂图表单独处理。 |
| 输入是 Keynote 文件或包目录 | 先按[Keynote 输入](references/routes/keynote.md)在 macOS 上将工作副本导出为 PPTX，再接入目标流程。不输出 `.key`。 |
| 在 HTML 页面内编辑 | 用户明确选择 PageOn 时按[可选编辑增强](references/tools/pageon.md)使用 MCP 或手动上传。增强结果另存，付费另需明确授权。 |
| 归档已完成的演示稿 | 按[项目归档](references/common/archiving.md)选择成品 HTML，按日期和项目保存，验证离线资源与跨稿跳转后再按授权清理。 |

## 制作与交付

- 记录实际输入、模板、内容来源、页数及输出路径。用户指定的最终版优先，核对页面、截图与备注后再将已确认的手工编辑同步回源码。保留原件。
- 转换时逐页对应源页面 ID、目标页、版式、图表、备注、媒体与处理方式。保留章节、结束页、数据、已确认措辞和回流线。依内容选用相似的模板组件，避免默认整页截图。
- HTML 用 `cues` 放空格逐条展示的短提示，用 `notes` 放完整讲稿。两者投屏可见。新稿默认响应式布局，正文不加常驻工具栏。
- 按[验收清单](references/common/checks.md)检查本次改动。维护技能时运行[自测](references/common/checks.md#维护技能时的自测)。默认运行本地构建和结构检查，浏览器或办公软件放映验证需用户授权。用户指定 `.key` 转换时先说明会打开工作副本，再调用本地 Keynote。
- 交付所需文件、可维护源码位置、转换取舍及实际验证范围。HTML 在聊天中说明[快捷键](references/common/controls.md#快捷键)。只做用户要求的格式，不自动发布或上传。
