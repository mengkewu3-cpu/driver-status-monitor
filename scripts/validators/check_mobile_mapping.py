import os
import random

# 抽样 mobile_detection 的原始标签，查看具体 ID 对应什么
labels_dir = 'E:/GraduationProject/datasets/roboflow_download/train/labels'
files = os.listdir(labels_dir)

print("=== mobile_detection 原始标签分析 ===\n")

# 收集每个 class ID 的样本
class_samples = {}
for f in files:
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        with open(path, 'r') as file:
            content = file.read().strip()
            lines = content.split('\n')
            for line in lines:
                parts = line.strip().split()
                if len(parts) >= 5:
                    cls = int(parts[0])
                    if cls not in class_samples:
                        class_samples[cls] = []
                    class_samples[cls].append(content[:200])

# 输出每个 class ID 的样本
for cls in sorted(class_samples.keys()):
    print(f"=== class ID {cls} ===")
    # 随机选一个样本显示
    sample = random.choice(class_samples[cls])
    print(f"样本: {sample[:150]}")
    print()
