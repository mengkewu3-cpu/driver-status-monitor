import os
from collections import Counter

labels_dir = 'E:/GraduationProject/datasets/balanced_dataset/labels/train'
files = os.listdir(labels_dir)

print(f"检查 {len(files)} 个文件中的 smoking (class=6) 标注...\n")

smoking_files = []
class_total = Counter()

for i, f in enumerate(files):
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        try:
            with open(path, 'r') as file:
                content = file.read()
                for line in content.strip().split('\n'):
                    parts = line.strip().split()
                    if parts:
                        cls = int(parts[0])
                        class_total[cls] += 1
                        if cls == 6:  # smoking
                            smoking_files.append(f)
        except:
            pass

    if (i + 1) % 5000 == 0:
        print(f"  已检查 {i+1}/{len(files)} 文件...")

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("\n=== 全部文件的类别统计 ===")
total_boxes = sum(class_total.values())
for i in range(8):
    pct = 100 * class_total[i] / total_boxes if total_boxes > 0 else 0
    print(f"  {i} {names[i]:12}: {class_total[i]:6} ({pct:5.1f}%)")

print(f"\n  总标注框: {total_boxes}")
print(f"\n=== smoking 文件列表 (前20个) ===")
for f in smoking_files[:20]:
    print(f"  {f}")

print(f"\n=== smoking 总文件数: {len(smoking_files)} ===")

# 检查 mobile_detection 来源的文件
mobile_files = [f for f in files if 'mobile_detection' in f]
print(f"\n=== mobile_detection 来源文件: {len(mobile_files)} ===")

# 检查 distracted_drive 来源
distracted_files = [f for f in files if 'distracted_drive' in f]
print(f"=== distracted_drive 来源文件: {len(distracted_files)} ===")
