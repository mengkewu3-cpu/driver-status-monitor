# 数据集优化计划

> 日期: 2026-04-14
> 状态: 执行中

---

## 核心问题

| 问题 | 严重度 | 数据 |
|------|--------|------|
| 类别不均衡 | 🔴 | awake:yawn = 20.9:1 |
| 小目标检测 | 🔴 | smoking bbox 仅占图片 0.7%，yawn 仅 1.8% |
| 共现矛盾 | 🟡 | 3,052 张图同时标 awake+distracted |

## 执行步骤

- [ ] P0-1: 欠采样 awake — 移除纯 awake 图片，目标不均衡比降到 ~7:1
- [ ] P0-2: 离线增强 yawn (662→2000+) 和 smoking (1504→3000+)
- [ ] P1: 更新 train_cbam.py 超参数（imgsz=960, cls=2.5, copy_paste 等）
- [ ] P3: 检查 awake+distracted 共现 IoU，清理高重叠标注
- [ ] 验证: 优化后重新生成 dataset_report.md

## 脚本清单

| 脚本 | 功能 |
|------|------|
| `scripts/balance_dataset.py` | 欠采样 awake + 增强 yawn/smoking |
| `scripts/check_cooccurrence_iou.py` | 检查共现标注 IoU 重叠 |

---

*创建时间: 2026-04-14*
