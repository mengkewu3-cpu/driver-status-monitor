## Context

当前 `VideoMonitor` 在每次 WebSocket 收到 `yawn`/`drowsy`/`head_drop` 检测结果时，独立触发 `useVoiceAlert.speak()`。`alertConfig.ts` 中每类事件有独立冷却时间，但整体缺乏对"疲劳积累"的感知。

**目标**：在检测层面之上增加一层**状态机**，根据事件频率和组合计算疲劳等级，以更智能的方式驱动语音预警。

**约束**：
- 必须复用现有的 WebSocket 数据流，不改后端
- 疲劳等级计算全在前端内存中完成（`useRef` 避免 re-render 开销）
- UI 只展示当前等级和计数，不做服务端持久化

## Goals / Non-Goals

**Goals:**
- 基于 5 分钟滑动窗口的事件频率计算疲劳等级 L0~L3
- 同等级 60 秒冷却，避免重复报警
- 四级可视化进度条 + L3 全屏红色脉冲
- 与现有 `useVoiceAlert` 联动，按等级触发语音

**Non-Goals:**
- 不做服务端存储或历史分析
- 不改后端 WebSocket 协议
- 不改变 `alertConfig.ts` 中其他非疲劳类别的报警逻辑（phone/smoking/distracted）

## Decisions

### D1：事件存储用 `useRef` 而非 `useState`

**选择**：用 `eventsRef.current = []` 存储事件数组，`recentEvents` 仅用于 UI 展示。

**理由**：每帧（~5FPS）都可能触发 `pushDetections`，如果用 `useState` 存储事件数组会每次都触发 re-render。用 Ref 存储只更新计算结果对应的 `useState`，将 re-render 限制在等级变化时。

### D2：类别名归一化

**选择**：将后端返回的 `'head drop'`（带空格）统一映射为 `'head_drop'`（下划线）后再处理。

**理由**：后端 `class_name` 中 `head_drop` 实际返回的是带空格的 `'head drop'`，而设计文档中的事件类型用下划线。一律在 `pushDetections` 入口处做归一化，Hook 内部只使用下划线版本。

### D3：冷却按等级独立计算

**选择**：`lastAlertRef.current[newLevel]` 记录每个等级的最近报警时间，各等级冷却独立。

**理由**：L1 报警后 60 秒内 L1 不会重复报警，但期间上升到 L2 仍可触发 L2 报警。如果用全局冷却，L2 的紧急事件会被 L1 的冷却阻塞。

### D4：`FatigueIndicator` 作为独立组件而非内嵌

**选择**：新建 `FatigueIndicator.tsx`，不修改 `VideoMonitor` 的 JSX 结构到过于复杂。

**理由**：保持 `VideoMonitor` 可维护性，指标组件独立后也方便在其他页面复用。

## Risks / Trade-offs

| 风险 | 描述 | 缓解 |
|------|------|------|
| 页面切换时状态丢失 | 用户从实时监控切到其他功能再切回来，疲劳计数已重置 | 这是预期行为——页面离开时理应重置，跟随监控生命周期 |
| 误将 `awake` 当作疲劳事件 | 模型偶尔将疲劳图片误判为 `awake` | `awake` 不在 `fatigueClasses` 列表中，不会进入计数 |
| 类别名不一致 | 后端返回的 `yawn`/`drowsy` 与前端不一致 | Hook 入口处做归一化，且 `alertConfig` 中 `drowsy` 暂时保留（语音仍可触发），等模型侧统一后清理 |

## Migration Plan

1. **Step 1**：创建 `useFatigueLevel.ts` Hook（无 UI 依赖，可单独测试）
2. **Step 2**：创建 `FatigueIndicator.tsx` 组件（可独立预览）
3. **Step 3**：修改 `VideoMonitor.tsx` 集成两者
4. **Step 4**：手动测试验证各等级触发条件

无数据库迁移，无后端部署，前端独立上线。
