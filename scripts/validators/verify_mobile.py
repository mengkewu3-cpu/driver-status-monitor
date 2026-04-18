import os

# 读取 mobile_detection 的原始标签，统计 class ID 分布
labels_dir = 'E:/GraduationProject/datasets/roboflow_download/train/labels'
files = os.listdir(labels_dir)

print("=== mobile_detection 原始标签 class ID 分布 ===\n")

class_ids = {}
for f in files[:1000]:  # 抽样1000个
    if f.endswith('.txt'):
        path = os.path.join(labels_dir, f)
        with open(path, 'r') as file:
            for line in file:
                parts = line.strip().split()
                if parts:
                    cls = int(parts[0])
                    class_ids[cls] = class_ids.get(cls, 0) + 1

for cls in sorted(class_ids.keys()):
    print(f"  class {cls}: {class_ids[cls]} 次")

print(f"\n结论: mobile_detection 标签使用 class ID 8-11")
print("但 data.yaml 只声明了 4 个类别 (0-3)")
print("merge 脚本检查 class_id < 4，所以 8-11 全部被跳过!")
