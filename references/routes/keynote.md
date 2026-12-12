# Apple Keynote 输入

支持 `.key` 作为内容源或模板，先经 Keynote 原生导出 `.pptx`，再按本 skill 的 PPT/HTML 流程处理。输入可以是单个 `.key` 文件，也可以是 Finder 显示为一个文件的 `.key` 包目录。此入口不读取或猜测 `.iwa` 内部协议，不将文件改扩展名假装完成转换，也不使用 Keynote 自带 HTML 导出来代替本 skill 的独立运行时。

## 环境与调用

自动转换需要 macOS、`osascript` 和安装在 `/Applications` 或 `~/Applications` 的 Keynote。先将 `<skill>` 换成实际技能目录，运行环境检查。

```sh
python3 <skill>/scripts/convert_keynote.py /absolute/talk.key \
  --output /absolute/work/talk-imported.pptx --check
```

这只验证路径和环境，不启动 Keynote，也不证明文件能成功打开。用户已经指定 `.key` 要求转换时，必要的 Keynote 调用属于该转换；说明会打开工作副本后执行：

```sh
python3 <skill>/scripts/convert_keynote.py /absolute/talk.key \
  --output /absolute/work/talk-imported.pptx --timeout 180
```

脚本会复制源文件/包目录，只打开副本，导出后关闭副本而不保存；不主动激活或退出 Keynote，不关闭用户其他文档。Keynote 启动或系统权限提示仍可能出现在屏幕上。只维护 skill 或做环境检查时不执行转换。

输出路径必须是新的 `.pptx`，不能位于源 `.key` 包目录内。导出先写入工作目录，待 PPTX 结构、有效尺寸和页数校验通过后才发布到目标路径。已有目标不会被覆盖，包括转换期间被其他进程创建的目标。

## 检查与后续处理

命令成功时向标准输出返回 JSON，包含源路径、目标路径、Keynote 页数/有备注页数/跳过页数、完整 PPTX 检查清单和警告。需要记录时可保存此输出到项目工作目录。

- 页数不同或 PPTX 无法解析：视为转换失败，不发布目标。
- 有备注页数或隐藏页数不同：返回警告，逐页核对；不能把数量相同当作备注文字或页面对应关系完全一致。
- `.key → HTML`：以原稿内容为准，从已检查的 PPTX 建立页面映射和 HTML 源码，然后按 [HTML 构建](html.md#项目与构建)生成。
- `.key → PPTX`：可交付原生导出结果；如还需套模板，再按 [PPT 工作流](ppt.md) 处理。
- Keynote 中的字体、图表、透明渐变、媒体、Magic Move 与其他动画可能在导出中变化。按本次交付要求核对这些区域；结构校验不等于视觉或播放验收。复杂区域仍按混合策略处理，不能默认整页截图。
- 若用户只要求 HTML，PPTX 是工作中间文件，不必额外交付。

## 失败时

没有 macOS/Keynote 时，使用用户已有的 Keynote 导出 PPTX；没有可用导出文件时说明依赖缺口，不上传第三方转换服务。密码保护、打开错误、系统自动化权限拒绝（`-1743`）会报告原生错误或对应处理方法；不将密码放进命令行或源码。

默认 180 秒超时。失败时保留工作副本和可能存在的部分导出，错误信息包含目录路径。超时后 Keynote 可能仍在处理该副本；先核对应用状态再重试，不杀死 Keynote，不盲目循环重试。失败目录中的文件不视为正式输出。
