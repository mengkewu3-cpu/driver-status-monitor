import os
from collections import Counter

labels_dir = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
files = os.listdir(labels_dir)

print(f"=== merged_dataset 分析 ({len(files)} 个文件) ===\n")

class_counts = Counter()
files_with_class = {i: [] for i in range(8)}

for f in files:
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        try:
            with open(path, 'r') as file:
                content = file.read()
                classes_in_file = set()
                for line in content.strip().split('\n'):
                    if line.strip():
                        parts = line.strip().split()
                        if parts:
                            cls = int(parts[0])
                            class_counts[cls] += 1
                            classes_in_file.add(cls)
                for cls in classes_in_file:
                    files_with_class[cls].append(f)
        except:
            pass

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("类别统计（标注框数量）:")
total = sum(class_counts.values())
for i in range(8):
    pct = 100 * class_counts[i] / total if total > 0 else 0
    print(f"  {i} {names[i]:12}: {class_counts[i]:5} ({pct:5.1f}%)")

print(f"\n含有该类别的文件数量（一个文件可能含多个类别）:")
for i in range(8):
    print(f"  {i} {names[i]:12}: {len(files_with_class[i]):5} 个文件")

# 检查数据来源
print("\n=== 数据来源分析 ===")
distracted_files = [f for f in files if 'distracted_drive' in f]
driver_distraction_files = [f for f in files if 'driver_distraction' in f]
mobile_files = [f for f in files if 'mobile_detection' in f]
roboflow_files = [f for f in files if 'roboflow' in f]

print(f"  distracted_drive: {len(distracted_files)}")
print(f"  driver_distraction: {len(driver_distraction_files)}")
print(f"  mobile_detection: {len(mobile_files)}")
print(f"  roboflow: {len(roboflow_files)}")

# 随机抽样检查标注内容
print("\n=== 随机抽样标注检查 ===")
import random
random.seed(42)
samples = random.sample(files, 5)

for f in samples:
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        with open(path, 'r') as file:
            content = file.read().strip()
            print(f"\n{f[:60]}:")
            for line in content.split('\n')[:3]:
                parts = line.split()
                if parts:
                    cls = int(parts[0])
                    coords = [float(p) for p in parts[1:5]]
                    print(f"  class={cls} ({names[cls]:12}), coords={[f'{c:.2f}' for c in coords]}")
