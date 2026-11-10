# 批次看板巡检 autopilot（G21）·配置与运维说明

## 一、它是什么

| 项 | 值 |
|---|---|
| Autopilot ID | `4e16f489-271e-4b8d-9c16-309344f315ed` |
| 名称 | 批次看板巡检（G20 外置版） |
| 执行席 | flex-executor-1（`ca15bfd3-6ea9-41df-b715-e846ef7776f9`） |
| 模式 | `create_issue`（每次触发建一张巡检任务） |
| 状态 | **active** |
| 触发器 ID | `39d5c35c-ee74-420b-921a-17d7a442d13e` |
| Cron | `7 */2 * * *`（每 2 小时的第 7 分钟） |
| 时区 | `Asia/Shanghai` |
| 下次运行 | 首次 2026-11-10 12:07 CST，此后 14:07 / 16:07 / 18:07… |
| 首次烟测 | 2026-11-10 11:48 手动触发 → 成功建单 `01a1c392-5522`，状态 `issue_created` |

## 二、它每次做什么（run prompt 摘要）

1. 拉取全部 in_progress 批次 issue（当前 MUL-132／133／137／227）
2. 对每批核**三证**：父 issue updated_at ＋ 子任务 S 站深度 ＋ git log 近 2h 按 `[环节N][X.X批]` 前缀归属
3. 任一批三证全无进展 **>60min** → 评论 @catalog-lead 催办；**>2h** → 标注【升级·飞书待推】并立即处理
4. 批次 done → 核收官复盘四段制评论是否在位，缺失则提醒
5. 同类 FAIL ≥3 轮 → 按 SP7 强制预裁收口提醒
6. 巡检结论留评论（各批一行：批次／最新站／三证状态／距死线）
7. 纪律：**只巡检只评论，不亲改产物**

## 三、运维命令

```bash
# 查看状态与触发器
multica autopilot list --output json
multica autopilot trigger-list 4e16f489-271e-4b8d-9c16-309344f315ed --output json

# 手动跑一次（不影响 cron）
multica autopilot trigger 4e16f489-271e-4b8d-9c16-309344f315ed

# 改频率（例：改每 4 小时）
multica autopilot trigger-update 39d5c35c-ee74-420b-921a-17d7a442d13e --cron "7 */4 * * *"

# 暂停 / 恢复
multica autopilot update 4e16f489-271e-4b8d-9c16-309344f315ed --status paused
multica autopilot update 4e16f489-271e-4b8d-9c16-309344f315ed --status active
```

## 四、为什么选 `7 */2 * * *` 而不是整点

整点（`0 */2`）是全球 agent 抢同一下发时刻的拥堵段。错开 7 分钟既避开峰值，也不影响"每 2 小时"的实质要求。

## 五、与 G10／G20 的分工

| 编号 | 名称 | 频率 | 职责 |
|---|---|---|---|
| G10 | 每晚巡检 | 22:07 每日 | 双层同步断言／库存统计／台账核对 |
| G20 | 机动席看门狗 | 每 2h | 积压触发派岗（人盯） |
| **G21** | **批次看板巡检** | **每 2h** | **批次进度三证／停滞催办／收官复盘核查（机器巡检）** |

G20 与 G21 频率相同但对象不同：G20 看"席位是否积压"，G21 看"批次是否停滞"。
