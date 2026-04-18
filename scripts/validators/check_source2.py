import os

datasets = {
    'distracted_drive': 'E:/GraduationProject/datasets/distracted_drive/train/labels',
    'driver_distraction': 'E:/GraduationProject/datasets/driver_distraction/train/labels',
    'mobile_detection': 'E:/GraduationProject/datasets/roboflow_download/train/labels'
}

names = ['awake', 'distracted', 'drowsy', 'drinking', 'head_drop', 'phone', 'smoking', 'yawn']

print("=== 各数据源原始类别分布 ===\n")

for name, labels_dir in datasets.items():
    if not os.path.exists(labels_dir):
        print(f"{name}: 目录不存在 - {labels_dir}")
        continue

    files = os.listdir(labels_dir)
    class_counts = {i: 0 for i in range(8)}
    class_files = {i: 0 for i in range(8)}

    for f in files:
        if f.endswith('.txt'):
            path = os.path.join(labels_dir, f)
            try:
                with open(path, 'r') as file:
                    classes_in_file = set()
                    for line in file:
                        parts = line.strip().split()
                        if parts:
                            cls = int(parts[0])
                            if 0 <= cls <= 7:
                                class_counts[cls] += 1
                                classes_in_file.add(cls)
                    for cls in classes_in_file:
                        class_files[cls] += 1
            except:
                pass

    total = sum(class_counts.values())
    print(f"--- {name} ({len(files)} 文件) ---")
    if total > 0:
        for i in range(8):
            pct = 100 * class_counts[i] / total
            print(f"  {i} {names[i]:12}: {class_counts[i]:4} 框, {class_files[i]:4} 文件 ({pct:5.1f}%)")
    else:
        print(f"  无有效标注文件")
    print()
