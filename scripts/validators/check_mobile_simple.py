import os
from collections import Counter

merged_labels = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
roboflow_labels = 'E:/GraduationProject/datasets/roboflow_download/train/labels'

# 统计 merged_dataset 中 mobile_detection 的 class 分布
merged_mobile_classes = Counter()
orig_mobile_classes = Counter()

files = os.listdir(merged_labels)
mobile_files = [f for f in files if 'mobile_detection' in f and f.endswith('.txt')]

print(f"=== mobile_detection 文件数: {len(mobile_files)} ===\n")

# 统计 merged 中的 class
for f in mobile_files:
    path = os.path.join(merged_labels, f)
    with open(path, 'r') as file:
        for line in file:
            parts = line.strip().split()
            if parts:
                merged_mobile_classes[int(parts[0])] += 1

print("merged_dataset 中 mobile_detection 的 class 分布:")
for cls in sorted(merged_mobile_classes.keys()):
    print(f"  class {cls}: {merged_mobile_classes[cls]}")

# 统计原始中的 class
orig_files = os.listdir(roboflow_labels)
print(f"\n原始 mobile_detection 文件数: {len(orig_files)}")

# 抽样1000个统计
import random
random.seed(42)
sample_files = random.sample(orig_files, min(1000, len(orig_files)))

for f in sample_files:
    path = os.path.join(roboflow_labels, f)
    with open(path, 'r') as file:
        for line in file:
            parts = line.strip().split()
            if parts:
                orig_mobile_classes[int(parts[0])] += 1

print("\n原始 mobile_detection 抽样1000文件的 class 分布:")
for cls in sorted(orig_mobile_classes.keys()):
    # 按比例估算总数
    est_total = int(orig_mobile_classes[cls] * len(orig_files) / len(sample_files))
    print(f"  class {cls}: {orig_mobile_classes[cls]} (估算总数: {est_total})")
