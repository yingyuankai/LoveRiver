# LoveRiver 仓库重构与首次表白网站设计

## 背景

LoveRiver 当前只包含位于仓库根目录的 `dating-action-coach` Codex Skill。此次改造需要把 Skill 迁移到统一的 `skills/` 目录，并新增一个可复用的中文首次表白网站。网站面向尚未建立共同回忆的关系，因此不使用照片、不虚构共同经历，也不要求对方在页面内作答。

## 目标

1. 将现有 Skill 原样迁移到 `skills/dating-action-coach/`，不改变其行为。
2. 在 `frontend/` 建立独立的 Vite、React、TypeScript 前端项目。
3. 提供干净整洁、无照片、无压力的单页首次表白体验。
4. 将所有个性化文案集中在一个有类型约束的配置文件中。
5. 通过 GitHub Actions 自动测试、构建并部署到 GitHub Pages。

## 非目标

- 不提供后台、数据库、登录、统计分析或回应收集。
- 不提供所见即所得编辑器或在线表单生成器。
- 不放置照片、相册、虚构时间线或共同回忆模块。
- 不承诺复杂动画、音乐播放、粒子特效或主题切换。
- 不在本次重构中改变 dating-action-coach Skill 的内容和行为。

## 已选方案

采用 Vite + React + TypeScript。与原生 HTML 相比，这一方案能用清晰的组件边界和类型化配置支持后续维护；与 Astro 相比，它使用更常见的前端技术栈，首版学习和协作成本更低。网站仍然是完全静态的，React 不承担服务端通信或复杂状态管理。

## 仓库结构

```text
LoveRiver/
├── skills/
│   └── dating-action-coach/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── content/
│   │   │   └── confession.ts
│   │   ├── lib/
│   │   │   └── confessionShellHtml.ts
│   │   ├── styles/
│   │   │   ├── global.css
│   │   │   └── global.test.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── tests/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── .github/
│   └── workflows/
│       └── deploy-pages.yml
└── README.md
```

根 README 负责介绍仓库、Skill 使用方式、网站个性化方法和 GitHub Pages 部署流程。`frontend/README.md` 可补充前端开发、测试和构建命令。

## 页面结构与组件边界

页面采用单页纵向叙事，组件只负责一个明确区域：

1. `Hero`：通过只读 props 展示对方称呼、主标题、开场白和配置化的继续阅读提示。
2. `IntentStatement`：说明这是一次真诚表达，不要求立即回答，也不预设关系结果。
3. `ReasonList`：按“欣赏、坦诚、尊重”展示三段纯文字内容。
4. `Invitation`：提出一次轻松、具体、可拒绝的邀请，例如喝咖啡或散步。
5. `Closing`：说明对方可以稍后通过微信或当面回应，并展示署名。

页面不包含照片、表单、选择按钮或提交按钮。除继续阅读所需的页内滚动外，不设计必须操作的交互。

## 个性化配置

`src/content/confession.ts` 是唯一需要修改的内容入口，并通过 `ConfessionContent` 类型或 `satisfies ConfessionContent` 约束结构。配置至少包含：

- 文档外壳标题、描述和 `noscript` 提示；
- 对方称呼；
- 首屏眉题、主标题、开场白与继续阅读标签；
- 意图说明；
- 三段表达，每段包含标识、标题和正文；
- 邀请标题与正文；
- 回应提示；
- 署名。

仓库内提供一份完整、克制、可直接预览的通用示例文案，不使用 `TODO` 或缺失字段。README 明确指出定制者只需修改此文件，不需要改动组件。

## 数据流

```text
confession.ts → App → 展示组件 → 静态 DOM
             ↘ Vite HTML transform → 转义后的 title / description / noscript
```

`App` 导入配置并把所需字段作为只读 props 传给各组件。`vite.config.ts` 从同一配置读取 `shell` 字段，并在开发和构建阶段通过 `confessionShellHtml` 将经过 HTML 转义的值注入 `index.html` 的不可见占位符；不维护第二份外壳文案。组件不直接读取全局变量，不写入配置，也不维护业务状态。页面不发起网络请求，不使用本地存储、Cookie 或浏览器指纹信息。

## 视觉设计

视觉方向为“干净整洁的克制告白”：

- 首屏使用克制的深蓝渐变，正文使用暖白背景。
- 仅使用一种低饱和玫瑰色作为强调色；暖白背景上的 `--muted: #6d7471` 与 `--rose: #986660` 均达到 WCAG AA 普通文本 4.5:1 对比度。
- 使用统一的 8px 间距体系、严格对齐、窄版正文和充分留白。
- 标题优先使用中文衬线字体回退栈，正文使用系统无衬线字体回退栈，不依赖在线字体。
- 装饰限定为极淡的几何圆环和分隔线。
- 不使用照片、插画、贴纸、密集星光、倾斜卡片或高频动效。
- 动效仅包含轻微淡入和平滑滚动；在 `prefers-reduced-motion: reduce` 下关闭非必要动效。

移动端使用单栏布局并控制安全边距；桌面端维持窄正文，不因屏幕变宽而拉长行宽。

## 文案原则

- 只表达当下真实的欣赏和进一步认识的意愿。
- 不使用“命中注定”“永远”等过度承诺。
- 不替对方定义感受，不虚构已发生的共同经历。
- 明确对方无需立即回答，也可以拒绝。
- 邀请具体但轻量，回应回到现有沟通渠道，而不是页面内作答。

## 可访问性

- 使用语义化的 `header`、`main`、`section` 和 `footer` 结构及连续的标题层级。
- 正文和交互提示达到 WCAG AA 普通文本至少 4.5:1 的颜色对比度，并由读取真实 CSS token 的回归测试守护。
- 页内滚动入口可通过键盘访问，并有清晰的焦点样式。
- 不用颜色作为唯一的信息表达方式。
- 保持移动端字号、行高和点击区域可读可用。
- 提供 `noscript` 提示，避免关闭 JavaScript 时出现无说明的空白页。

## 异常与失败处理

网站没有运行时接口，因此不存在提交失败或接口错误状态。防护集中在构建阶段：

- TypeScript 阻止字段类型和结构错误。
- 配置测试阻止空称呼、空正文、段落数量不正确等无效内容。
- Vite HTML transform 对外壳文案进行 HTML 转义，并在缺少预期占位符时中止构建。
- Vite 使用适用于项目站点的 `/LoveRiver/` 基础路径，确保 GitHub Pages 资源地址正确。
- CI 只有在类型检查、测试和构建全部通过后才上传并部署 Pages 产物。
- 构建失败时不触发新部署，线上继续保留上一版已成功部署的页面。

## 测试与验收

前端采用 Vitest 和 React Testing Library，避免依赖脆弱的整页快照。自动化验证包括：

1. `tsc` 类型检查通过。
2. 配置字段均非空，三段表达结构完整。
3. 页面能渲染称呼、主标题、意图、三段表达、邀请、回应提示和署名，并断言意图 → 理由 → 邀请 → 结尾的顺序。
4. 页面中不存在表单或回应提交控件。
5. 语义化区域和标题层级可被辅助技术识别。
6. CSS token 对暖白背景的对比度达到 4.5:1。
7. Vite transform 能把转义后的配置化标题、描述与 `noscript` 注入外壳，`vite build` 能使用 `/LoveRiver/` 基础路径生成生产产物。

实现完成时，还需在桌面和手机视口进行浏览器冒烟测试，检查内容顺序、换行、溢出、对比度、焦点状态和减少动态效果设置。

## 部署

`.github/workflows/deploy-pages.yml` 在 `main` 分支相关文件变更时运行，也支持手动触发。工作流在 `frontend/` 中安装锁定依赖，依次执行类型检查、测试和构建，然后使用 GitHub 官方 Pages Actions 上传 `frontend/dist` 并部署。

仓库的 Pages source 需要设置为 GitHub Actions。预期站点路径为 `https://yingyuankai.github.io/LoveRiver/`。

## 完成标准

- Skill 位于 `skills/dating-action-coach/`，其现有验证仍通过。
- `frontend/` 可独立安装、开发、测试和构建。
- 修改一个配置文件即可替换全部可见文案与文档外壳文案。
- 页面符合干净整洁、无照片、纯阅读和无压力回应的设计。
- 网站不发送或保存用户数据。
- 自动化检查通过，GitHub Pages 工作流具备可部署条件。
- README 清楚说明仓库结构、定制方式和部署步骤。
