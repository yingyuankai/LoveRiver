# 本地数据模型与命令

## 存储边界

默认数据库为 `${CODEX_HOME:-~/.codex}/state/dating-action-coach/dating.db`。脚本将目录设为 `0700`、数据库文件设为 `0600`；SQLite 仅本地存储、没有加密、不会联网同步。首次创建数据库前，说明精确路径、允许数据和未加密风险，并取得用户明确确认。

只保存用户确认过的脱敏摘要。可用实体及字段：

| 实体 | 允许字段 |
|---|---|
| 用户画像 | 目标、每周时间、社交渠道、沟通风格、当前困难、能力目标 |
| 对象档案 | 代号、粗粒度渠道、关系阶段、可观察事实摘要、状态（`active`、`paused`、`not-interested`、`closed`） |
| 行动计划 | 周期、行动、最小完成标准、备选、状态、完成摘要 |
| 互动事件 | 对象 ID、日期/粗粒度时间、类型、用户行动、可观察回应、结果、下一步 |
| 复盘 | 事件 ID、保留做法、改进点、唯一改变、是否停止推进 |

禁止真实姓名、电话、邮箱、社交账号、精确地址、工作单位、URL、照片/路径、完整聊天原文和凭据。Codex 负责展示精确预览并取得确认；脚本负责模式校验、隐私扫描，以及 `purge` 的破坏性确认短语。`event delete`、`forget` 和 `purge` 都必须先由 Codex 展示具体目标及完整影响范围，并取得用户明确确认。

## CLI

在 skill 目录中运行 `python3 scripts/dating_store.py --help` 获取当前语法；从仓库根目录则使用 `python3 dating-action-coach/scripts/dating_store.py`。所有非 `export` 的成功输出都是 JSON；`export` 输出 Markdown。

```bash
# 初始化、画像
python3 scripts/dating_store.py init
python3 scripts/dating_store.py profile show
python3 scripts/dating_store.py profile set --goal '认识合适伴侣' --weekly-time '每周3小时' --channels '朋友活动' --style '真诚直接' --difficulty '开场紧张' --capability-goal '自然邀约'

# 对象档案：只用代号和脱敏事实
python3 scripts/dating_store.py person list
python3 scripts/dating_store.py person show A
python3 scripts/dating_store.py person upsert A --channel '朋友活动' --stage '刚认识' --summary '一起参加过一次读书会' --status active
python3 scripts/dating_store.py person forget A

# 行动计划
python3 scripts/dating_store.py plan list
python3 scripts/dating_store.py plan add --period '本周' --action '参加一次公开活动' --minimum '到场30分钟' --fallback '报名下周活动'
python3 scripts/dating_store.py plan complete 1 --result-summary '已参加并主动介绍自己一次'

# 互动事件
python3 scripts/dating_store.py event list --person-id 1
python3 scripts/dating_store.py event add --person-id 1 --occurred-on '2026-07-21' --kind conversation --user-action '聊了共同爱好' --observable-response '对方分享了路线' --result '交流自然' --next-step '下周活动再聊'
python3 scripts/dating_store.py event update 1 --next-step '若自然再发起一次低压力邀约'
# 仅在展示事件 1 及其所有关联 review，并取得明确确认后运行
python3 scripts/dating_store.py event delete 1

# 复盘、进展、导出、清除
python3 scripts/dating_store.py review add --event-id 1 --keep-doing '先问开放问题' --improve '少预设结果' --one-change '每次只提出一个问题'
python3 scripts/dating_store.py review list --event-id 1
python3 scripts/dating_store.py progress
python3 scripts/dating_store.py export
python3 scripts/dating_store.py purge --confirm 'DELETE ALL DATING DATA'
```

`event delete 1` 会删除事件 1 及其关联 review；先展示这个具体目标与级联影响，再取得明确确认后运行。`person forget A` 会删除该代号及其关联事件和复盘；同样先展示具体目标与影响范围并确认。`purge` 清空画像、对象、计划、事件和复盘，且确认值必须精确为 `DELETE ALL DATING DATA`；先展示全量影响范围并取得用户明确确认。删除后不创建包含被删个人数据的备份。
