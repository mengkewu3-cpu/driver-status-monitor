import os
from collections import defaultdict

base = r"e:\GraduationProject\datasets\merged_dataset_v2\labels"
distribution = defaultdict(int)
invalid_lines = 0

for split in ["train", "valid", "test"]:
    split_dir = os.path.join(base, split)
    if not os.path.exists(split_dir): continue
    
    for lbl_file in os.listdir(split_dir):
        path = os.path.join(split_dir, lbl_file)
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split()
                    if parts:
                        class_id = int(parts[0])
                        distribution[class_id] += 1
        except Exception as e:
            invalid_lines += 1

print("\n=== 分类标签分布统计 ===")
total = sum(distribution.values())

# Sorted by class ID
for cls_id in sorted(distribution.keys()):
    count = distribution[cls_id]
    pct = (count / total) * 100 if total > 0 else 0
    print(f"[{cls_id}] : {count} 个标签占比: {pct:.2f}%")

print(f"\n总计有效标签数: {total}, 读取异常行: {invalid_lines}")
