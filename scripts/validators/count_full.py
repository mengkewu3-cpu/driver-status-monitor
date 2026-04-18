import os

datasets = {
    'distracted_drive': 'E:/GraduationProject/datasets/distracted_drive',
    'driver_distraction': 'E:/GraduationProject/datasets/driver_distraction',
    'roboflow_download': 'E:/GraduationProject/datasets/roboflow_download',
    'merged_dataset': 'E:/GraduationProject/datasets/merged_dataset',
    'balanced_dataset': 'E:/GraduationProject/datasets/balanced_dataset',
}

print("=== 完整数据集统计 ===\n")

for name, base_path in datasets.items():
    if not os.path.exists(base_path):
        print(f"{name}: 目录不存在\n")
        continue

    print(f"--- {name} ---")

    # 检查各种可能路径结构
    total_images = 0
    total_labels = 0

    for split in ['train', 'valid', 'test']:
        # 图片路径变体
        for img_path in [f"{base_path}/train/images", f"{base_path}/images/train",
                         f"{base_path}/images/{split}", f"{base_path}/{split}/images"]:
            if os.path.exists(img_path):
                cnt = len([f for f in os.listdir(img_path) if f.endswith(('.jpg', '.png', '.jpeg'))])
                total_images += cnt
                print(f"  {img_path}: {cnt}")

        # 标签路径变体
        for lbl_path in [f"{base_path}/train/labels", f"{base_path}/labels/train",
                         f"{base_path}/labels/{split}", f"{base_path}/{split}/labels"]:
            if os.path.exists(lbl_path):
                cnt = len([f for f in os.listdir(lbl_path) if f.endswith('.txt')])
                total_labels += cnt

    print(f"  总计: images={total_images}, labels={total_labels}\n")
