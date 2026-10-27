---
name: decksay
description: 面向使用编程 Agent 的技术分享者，通过对话制作和修改独立 HTML 演示稿；可直接根据主题或材料从零设计，也可沿用 PPT/Keynote 模板或转换已有演示稿。支持讲述备注、逐条提示、macOS .key 输入及按需混合导出 PPTX，可选 PageOn MCP 或手动上传增加可视化编辑。
---

# DeckSay

通过编程 Agent 对话制作 HTML 演示稿：有模板就沿用，没有模板就根据内容设计。面向技术分享、架构评审和团队培训，主要交付独立 HTML 与可维护源码，按需交付 PPTX。这是带构建工具的 Agent 工作流；视觉设计、模板分析、内容组织与页面创作由 Agent 完成，不承诺任意 PPT 无损往返。

## 先确定来源与方向

- **主题或材料 → HTML（无模板）**：根据分享目标、受众、时长和风格要求组织内容，设计统一视觉系统；模板不是前置条件。已有信息足够时直接制作，仅在影响核心内容的关键信息缺失时询问。
- **模板 + 内容 → HTML**：模板负责视觉规范，用户材料负责内容。
- **PPT/PPTX → HTML**：原稿负责页面顺序、内容、图表关系、备注和媒体；转为 HTML 后补充演示交互。
- **Keynote `.key` → HTML/PPTX**：支持单文件和包目录形式的 `.key`。先按 [Keynote 输入](references/keynote-workflow.md) 用本地 Keynote 导出 PPTX，再走现有流程；Keynote 模板同样可作为模板输入。不直接解析 `.iwa`，不支持输出 `.key`。
- **HTML → PPTX**：指定的最终 HTML 是内容和布局依据；指定 PPT 模板提供母版、字体、配色及类似图示组件。
- **PPT → PPT**：保留源稿语义与备注，映射至目标模板。默认输出 `.pptx`；旧二进制 `.ppt` 需先由可用办公软件转换，不能改扩展名假装转换成功。

先记录实际输入、输出路径、可选模板、目标或实际页面数和内容来源。无模板时记录本次设计选择，不要求用户补交 PPT。用户指定“最终版”时以该文件为准，不凭文件名、修改时间或旧源码猜测。内容有多个版本时先比对页面、截图、讲述备注；仅有影响输出的冲突才询问。

## 执行路径

1. 无模板创作时，按 [HTML 工作流](references/html-workflow.md) 的无模板设计约定建立大纲和视觉系统，跳过 PPT 检查。输入为 `.key` 时先完成上述转换，保留原件与转换检查结果。有模板或源稿时检查尺寸、主题、母版、版式、字体、封面、章节页、正文及图示；可用 `scripts/inspect_pptx.py` 获取结构清单，它不会渲染、转换页面，也不会解析所有 SmartArt/图表语义。
2. 转换已有稿时建立逐页映射：源页面 ID → 目标页面 → 版式/组件 → 备注 → 媒体 → 转换策略，禁止遗漏章节页、结束页、回流连线或截图。无模板创作时建立逐页大纲，记录每页核心观点、支持材料、版式和讲稿。
3. 输出 HTML 时读 [HTML 工作流](references/html-workflow.md)，使用随附构建器和独立运行时；已有项目有构建器时优先沿用，避免另建一套。
4. 输出 PPTX 时读 [PPT 混合转换](references/ppt-workflow.md)。在当前环境使用可用的演示稿工具读取、导入模板及导出；不臆造 API。可用 Presentations 技能时读取其本地实现文档，用户指定的本地输出与混合可编辑策略优先。
5. 读取 [经验与验收](references/lessons-and-checks.md)。构建/结构检查、视觉检查、PowerPoint/WPS 放映检查分别报告；未运行的检查明确标记。
6. 用户需要 HTML 可视化编辑时，读取 [PageOn 可选增强](references/pageon-editing.md)。支持已连接的 MCP 和用户手动上传两条路径，基础 HTML 可独立交付。

## 不变的交付规则

- 优先复用模板中相似的架构图、阶段流程、卡片和章节样式，同时保留源稿布局与图表语义。找不到合适组件时按模板视觉系统补齐，不能为了套版改变顺序、删线或将横向流程随意拆行。
- 文字、简单图形和连线默认可编辑；复杂图表可用独立 SVG/高分辨率图片，标题和周边文字仍保留为原生元素。不能默认整页截图。
- 讲述提示分为 `cues`（空格逐条展示的短文字）与 `notes`（N 查看、PPT 演讲者备注中的完整讲稿）。不把整段讲稿放上投影正文，也不自动添加角色、贴纸、批注动画或随机出场。
- 完整提示稿使用底部非模态面板：N 从屏幕下方向上滑入，N / Esc 向下收起，无全屏遮罩或背景模糊，不使用居中弹窗。展开时允许左右键翻页并同步讲稿；长稿在面板内滚动，减少动态效果偏好下直接切换。
- 提示稿主题与正文统一：有模板时依据模板的背景、文字、强调色、字体和装饰风格；无模板时依据用户的风格要求。用户未指定时沿用本次正文的设计选择，不另套固定配色。用户明确覆盖某项样式时优先执行。将共享主题及提示稿变量写入 `source/theme.css` 的 `:root`，提示稿位于画布外，不能只依赖 `.slide` 内的样式继承。
- 原始正文、截图、已确认措辞和图表数据不因转换被改写。讲稿可按用户意图整理为“问题引入 → 讲述要点 → 可选展开”，问题应贴合该页，不能强加每页同一种文案。
- 内容、样式和交互落到源文件，再生成 HTML。现成文件里有尚未回源的修改，先对齐再构建。
- HTML 不新增常驻底部工具栏、后页标题、页码或快捷键按钮。新稿默认使用 `viewport: "responsive"`：背景铺满视口、页眉与页脚分别锚定上下边缘，文字、Logo 和图表保持等比。导入的固定 SVG 还需拆分背景与前景并调整布局；仅切换画布模式不能完成适配。用户要求严格保留固定画布时使用 `contain`，明确可能留边。具体约定见 [HTML 工作流](references/html-workflow.md)。
- PageOn 是可选增强：用户明确要求用 PageOn 处理指定 HTML 时执行；仅要求本地编辑而未选择外部服务时，先交付基础文件并说明可选路径。保留基础 HTML 和源码，将增强结果另存。连接 MCP 不代表同意付费；不承诺编辑器、角色批注或网页动画可迁移为原生 PPT 功能。
- 不自动打开浏览器或办公软件做视觉/放映验证。用户指定 `.key` 要求转换时，可为完成该转换调用本地 Keynote，提前说明它会打开工作副本；只更新 skill、检查环境或运行自测时不启动 Keynote。普通构建和无浏览器结构测试可直接运行。

## 快速使用

以下路径均相对本 skill，`<skill>` 是实际安装目录。项目路径由当前任务决定，不能沿用历史案例的绝对路径。

```sh
python3 <skill>/scripts/convert_keynote.py /absolute/input.key --output /absolute/work/imported.pptx --check
python3 <skill>/scripts/convert_keynote.py /absolute/input.key --output /absolute/work/imported.pptx
python3 <skill>/scripts/inspect_pptx.py /absolute/template.pptx --output /absolute/work/template-audit.json
python3 <skill>/scripts/init_project.py /absolute/work/my-talk --title "分享主题"
python3 <skill>/scripts/build_html.py /absolute/work/my-talk
python3 <skill>/scripts/build_html.py /absolute/work/my-talk --check
```

前两条仅用于 `.key` 输入；`--check` 不启动 Keynote，实际转换需要 macOS、已安装 Keynote 及系统自动化权限。转换后的 PPTX 作为后续检查和内容映射的输入。无模板时直接从 `init_project.py` 开始。初始化只创建演示外壳和两页示例，必须用本次内容替换，并按模板或本次设计调整 `source/theme.css`。构建器不自动识别并重建 PPT 页面；具体内容创作与图表映射由执行本 skill 的 agent 完成。

## 修改工具后的检查

```sh
python3 <skill>/scripts/self_test.py
node <skill>/scripts/test_runtime.cjs
```

前者检查构建一致性、资源与跳转完整性、PPT 页面顺序及备注提取，并模拟 Keynote 导出测试副本隔离、校验与失败处理；后者检查提示/翻页状态、键盘路由，以及无工具栏 DOM 下的初始化与视口缩放。两者都不启动浏览器或 Keynote，也不替代真实 `.key` 转换、视觉或放映验收。使用当前可用的 Python 3.9+ 和 Node.js。

## 最终交付

交付 HTML/PPTX 和可维护源码位置，指出实际采用的混合策略与尚未验证的行为。保持本次任务规模，不自动生成用户未要求的其他格式、发布到外部服务或覆盖源稿。

生成 HTML 后，在聊天回复中说明使用方法：←/→ 翻页；Space 逐条展示当前页提示，耗尽后再按一次翻页；F 全屏；O 打开/关闭左侧缩略图目录；N 从底部展开/收起完整提示稿，展开时仍可左右翻页；Esc 关闭面板。快捷键说明不放在演示页面常驻展示。
