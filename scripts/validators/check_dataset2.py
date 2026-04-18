import os
from collections import Counter

labels_dir = 'E:/GraduationProject/datasets/balanced_dataset/labels/train'

# 检查所有 oversample 文件
oversample_files = [f for f in os.listdir(labels_dir) if f.startswith('oversample')]
print(f"=== Oversample 文件分析 ({len(oversample_files)} 个) ===\n")

class_counts = Counter()
for f in oversample_files[:1000]:  # 检查前1000个
    path = os.path.join(labels_dir, f)
    with open(path, 'r') as file:
        for line in file:
            parts = line.strip().split()
            if parts:
                cls = int(parts[0])
                class_counts[cls] += 1

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']
print("Oversample 前1000个文件的类别分布:")
for i in range(8):
    print(f"  {i} {names[i]:12}: {class_counts[i]}")

# 检查非 oversample 文件
all_files = os.listdir(labels_dir)
non_oversample = [f for f in all_files if not f.startswith('oversample')]
print(f"\n=== 非 Oversample 文件分析 ({len(non_oversample)} 个) ===")

class_counts2 = Counter()
for f in non_oversample[:1000]:
    path = os.path.join(labels_dir, f)
    with open(path, 'r') as file:
        for line in file:
            parts = line.strip().split()
            if parts:
                cls = int(parts[0])
                class_counts2[cls] += 1

print("非 Oversample 前1000个文件的类别分布:")
for i in range(8):
    print(f"  {i} {names[i]:12}: {class_counts2[i]}")
