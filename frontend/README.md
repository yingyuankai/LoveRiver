# LoveRiver Confession Frontend

这是一个 Vite + React + TypeScript 静态站点。页面没有后台、表单、回应按钮、统计分析或照片模块。

## 命令

```bash
npm install       # 安装并锁定依赖
npm run dev       # 本地开发
npm run typecheck # TypeScript 检查
npm test          # Vitest 测试
npm run build     # 生成 dist/
npm run preview   # 预览生产构建
```

## 修改文案

编辑 `src/content/confession.ts` 中导出的 `confession`。保持三段 `reasons`，不要留空字段。提交前运行 `npm run typecheck && npm test && npm run build`。

网站部署在项目路径 `/LoveRiver/`。如果仓库名称发生变化，需要同步更新 `vite.config.ts` 的 `base` 和对应测试。
