# DeckSay

简体中文 | [English](README.en.md)

**你说想法，Agent 用代码做演示稿。**

DeckSay 是面向技术分享者的开源 Agent skill。提供主题、文档或大纲，就能通过对话组织内容、设计页面和调整图表，得到可持续维护的 HTML 源码与演示文件。有公司模板、大会模板或已有演示稿时，也能沿用其视觉规范。**PPT 模板是可选输入。**

> “大会只给了 PPT 模板。请沿用它的视觉风格，根据我的技术分享材料制作 HTML 演示稿，并保留讲稿。之后我会通过对话继续修改。”

核心工作流：

```text
主题 / 分享材料 + 可选的 PPTX / Keynote 模板
                ↓
      Agent 设计或沿用风格、组织内容、编写页面
                ↓
       HTML/CSS/JS 源码 → 独立 HTML 演示稿
                ↑                 ↓
             对话修改       可选 PageOn 可视化编辑
                                  ↓
                       将确认的修改同步回源码

需要 PPTX 时：按混合策略重建文字、图形与复杂图表
```

## 适合什么场景

| 场景 | 可以怎样使用 |
|---|---|
| 从主题开始创作 | 没有模板，直接根据主题、文档或大纲设计完整 HTML 演示稿 |
| 大会技术分享 | 主办方只提供 PPT/Keynote 模板，沿用品牌规范制作 HTML 演示稿 |
| 公司内部分享 | 将技术文档、代码片段和架构材料整理成统一风格的演示稿 |
| 架构评审与方案讨论 | 用对话修改节点、流程、对比表和讲述顺序，同时保留源码便于追踪 |
| 同一主题多次演讲 | 基于一份内容维护短讲、完整分享和不同受众版本 |
| 团队培训 | 结合截图、代码和逐条提示组织课程，并持续更新 |
| 旧稿更新与换模板 | 盘点已有内容、图表和备注，映射到新模板，按需交付 HTML 或 PPTX |

## 能力与边界

| 输入或输出 | 当前处理方式 |
|---|---|
| 主题或材料 → HTML | 无需模板，Agent 组织内容并设计配色、字体、版式和图表 |
| 模板 + 新内容 → HTML | Agent 分析视觉规范并编写逐页内容，随附工具负责构建 |
| 已有 `.pptx` → HTML | 提取结构清单，Agent 完成内容和图表映射 |
| Apple Keynote `.key` | macOS 上通过已安装的 Keynote 导出 PPTX 后接入；支持文件和包目录 |
| 旧 `.ppt` | 需先用可用办公软件转换为 PPTX，未附带二进制 PPT 转换器 |
| HTML → PPTX / PPT 换模板 | Agent 使用环境中可用的演示稿工具重建；文字和简单图形优先原生可编辑，复杂区域可用图片 |
| HTML 页面内编辑 | 可选 PageOn MCP 或手动上传，增强文件可下载到本地继续编辑 |

这是 **Agent skill 加构建工具**。它没有一条命令就能无损重建任意 PPT 的转换引擎，也未附带通用 PPTX 导出器。输出质量取决于 Agent 的模型能力、模板解析、素材质量和逐页核对；结构检查通过不等于视觉还原完成。

Keynote 转换需要 macOS、Keynote 和系统自动化权限；转换失败、超时、文件损坏或页数不一致时停止该转换，不把部分文件作为成品。备注或隐藏页数量差异会给出警告。其他系统可使用手动导出的 PPTX。详见 [Keynote 输入说明](references/routes/keynote.md)。

## 开始使用

### 交给你的编程 Agent

下载或克隆项目：

```sh
git clone https://github.com/anthonyli/decksay.git
cd decksay
```

将包含 `SKILL.md`、`scripts/`、`assets/`、`references/` 的目录安装到客户端支持的 skills 位置，安装目录命名为 `decksay`。许可证一并保留。各客户端的 skill 安装位置与调用方式以其文档为准。

也可以直接在当前项目中告诉 Agent：

> 阅读本项目的 `SKILL.md`，按 DeckSay 工作流执行。没有 PPT 模板，请根据 `materials/talk.md` 制作一份面向后端工程师、时长 20 分钟的技术分享。采用简洁浅色风格，包含架构图和代码示例，交付独立 HTML 和源码。

有模板时：

> 阅读本项目的 `SKILL.md`，按 DeckSay 工作流执行。模板是 `materials/company-template.pptx`，内容是 `materials/talk.md`。制作一份 20 分钟的技术分享，交付独立 HTML 和可维护源码。

后续修改示例：

> 保留模板配色和已确认的正文，把第 5 页改成三阶段流程，保留最后一步返回第一步的反馈箭头。修改源码后重新构建。

> 按当前最终 HTML 制作 PPTX。文字和简单图形可编辑，复杂架构图优先保持视觉效果，完整讲稿放到对应页备注。

### 本地工具

核心脚本使用 Python 3.9+ 标准库；运行交互自测另需 Node.js。基础构建不需要 PageOn 账号、API key 或 npm 安装。模板分析与页面创作由你使用的 Agent 执行。

在仓库根目录运行：

```sh
# 创建演示项目：只有外壳和两页示例，尚未套用你的模板
python3 scripts/init_project.py work/my-talk --title "我的技术分享"

# 由 Agent 修改 work/my-talk/source/ 后构建
python3 scripts/build_html.py work/my-talk
python3 scripts/build_html.py work/my-talk --check

# 可选：先盘点 PPTX 的页面、备注与媒体
python3 scripts/inspect_pptx.py /absolute/template.pptx --output work/template-audit.json
```

输出为 `work/my-talk/dist/index.html`，源码在 `work/my-talk/source/`。初始化项目中的运行时是副本；更新本 skill 不会自动更新已有演示稿。

HTML 默认支持：

| 快捷键 | 行为 |
|---|---|
| ← / → | 上一页 / 下一页 |
| Space | 逐条显示本页提示，耗尽后再按一次翻页 |
| F | 全屏 |
| O | 左侧缩略图目录 |
| N | 从底部滑出 / 收起当前页完整提示稿 |
| Esc | 关闭面板 |

默认不显示常驻底部工具栏。完整提示稿从底部向上滑入，展开时仍可左右翻页，讲稿随页面更新；长稿可在面板内滚动。备注与提示显示在当前屏幕，投屏时观众可见。资源全部内联或随包提供后才能离线使用；外部字体、脚本、视频需要另外核对。

讲稿、目录、逐条提示和全屏失败提示使用固定的黑白灰界面。目录保留原稿缩略图，页码和标题放在图旁。用方向键选页，按 Enter 跳转。已有项目可按[放映界面升级说明](references/common/controls.md#只改界面或升级旧稿)在副本中合并新外壳与运行脚本。

## 可选：用 PageOn 在页面里编辑

希望生成后还能直接点选修改，可使用 [PageOn](https://pageon.cc)：

- **MCP**：按 [官方连接说明](https://pageon.cc/docs/mcp) 配置后，让 Agent 对指定 HTML 增加编辑能力，另存增强文件。
- **手动上传**：将生成的 HTML 上传到 PageOn，编辑后下载 HTML，在本地继续使用支持的编辑功能。

标准增强提供基础文字/SVG 文字编辑和文字备注；高级离线工具等能力按 PageOn 当前方案提供。DeckSay 不依赖该服务，调用它会把所选文件发送到 PageOn。连接或安装本 skill 不自动授权付费功能。

可直接对 Agent 说：

> 使用 PageOn MCP 的免费标准增强处理 `work/my-talk/dist/index.html`，允许将该文件发送到 PageOn。保留原文件，增强结果另存为 `index.editable.html`，不使用付费功能。

PageOn 保存的修改不会自动更新本项目源码。下次让 Agent 修改或重建前，应先合并已确认的页面编辑。接入步骤、失败处理与兼容性检查见 [PageOn 可选增强](references/tools/pageon.md)。

## 归档成稿

需要归档时，指定项目和要保留的版本。DeckSay 将完成的 HTML 放入 `archive/YYYY-MM-DD/<项目>/`，保留放映版、可编辑版和演示中关联的独立 HTML。原始 PPT 和录音等私有材料可另存到 `private/<项目>/`。归档前后核对文件、媒体和跨稿链接，清理范围遵循用户授权。详见[项目归档](references/common/archiving.md)。

## 项目结构与验证

```text
SKILL.md       Agent 入口与工作流
assets/        HTML 外壳、样式、运行时和 Keynote 导出脚本
scripts/       初始化、构建、PPTX 检查、Keynote 转换与自测
references/    common/ 放映与验收，routes/ 制作与转换，tools/ 可选工具
```

```sh
python3 scripts/self_test.py
node scripts/test_runtime.cjs
```

自测检查构建、资源、页面顺序、备注、交互状态与模拟 Keynote 导出。它们不会启动浏览器或 Keynote，不代表实际 `.key` 导出、视觉效果、PageOn 编辑或 PowerPoint/WPS 放映已验收。当前 Keynote 自动转换入口仍需真实文件验证。

欢迎提交问题与改进。请参考 [贡献指南](CONTRIBUTING.md)，用可公开的最小样例说明问题，区分构建结果与视觉结果。

## 许可证

项目源码采用 [MIT License](LICENSE)。用户提供的公司模板、大会模板、字体、图片和内容保留各自的权利与授权要求，不因本项目开源而自动获得再分发授权。PageOn 等第三方服务遵循各自条款。
