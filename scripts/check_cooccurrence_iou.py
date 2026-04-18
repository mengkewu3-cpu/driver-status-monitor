"""
共现标注 IoU 检查脚本 — P3 优化

功能：
  检查同一张图中 awake 和 distracted 的 bbox IoU
  如果 IoU > 0.8（高度重叠），标记为语义矛盾需要清理

使用方式：
  python scripts/check_cooccurrence_iou.py              # 仅统计
  python scripts/check_cooccurrence_iou.py --fix         # 统计 + 自动清理高IoU标注
"""

import os
import argparse
from pathlib import Path
from collections import defaultdict

DATASET_ROOT = Path(r"E:\GraduationProject\autodl_upload\merged_dataset_v2")
LABELS_DIR = DATASET_ROOT / "labels" / "train"

CLASS_NAMES = {0: "awake", 1: "distracted", 2: "fatigue", 3: "drinking",
               4: "phone", 5: "smoking", 6: "yawn"}

IOU_THRESHOLD = 0.8  # IoU 超过此值认为是高重叠


def parse_bbox(parts):
    """解析 YOLO 格式 bbox -> (x1, y1, x2, y2)"""
    xc, yc, w, h = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])
    x1 = xc - w / 2
    y1 = yc - h / 2
    x2 = xc + w / 2
    y2 = yc + h / 2
    return (x1, y1, x2, y2)


def compute_iou(box_a, box_b):
    """计算两个 bbox 的 IoU"""
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])

    inter = max(0, x2 - x1) * max(0, y2 - y1)
    area_a = (box_a[2] - box_a[0]) * (box_a[3] - box_a[1])
    area_b = (box_b[2] - box_b[0]) * (box_b[3] - box_b[1])
    union = area_a + area_b - inter

    if union <= 0:
        return 0.0
    return inter / union


def main():
    parser = argparse.ArgumentParser(description="检查共现标注IoU")
    parser.add_argument("--fix", action="store_true", help="自动清理高IoU标注(删除awake保留distracted)")
    args = parser.parse_args()

    print("=" * 60)
    print("  共现标注 IoU 检查工具")
    print("=" * 60)

    # 检查的共现组合及优先级（保留右边、删除左边）
    CHECK_PAIRS = [
        (0, 1, "awake + distracted"),      # 保留 distracted
        (0, 6, "awake + yawn"),             # 保留 yawn
        (0, 2, "awake + fatigue"),          # 保留 fatigue
    ]

    total_checked = 0
    total_high_iou = 0
    fix_count = 0

    for cls_low, cls_high, pair_name in CHECK_PAIRS:
        print(f"\n--- 检查: {pair_name} ---")
        high_iou_files = []
        pair_count = 0

        for label_file in LABELS_DIR.glob("*.txt"):
            with open(label_file, "r") as f:
                lines = [l.strip() for l in f if l.strip()]

            # 解析各类别 bbox
            bboxes_by_class = defaultdict(list)
            for line in lines:
                parts = line.split()
                if len(parts) >= 5:
                    cls_id = int(parts[0])
                    bboxes_by_class[cls_id].append((parts, parse_bbox(parts)))

            # 检查是否同时含有两个类别
            if cls_low not in bboxes_by_class or cls_high not in bboxes_by_class:
                continue

            pair_count += 1
            total_checked += 1

            # 计算所有 cls_low vs cls_high 的 IoU
            for parts_a, box_a in bboxes_by_class[cls_low]:
                for parts_b, box_b in bboxes_by_class[cls_high]:
                    iou = compute_iou(box_a, box_b)
                    if iou > IOU_THRESHOLD:
                        high_iou_files.append((label_file, iou, parts_a, parts_b))
                        total_high_iou += 1

        print(f"  共现图片数: {pair_count}")
        print(f"  高IoU(>{IOU_THRESHOLD})标注对: {len(high_iou_files)}")

        if high_iou_files:
            # 显示前 5 个示例
            print(f"  示例 (前5):")
            for fpath, iou, pa, pb in high_iou_files[:5]:
                print(f"    {fpath.name}: IoU={iou:.3f}")
                print(f"      {CLASS_NAMES[cls_low]}: {' '.join(pa)}")
                print(f"      {CLASS_NAMES[cls_high]}: {' '.join(pb)}")

        # 修复：删除高 IoU 的 cls_low 行（保留 cls_high）
        if args.fix and high_iou_files:
            print(f"\n  🔧 修复: 从 {len(set(f for f, _, _, _ in high_iou_files))} 个文件中删除高IoU的 {CLASS_NAMES[cls_low]} 标注...")

            files_fixed = set()
            for fpath, iou, parts_to_remove, _ in high_iou_files:
                if fpath in files_fixed:
                    continue

                with open(fpath, "r") as f:
                    lines = [l.strip() for l in f if l.strip()]

                # 重新计算该文件中所有高 IoU 对
                new_lines = []
                removed = 0
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 5 and int(parts[0]) == cls_low:
                        box_low = parse_bbox(parts)
                        # 检查与所有 cls_high bbox 的 IoU
                        should_remove = False
                        for line2 in lines:
                            parts2 = line2.split()
                            if len(parts2) >= 5 and int(parts2[0]) == cls_high:
                                box_high = parse_bbox(parts2)
                                if compute_iou(box_low, box_high) > IOU_THRESHOLD:
                                    should_remove = True
                                    break
                        if should_remove:
                            removed += 1
                            continue
                    new_lines.append(line)

                if removed > 0:
                    with open(fpath, "w") as f:
                        f.write("\n".join(new_lines) + "\n")
                    files_fixed.add(fpath)
                    fix_count += removed

            print(f"  ✅ 已修复 {len(files_fixed)} 个文件，删除 {fix_count} 个高IoU {CLASS_NAMES[cls_low]} 标注")

    # 汇总
    print("\n" + "=" * 60)
    print("汇总")
    print("=" * 60)
    print(f"  检查的共现图片总数: {total_checked}")
    print(f"  高IoU标注对总数: {total_high_iou}")
    if args.fix:
        print(f"  已修复标注数: {fix_count}")
    else:
        if total_high_iou > 0:
            print(f"\n  使用 --fix 参数自动清理这些高IoU标注")


if __name__ == "__main__":
    main()
