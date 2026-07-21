# LoveRiver

LoveRiver 包含两个相互独立的部分：

- `skills/dating-action-coach/`：面向 Codex 的中文脱单行动教练 Skill。
- `frontend/`：干净、无照片、纯阅读的首次表白网站模板。

## 使用 Skill

将 `skills/dating-action-coach` 安装到 Codex Skills 目录后，在对话中调用 `$dating-action-coach`。Skill 的本地记录由其脚本管理；请勿把个人关系数据提交到本仓库。

验证 Skill：

```bash
python3 skills/dating-action-coach/scripts/test_dating_store.py
```

## 定制表白网站

只需编辑 `frontend/src/content/confession.ts`，修改称呼、开场、三段表达、邀请、回应提示和署名。不要在页面组件中硬编码个人内容，也不要提交不希望公开的信息。

本地预览：

```bash
cd frontend
npm install
npm run dev
```

验证生产版本：

```bash
npm run typecheck
npm test
npm run build
```

## 部署

仓库通过 `.github/workflows/deploy-pages.yml` 部署 `frontend/dist`。在 GitHub 仓库设置中把 Pages source 设为 **GitHub Actions**；推送到 `main` 且相关检查通过后，站点发布到：

`https://yingyuankai.github.io/LoveRiver/`

网站不包含后台、回应收集、统计分析或浏览器存储。
