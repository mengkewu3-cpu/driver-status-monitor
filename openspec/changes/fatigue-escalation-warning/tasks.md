## 1. Hook Implementation

- [ ] 1.1 Create `frontend/src/hooks/useFatigueLevel.ts` with `FatigueLevel` type (0|1|2|3)
- [ ] 1.2 Implement `eventsRef` with `FatigueEvent[]` storing type + timestamp
- [ ] 1.3 Implement 5-minute sliding window pruning in `pruneOld()`
- [ ] 1.4 Implement `computeLevel()` with L0~L3 escalation rules
- [ ] 1.5 Implement `pushDetections()` to receive WebSocket detections, normalize class names, push events, and return `{ level, shouldAlert }`
- [ ] 1.6 Implement 60-second per-level cooldown via `lastAlertRef`
- [ ] 1.7 Implement `reset()` to clear all state
- [ ] 1.8 Export `{ level, recentEvents, pushDetections, reset }`

## 2. UI Component

- [ ] 2.1 Create `frontend/src/components/dashboard/FatigueIndicator.tsx`
- [ ] 2.2 Implement four-segment progress bar with L0~L3 colors and pulse animation on current level
- [ ] 2.3 Display event counters (yawn, drowsy, headDrop) within window
- [ ] 2.4 Show warning text for L2 and L3 with AnimatePresence fade-in
- [ ] 2.5 L3 full-screen red pulse overlay using framer-motion opacity animation

## 3. VideoMonitor Integration

- [ ] 3.1 Import `useFatigueLevel` and `FatigueIndicator` in `VideoMonitor.tsx`
- [ ] 3.2 Initialize `useFatigueLevel()` hook in component body
- [ ] 3.3 Call `pushFatigue(data.detections)` inside `ws.onmessage` when `data.detections` exists
- [ ] 3.4 Call `resetFatigue()` in `handleStop()` after `setDetections([])`
- [ ] 3.5 Render `<FatigueIndicator>` in top-left of video area during running state
- [ ] 3.6 Render L3 red pulse `<motion.div>` overlay in `renderVideoArea()` when `fatigueLevel === 3 && status === 'running'`
- [ ] 3.7 Optionally call voice alert with `shouldAlert` signal returned from `pushFatigue()`

## 4. Manual Testing

- [ ] 4.1 Verify L1 triggers after 2 yawn detections within window
- [ ] 4.2 Verify L2 triggers after 2 drowsy OR combined yawn+drowsy >= 4
- [ ] 4.3 Verify L3 triggers immediately on head_drop detection
- [ ] 4.4 Verify L3 triggers after 3 consecutive drowsy detections
- [ ] 4.5 Verify events expire after 5 minutes and level returns to L0
- [ ] 4.6 Verify cooldown prevents duplicate L1 alert within 60 seconds
- [ ] 4.7 Verify L2 alert fires even when L1 cooldown is active
- [ ] 4.8 Verify stop monitoring resets level to L0
- [ ] 4.9 Verify L3 full-screen red pulse appears and animates
- [ ] 4.10 Verify FatigueIndicator progress bar reflects correct level with pulse animation
