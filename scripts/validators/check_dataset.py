import os
from collections import Counter

labels_dir = 'E:/GraduationProject/datasets/balanced_dataset/labels/train'
files = os.listdir(labels_dir)[:500]  # 只检查前500个文件

class_counts = Counter()
file_samples = []

for f in files:
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        with open(path, 'r') as file:
            lines = file.readlines()
            for line in lines:
                parts = line.strip().split()
                if parts:
                    cls = int(parts[0])
                    class_counts[cls] += 1
            if lines:
                file_samples.append((f, lines[0].strip()))

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("=== 前500个文件的类别分布 ===")
for i in range(8):
    print(f"  {i} {names[i]:12}: {class_counts[i]}")

print("\n=== 样本标注 ===")
for fname, label in file_samples[:10]:
    cls_id = int(label.split()[0])
    print(f"  {fname[:50]}: class={cls_id} ({names[cls_id]})")

# 检查是否有 oversample 文件
oversample_count = len([f for f in os.listdir(labels_dir) if f.startswith('oversample')])
total_count = len(os.listdir(labels_dir))
print(f"\n=== Oversample 文件 ===")
print(f"  oversample_*: {oversample_count}")
print(f"  total files: {total_count}")
print(f"  比例: {100*oversample_count/total_count:.1f}%")
