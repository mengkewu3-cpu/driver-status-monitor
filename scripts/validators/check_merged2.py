import os
import random

labels_dir = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
all_files = os.listdir(labels_dir)
total_files = len(all_files)

print(f"=== merged_dataset 分析 (共 {total_files} 个文件) ===\n")

# Random sample 3000 files
random.seed(42)
sample_files = random.sample(all_files, min(3000, total_files))

class_total = {i: 0 for i in range(8)}
sources = {'distracted_drive': 0, 'driver_distraction': 0, 'mobile_detection': 0, 'other': 0}

for f in sample_files:
    if f.endswith('.txt'):
        if 'distracted_drive' in f:
            sources['distracted_drive'] += 1
        elif 'driver_distraction' in f:
            sources['driver_distraction'] += 1
        elif 'mobile_detection' in f:
            sources['mobile_detection'] += 1
        else:
            sources['other'] += 1

        path = os.path.join(labels_dir, f)
        try:
            with open(path, 'r') as file:
                for line in file:
                    parts = line.strip().split()
                    if parts:
                        cls = int(parts[0])
                        if 0 <= cls <= 7:
                            class_total[cls] += 1
        except:
            pass

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("=== 数据来源统计 (随机抽样3000文件) ===")
for k, v in sources.items():
    pct = 100 * v / len(sample_files)
    print(f"  {k}: {v} ({pct:.1f}%)")

print(f"\n=== 类别分布 (基于 {len(sample_files)} 文件) ===")
total = sum(class_total.values())
for i in range(8):
    pct = 100 * class_total[i] / total if total > 0 else 0
    print(f"  {i} {names[i]:12}: {class_total[i]:5} ({pct:5.1f}%)")

# Check if smoking exists at all
print("\n=== smoking 专项检查 ===")
smoking_count = 0
smoking_files = []
for f in all_files[:5000]:
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        try:
            with open(path, 'r') as file:
                content = file.read()
                if '6 ' in content or content.startswith('6 '):
                    smoking_count += 1
                    if len(smoking_files) < 5:
                        smoking_files.append(f)
        except:
            pass

print(f"前5000文件中含 smoking(class=6) 的文件: {smoking_count}")

# Check different source prefixes
print("\n=== 各来源文件数量 ===")
prefixes = ['distracted_drive', 'driver_distraction', 'mobile_detection']
for prefix in prefixes:
    count = len([f for f in all_files if prefix in f])
    print(f"  {prefix}: {count}")
