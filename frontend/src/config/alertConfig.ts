// 语音播报预警配置
// 独立配置文件，方便方案一（疲劳递进预警）复用

export interface AlertConfigItem {
  text: string         // 播报文案
  cooldown: number     // 冷却时间（秒）
  priority: number     // 优先级（数字越小优先级越高）
  cooldownGroup: string // 冷却组：同组行为共享冷却计时器
  groupLabel: string   // 组的中文标签（历史记录显示用）
}

/**
 * 违规类别 → 播报配置映射
 *
 * 设计原则：
 * - key 必须与后端返回的 class_name 完全一致
 * - 同一 cooldownGroup 的类别共享同一个冷却计时器
 *   例如：drowsy 和 yawn 都属于 'fatigue' 组，
 *   检测到 drowsy 播报后，20秒内再检测到 yawn 不会重复播报
 *
 * 分组逻辑：
 * - fatigue（疲劳驾驶）：drowsy（困倦/眯眼） + yawn（打哈欠）
 * - head_drop（低头）：独立
 * - phone（使用手机）：独立
 * - distracted（注意力分散）：独立
 * - smoking（吸烟）：独立
 */
export const ALERT_CONFIG: Record<string, AlertConfigItem> = {
  'head drop': {
    text: '危险！检测到低头，请立即抬头',
    cooldown: 10,
    priority: 1,
    cooldownGroup: 'head_drop',
    groupLabel: '低头',
  },
  phone: {
    text: '请勿在驾驶中使用手机',
    cooldown: 15,
    priority: 2,
    cooldownGroup: 'phone',
    groupLabel: '手机',
  },
  drowsy: {
    text: '检测到疲劳驾驶，请注意休息',
    cooldown: 20,
    priority: 3,
    cooldownGroup: 'fatigue',   // ← 与 yawn 同组
    groupLabel: '疲劳驾驶',
  },
  yawn: {
    text: '检测到疲劳驾驶，请注意休息',  // ← 与 drowsy 统一文案
    cooldown: 20,
    priority: 3,                         // ← 与 drowsy 同优先级
    cooldownGroup: 'fatigue',            // ← 与 drowsy 同组
    groupLabel: '疲劳驾驶',
  },
  distracted: {
    text: '注意力分散，请专注驾驶',
    cooldown: 15,
    priority: 4,
    cooldownGroup: 'distracted',
    groupLabel: '分心',
  },
  smoking: {
    text: '请勿在驾驶中吸烟',
    cooldown: 30,
    priority: 5,
    cooldownGroup: 'smoking',
    groupLabel: '吸烟',
  },
}

/** 需要触发语音播报的违规类别列表 */
export const VIOLATION_CLASSES = Object.keys(ALERT_CONFIG)

/** 最低置信度阈值：低于此值的检测结果不触发播报，避免误报轰炸 */
export const MIN_CONFIDENCE_THRESHOLD = 0.6

/** API 服务地址配置 */
export const API_CONFIG = {
  BASE_URL: 'http://localhost:8000',
  WS_URL: 'ws://localhost:8000',
}
