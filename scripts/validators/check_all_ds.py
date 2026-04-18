import os
from collections import Counter

datasets_info = {
    'distracted_drive': 'E:/GraduationProject/datasets/distracted_drive',
    'driver_distraction': 'E:/GraduationProject/datasets/driver_distraction',
    'drowsiness': 'E:/GraduationProject/datasets/drowsiness',
    'driver_behavior': 'E:/GraduationProject/datasets/driver_behavior',
}

print("=" * 70)
print("所有数据集完整信息")
print("=" * 70)

for name, path in datasets_info.items():
    print(f"\n{'='*70}")
    print(f"数据集: {name}")
    print(f"路径: {path}")
    print("="*70)

    # data.yaml
    yaml_path = f"{path}/data.yaml"
    if os.path.exists(yaml_path):
        print("\n[data.yaml]")
        with open(yaml_path, 'r') as f:
            print(f.read())

    # 图片和标签数量
    train_img = f"{path}/train/images"
    train_lbl = f"{path}/train/labels"

    img_count = 0
    lbl_count = 0

    if os.path.exists(train_img):
        files = os.listdir(train_img)
        img_count = len([f for f in files if f.endswith(('.jpg', '.png', '.jpeg'))])
        print(f"\n[train] 图片: {img_count}")

    if os.path.exists(train_lbl):
        lbl_count = len([f for f in os.listdir(train_lbl) if f.endswith('.txt')])
        print(f"[train] 标签: {lbl_count}")

    # 抽样检查 class ID 范围
    if os.path.exists(train_lbl):
        files = os.listdir(train_lbl)[:100]
        class_ids = Counter()
        for f in files:
            if f.endswith('.txt'):
                path_lbl = os.path.join(train_lbl, f)
                with open(path_lbl, 'r') as file:
                    for line in file:
                        parts = line.strip().split()
                        if parts:
                            class_ids[int(parts[0])] += 1

        if class_ids:
            print(f"\n[class ID 分布 (抽样100文件)]")
            for cls in sorted(class_ids.keys()):
                print(f"  class {cls}: {class_ids[cls]}")

print("\n" + "=" * 70)
print("merged_dataset 类别统计")
print("=" * 70)

merged_labels = 'E:/GraduationProject/datasets/merged_dataset/labels/train'
files = os.listdir(merged_labels)

class_counts = Counter()
for f in files:
    if f.endswith('.txt'):
        path = os.path.join(merged_labels, f)
        with open(path, 'r') as file:
            for line in file:
                parts = line.strip().split()
                if parts:
                    class_counts[int(parts[0])] += 1

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']
total = sum(class_counts.values())
for i in range(8):
    count = class_counts[i]
    pct = 100 * count / total if total > 0 else 0
    print(f"  {i} {names[i]:12}: {count:6} ({pct:5.1f}%)")
