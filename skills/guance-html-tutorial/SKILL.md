---
name: guance-html-tutorial
description: >-
  Generate polished, strictly accurate, 100% offline single-file HTML customer
  tutorials for Guance (观测云) technical support and customer delivery. Use when
  converting an official Guance article, doc page, or screenshots into a
  customer-facing hands-on guide (e.g. Log Monitor, DataKit, Pipeline, DQL,
  Kubernetes, APM, OpenAPI) with optional collapsible interactive tools and
  automated offline image bundling + QA verification.
metadata:
  version: 1.0.0
---

# 观测云 HTML 教程（Guance HTML Tutorial）

用于将观测云官方文档、学堂文章或控制台截图整理为**可直接交付客户的离线单文件交互式 HTML 实操教程**，确保技术严谨、界面克制、零内部痕迹且开箱即用。

## 适用场景与触发

- 客户技术支持需要沉淀标准实操手册（如日志监控器、DataKit 安装、Pipeline 切割、DQL 查询、K8s 采集、APM 接入、OpenAPI 调用等）。
- 需要将散乱或偏概念化的官方文档重构为“客户照着点就能跑通”的端到端交付件。

---

## 核心规范（必须严格遵守）

### 1. 设计原则（专业、简洁、克制）
- 以**客户完成实际操作**为第一目标，而不是展示网页炫技效果。
- 采用成熟产品帮助中心风格（三栏布局：左侧步骤导航 + 中间正文 + 右侧本页目录，移动端自适应抽屉），保持统一的品牌配色（主色 `#ff6600`、辅助蓝 `#2563eb`）、字体、间距与组件规范。
- 减少不必要的渐变、重阴影、Emoji 和装饰性徽章。
- **信息分层**：
  - **第一层（默认展开）**：前置准备 → 分步操作主线 → 结果验收 → 常见问题排查。
  - **第二层（`<details>` 按需折叠）**：配置生成器、阈值模拟器、语句清洗器、交互排查向导等进阶辅助工具，避免新客户首屏过载。

### 2. 内容原则（技术严谨第一）
- **严格依据原始文档与实际截图**：禁止自行编造未确认的产品功能、参数名、API 接口、语法或平台限制；第三方平台（如企微/钉钉/飞书）的频控等动态规则需注明「以对应平台官方最新文档为准」。
- **读取每一张原文档截图**：关键字段、按钮文案、路径、默认限制往往只在截图中出现，必须逐图核实后再写入参数表与步骤说明。
- **每个核心步骤四要素齐全**：
  1. 控制台操作路径（如 `监控 › 通知对象管理 › 新建通知对象`）
  2. 核心配置参数与注意事项
  3. 对应控制台实拍截图（支持点击放大）
  4. 明确可验证的「预期结果」
- **头部元信息必备**：适用角色、适用部署环境（SaaS / 私有化部署说明）、教程更新时间、参考官方原文外链。
- **彻底清除内部制作痕迹**：最终客户版 HTML 中**禁止出现**任何 AI 生成说明、Skill 名称、原文档痛点诊断、内部评审备注或内部参考附录。

### 3. 交互原则（克制、有用、不误导）
- 按教程主题挑选 1–3 个真正能减少客户咨询的高价值交互工具（参考 [interactive-patterns.md](./references/interactive-patterns.md)），并默认折叠在对应步骤下方。
- **联动与校验**：交互生成器修改任意参数或维度（如取消 `service` 维度）时，所有派生输出（标题、正文模板、DQL、跳转 URL）必须同步联动并做输入校验与转义，绝不允许产生失效变量或语法损坏。
- **边界声明**：任何模拟器/推演工具必须在底部注明「简化的教学逻辑示意，不代表产品引擎完整行为」；排错向导应表述为「常见可能原因与建议下一步排查」，不做武断定性。
- **清洗/转换工具不误伤原文**：例如剥离外层函数包装与反转义时，仅在匹配到外层定界符后按对应引号反转义；未匹配到包装时保持原文不变。

### 4. 交付原则（真离线、安全、可打印）
- **单文件 100% 离线可用**：所有 CSS、JavaScript 与图片全部内嵌在单个 `.html` 文件中，不得依赖外部 CDN 字体/脚本或外链图片。
- **图片压缩与内嵌**：将截图缩放至最大宽度 `1440px` 并转为高质量 WebP（`-q 88 -sharp_yuv`）后以 `data:image/webp;base64,...` 内嵌，兼顾清晰度与轻量化（单文件通常控制在 1.5 MB 以内）。
- **DOM 安全（零 `innerHTML` 拼接用户输入）**：所有动态渲染一律使用 `document.createElement` + `textContent`，严禁将用户输入拼接进 `innerHTML` / `outerHTML`。
- **完整基础能力**：浅色/深色主题切换、页内快速搜索（`/` 快捷键）、代码块一键复制、截图 Lightbox 点击放大、移动端适配及干净的 `@media print` PDF 导出样式。

---

## 标准执行流程

1. **采集与核实源材料**
   - 抓取目标官方页面正文，下载全部截图并逐张查看，记录精确的 UI 路径、字段、限制提示与语法细节。
   - 核查截图是否存在敏感信息（真实 Token、未脱敏密钥、生产账号等），必要时提醒用户脱敏。
2. **编写 HTML 源码模板**
   - 使用占位符 `{{IMG:<filename_without_ext>}}` 引用截图。
   - 按「基础主线默认展开 + 进阶工具按需折叠」组织页面；如涉及交互工具，先查阅 [interactive-patterns.md](./references/interactive-patterns.md)。
3. **打包离线 HTML 并执行自动化 QA 审核**
   - 运行打包与质检脚本：
     ```bash
     python3 ~/.agents/skills/guance-html-tutorial/scripts/pack_offline_html.py \
       --src /path/to/tutorial-src.html \
       --img-dir /path/to/screenshots \
       --out /path/to/交付教程.html \
       --allow-url "https://www.guance.com/..."
     ```
   - 脚本会自动完成：截图压缩转 WebP → Base64 内嵌 → 校验零未解析图片占位符 → 校验 JS 语法 → 校验代码零 `innerHTML`/`outerHTML` → 校验零内部/AI 痕迹词 → 校验零意外外链资源 → 校验全部 DOM ID 与复制目标匹配。
4. **交付前人工复核清单**
   - [ ] 所有示例命令、DQL、模板变量均来自原文档或经实际环境验证
   - [ ] 截图中无敏感 Webhook Key、Token 或未脱敏机密信息
   - [ ] 断网状态下打开 HTML，全部 100% 截图与交互正常
   - [ ] 点击「导出 PDF」预览排版无截断、无溢出版面
