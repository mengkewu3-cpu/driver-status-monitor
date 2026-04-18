"""
数据集均衡化脚本 — P0 优化

功能：
  1. 欠采样 awake：移除仅含 awake 标注的图片，将不均衡比从 20.9:1 降到 ~7:1
  2. 离线增强 yawn/smoking：对稀缺类别样本生成 3~5 倍变体

使用方式：
  python scripts/balance_dataset.py --dry-run       # 预览模式，不修改文件
  python scripts/balance_dataset.py --execute        # 正式执行

注意：执行前会自动在 backup/ 创建元数据备份
"""

import os
import sys
import json
import random
import shutil
import argparse
from pathlib import Path
from collections import defaultdict
from datetime import datetime

# 尝试导入增强库
try:
    from PIL import Image, ImageEnhance, ImageFilter
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("[WARN] PIL not found. Augmentation will be skipped. pip install Pillow")

import numpy as np

# ============ 配置 ============
DATASET_ROOT = Path(r"E:\GraduationProject\autodl_upload\merged_dataset_v2")
IMAGES_DIR = DATASET_ROOT / "images" / "train"
LABELS_DIR = DATASET_ROOT / "labels" / "train"
BACKUP_DIR = DATASET_ROOT / "backup_before_balance"

CLASS_NAMES = {0: "awake", 1: "distracted", 2: "fatigue", 3: "drinking",
               4: "phone", 5: "smoking", 6: "yawn"}

# 欠采样目标：保留多少张纯 awake 图片
# 当前纯 awake 约 10165 张单类图片中有大量纯 awake
# 目标：将 awake 总数从 13864 降到 ~4500，使 max/min 比从 20.9:1 降到 ~7:1
AWAKE_KEEP_RATIO = 0.35  # 保留 35% 的纯 awake 图片

# 增强目标倍数
YAWN_AUGMENT_FACTOR = 3      # yawn: 662 → ~2600
SMOKING_AUGMENT_FACTOR = 2   # smoking: 1504 → ~3000

RANDOM_SEED = 42


def scan_dataset():
    """扫描数据集，返回每个图片的类别信息"""
    print("扫描数据集...")
    file_classes = {}  # fname_stem -> set of class_ids
    file_labels = {}   # fname_stem -> list of label lines

    for label_file in LABELS_DIR.glob("*.txt"):
        stem = label_file.stem
        classes = set()
        lines = []
        with open(label_file, "r") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 5:
                    cls_id = int(parts[0])
                    classes.add(cls_id)
                    lines.append(line.strip())
        file_classes[stem] = classes
        file_labels[stem] = lines

    return file_classes, file_labels


def find_image_path(stem):
    """找到图片文件路径（支持 .jpg / .png / .jpeg）"""
    for ext in [".jpg", ".png", ".jpeg"]:
        p = IMAGES_DIR / (stem + ext)
        if p.exists():
            return p
    return None


def undersample_awake(file_classes, dry_run=True):
    """
    欠采样 awake：移除仅含 awake 标注的图片中的一部分
    只删除"纯 awake"（仅有 class 0 标注）的图片，保留含多类标注的
    """
    print("\n" + "=" * 60)
    print("P0-1: 欠采样 awake")
    print("=" * 60)

    # 找出纯 awake 图片（仅包含 class 0）
    pure_awake = [stem for stem, classes in file_classes.items()
                  if classes == {0}]
    # 含多类的 awake 图片
    multi_awake = [stem for stem, classes in file_classes.items()
                   if 0 in classes and len(classes) > 1]

    print(f"  纯 awake 图片: {len(pure_awake)}")
    print(f"  含 awake + 其他类别: {len(multi_awake)} (全部保留)")

    # 随机选择要移除的纯 awake 图片
    random.seed(RANDOM_SEED)
    random.shuffle(pure_awake)
    n_keep = int(len(pure_awake) * AWAKE_KEEP_RATIO)
    to_remove = pure_awake[n_keep:]
    to_keep = pure_awake[:n_keep]

    print(f"  保留纯 awake: {n_keep} ({AWAKE_KEEP_RATIO*100:.0f}%)")
    print(f"  移除纯 awake: {len(to_remove)}")

    # 预估移除后的 awake 总数
    # 保留的 awake = multi_awake 中的 awake 标注 + 保留的纯 awake 标注
    remaining_awake_annotations = 0
    for stem in to_keep:
        remaining_awake_annotations += 1  # 纯 awake 每张 1 个标注（简化）
    for stem in multi_awake:
        remaining_awake_annotations += 1  # 简化计算
    print(f"  预估剩余 awake 标注数: ~{remaining_awake_annotations}")

    if dry_run:
        print(f"\n  [DRY RUN] 将移除 {len(to_remove)} 张纯 awake 图片+标签")
        return to_remove

    # 执行删除
    removed_dir = BACKUP_DIR / "removed_awake"
    removed_dir.mkdir(parents=True, exist_ok=True)
    (removed_dir / "images").mkdir(exist_ok=True)
    (removed_dir / "labels").mkdir(exist_ok=True)

    removed_count = 0
    for stem in to_remove:
        # 移动标签
        label_path = LABELS_DIR / (stem + ".txt")
        if label_path.exists():
            shutil.move(str(label_path), str(removed_dir / "labels" / label_path.name))

        # 移动图片
        img_path = find_image_path(stem)
        if img_path and img_path.exists():
            shutil.move(str(img_path), str(removed_dir / "images" / img_path.name))

        removed_count += 1

    print(f"  [OK] removed {removed_count} pure awake samples to {removed_dir}")
    return to_remove


def augment_class(file_classes, file_labels, target_class, aug_factor, dry_run=True):
    """
    对指定稀缺类别做离线增强
    """
    cls_name = CLASS_NAMES[target_class]
    print(f"\n" + "=" * 60)
    print(f"P0-2: 增强 {cls_name} (class {target_class}), 目标 {aug_factor}x")
    print("=" * 60)

    if not HAS_PIL:
        print("  [SKIP] PIL not available, cannot augment")
        return []

    # 找出包含该类别的图片
    class_stems = [stem for stem, classes in file_classes.items()
                   if target_class in classes]
    print(f"  含 {cls_name} 的图片: {len(class_stems)}")
    print(f"  目标生成: {len(class_stems) * (aug_factor - 1)} 个增强样本")

    if dry_run:
        print(f"  [DRY RUN] 将生成 {len(class_stems) * (aug_factor - 1)} 个增强样本")
        return []

    generated = []
    aug_count = 0

    for stem in class_stems:
        img_path = find_image_path(stem)
        if img_path is None:
            continue

        label_path = LABELS_DIR / (stem + ".txt")
        if not label_path.exists():
            continue

        img = Image.open(img_path)
        with open(label_path, "r") as f:
            label_lines = f.read()

        # 生成 (aug_factor - 1) 个变体
        for i in range(1, aug_factor):
            new_stem = f"{stem}_aug{i}"
            new_img = apply_augmentation(img, i, target_class)

            # 保存增强图片
            new_img_path = IMAGES_DIR / (new_stem + img_path.suffix)
            new_img.save(str(new_img_path))

            # 复制标签（bbox 坐标在这些增强下不变）
            new_label_path = LABELS_DIR / (new_stem + ".txt")
            with open(new_label_path, "w") as f:
                f.write(label_lines)

            generated.append(new_stem)
            aug_count += 1

        if aug_count % 200 == 0 and aug_count > 0:
            print(f"    已生成 {aug_count} 个增强样本...")

    print(f"  [OK] generated {aug_count} augmented {cls_name} samples")
    return generated


def apply_augmentation(img, variant_id, target_class):
    """
    应用增强变换。不同 variant_id 使用不同增强组合。
    只使用不改变 bbox 位置的增强（颜色/亮度/模糊/噪声）。
    """
    random.seed(hash(str(img.size) + str(variant_id)))
    np.random.seed(abs(hash(str(img.size) + str(variant_id))) % (2**31))
    img = img.copy()

    if variant_id == 1:
        # 亮度 + 对比度变化
        brightness = random.uniform(0.6, 1.4)
        contrast = random.uniform(0.7, 1.3)
        img = ImageEnhance.Brightness(img).enhance(brightness)
        img = ImageEnhance.Contrast(img).enhance(contrast)

    elif variant_id == 2:
        # 色调偏移 + 轻微模糊
        color = random.uniform(0.7, 1.3)
        img = ImageEnhance.Color(img).enhance(color)
        if target_class != 5:  # smoking 不模糊（烟头太小）
            img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0.5, 1.5)))

    elif variant_id == 3:
        # 锐化 + 亮度微调
        img = ImageEnhance.Sharpness(img).enhance(random.uniform(1.5, 2.5))
        img = ImageEnhance.Brightness(img).enhance(random.uniform(0.8, 1.2))

    elif variant_id == 4:
        # 高斯噪声
        arr = np.array(img).astype(np.float32)
        noise = np.random.normal(0, 10, arr.shape)
        arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
        img = Image.fromarray(arr)

    return img


def count_classes(file_classes):
    """统计各类别标注数"""
    counts = defaultdict(int)
    for stem, classes in file_classes.items():
        for c in classes:
            counts[c] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description="数据集均衡化")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="预览模式")
    group.add_argument("--execute", action="store_true", help="正式执行")
    args = parser.parse_args()

    dry_run = args.dry_run

    print("=" * 60)
    print("  数据集均衡化工具")
    print(f"  模式: {'预览 (DRY RUN)' if dry_run else '** 正式执行 **'}")
    print(f"  数据集: {DATASET_ROOT}")
    print("=" * 60)

    # 扫描
    file_classes, file_labels = scan_dataset()
    print(f"\n总图片数: {len(file_classes)}")

    # 优化前统计
    print("\n--- 优化前类别分布 ---")
    before_counts = count_classes(file_classes)
    for c in range(7):
        print(f"  {c} {CLASS_NAMES[c]:12s}: {before_counts[c]:6d}")
    max_c = max(before_counts.values())
    min_c = min(before_counts.values())
    print(f"  不均衡比: {max_c/min_c:.1f}:1")

    # 备份元数据
    if not dry_run:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        meta = {
            "timestamp": datetime.now().isoformat(),
            "before_counts": {CLASS_NAMES[k]: v for k, v in before_counts.items()},
            "total_images": len(file_classes),
        }
        with open(BACKUP_DIR / "backup_metadata.json", "w") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)
        print(f"\n[OK] metadata backed up to {BACKUP_DIR}")

    # Step 1: 欠采样 awake
    removed = undersample_awake(file_classes, dry_run=dry_run)

    # 更新 file_classes（移除已删除的）
    if not dry_run:
        for stem in removed:
            file_classes.pop(stem, None)
            file_labels.pop(stem, None)

    # Step 2: 增强 yawn
    aug_yawn = augment_class(file_classes, file_labels, 6, YAWN_AUGMENT_FACTOR, dry_run=dry_run)

    # Step 3: 增强 smoking
    aug_smoking = augment_class(file_classes, file_labels, 5, SMOKING_AUGMENT_FACTOR, dry_run=dry_run)

    # 优化后预估
    print("\n" + "=" * 60)
    print("优化后预估")
    print("=" * 60)

    after_counts = dict(before_counts)
    if removed:
        # 移除的纯 awake 图片
        after_counts[0] -= len(removed)
    if aug_yawn:
        after_counts[6] += len(aug_yawn)
    elif dry_run:
        after_counts[6] += len([s for s, c in file_classes.items() if 6 in c]) * (YAWN_AUGMENT_FACTOR - 1)
    if aug_smoking:
        after_counts[5] += len(aug_smoking)
    elif dry_run:
        after_counts[5] += len([s for s, c in file_classes.items() if 5 in c]) * (SMOKING_AUGMENT_FACTOR - 1)

    for c in range(7):
        delta = after_counts[c] - before_counts[c]
        sign = "+" if delta > 0 else ""
        print(f"  {c} {CLASS_NAMES[c]:12s}: {before_counts[c]:6d} → {after_counts[c]:6d} ({sign}{delta})")

    max_c = max(after_counts.values())
    min_c = min(after_counts.values())
    print(f"  不均衡比: {max_c/min_c:.1f}:1 (原 {max(before_counts.values())/min(before_counts.values()):.1f}:1)")

    if dry_run:
        print("\n[DRY RUN 完成] 使用 --execute 参数正式执行")
    else:
        print("\n[OK] Dataset balancing complete!")
        print(f"   备份位置: {BACKUP_DIR}")
        print("   请重新运行 dataset_report 统计脚本验证结果")


if __name__ == "__main__":
    main()
