import os
import random

# Fast check - only first 2000 files
labels_dir = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
files = os.listdir(labels_dir)[:2000]

class_total = {i: 0 for i in range(8)}
sources = {'distracted_drive': 0, 'driver_distraction': 0, 'mobile_detection': 0, 'other': 0}

for f in files:
    if f.endswith('.txt'):
        # Count sources
        if 'distracted_drive' in f:
            sources['distracted_drive'] += 1
        elif 'driver_distraction' in f:
            sources['driver_distraction'] += 1
        elif 'mobile_detection' in f:
            sources['mobile_detection'] += 1
        else:
            sources['other'] += 1

        # Count classes
        path = os.path.join(labels_dir, f)
        with open(path, 'r') as file:
            for line in file:
                parts = line.strip().split()
                if parts:
                    cls = int(parts[0])
                    if 0 <= cls <= 7:
                        class_total[cls] += 1

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("=== merged_dataset 前2000文件分析 ===\n")
print("数据来源:")
for k, v in sources.items():
    print(f"  {k}: {v}")

print("\n类别分布 (前2000文件):")
total = sum(class_total.values())
for i in range(8):
    pct = 100 * class_total[i] / total if total > 0 else 0
    print(f"  {i} {names[i]:12}: {class_total[i]:4} ({pct:5.1f}%)")

# Extrapolate to full dataset
print("\n=== 估算全部文件 ({len(os.listdir(labels_dir))}) ===")
multiplier = len(os.listdir(labels_dir)) / 2000
for i in range(8):
    est = int(class_total[i] * multiplier)
    pct = 100 * class_total[i] / total if total > 0 else 0
    print(f"  {i} {names[i]:12}: ~{est:5} ({pct:5.1f}%)")
