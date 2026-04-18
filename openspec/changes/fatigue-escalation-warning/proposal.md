## Why

当前系统对疲劳驾驶的检测是单次触发的——每次检测到 yawn/drowsy/head_drop 就立即语音报警。这种方式存在两个问题：

1. **误报轰炸**：短时间内多次同类事件会反复触发语音提示，造成干扰
2. **缺乏渐进感知**：无法反映驾驶员的疲劳积累程度，紧急程度不明确

引入疲劳递进预警系统，根据事件频率和组合计算疲劳等级（L0~L3），在等级上升时才触发对应强度的语音预警，实现"渐进式"告警而非"脉冲式"报警。

## What Changes

- **新增 `useFatigueLevel` Hook**：`frontend/src/hooks/useFatigueLevel.ts`
  - 5 分钟滑动时间窗口内对 yawn/drowsy/head_drop 三类事件计数
  - 按规则计算疲劳等级 L0~L3
  - 60 秒同等级冷却机制，避免重复报警

- **新增 `FatigueIndicator` 组件**：`frontend/src/components/dashboard/FatigueIndicator.tsx`
  - 四格进度条可视化当前疲劳等级
  - 显示三类事件的最近计数
  - L2/L3 时展示预警提示文案，L3 全屏红色脉冲闪烁

- **集成到 `VideoMonitor`**：`VideoMonitor.tsx`
  - 在 `ws.onmessage` 中调用 `pushFatigue()` 更新等级
  - 停止监控时重置状态
  - 渲染 `<FatigueIndicator>` 和 L3 脉冲层

- **与现有语音预警联动**：`useVoiceAlert`
  - 复用 `shouldAlert` 信号触发分级语音播报（见设计文档）

## Capabilities

### New Capabilities

- `fatigue-escalation-warning`：驾驶员疲劳递进预警。基于 5 分钟滑动窗口事件计数，实现 L0~L3 四级疲劳等级，联动语音预警系统按等级触发递进式警告。

## Impact

- **前端**：`VideoMonitor.tsx` 改写 `ws.onmessage` 逻辑，新增 2 个文件
- **无后端改动**：完全基于前端 WebSocket 实时数据计算
- **无数据库改动**
- **breaking**：`alertConfig.ts` 中 `drowsy`/`yawn` 的 cooldown 逻辑由独立改为按 `fatigue` 组共享（行为改善，非破坏性）

## Notes

详细实现方案见：`docs/design/疲劳递进预警详细实现方案.md`
