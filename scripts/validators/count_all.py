import os

datasets = {
    'distracted_drive': 'E:/GraduationProject/datasets/distracted_drive',
    'driver_distraction': 'E:/GraduationProject/datasets/driver_distraction',
    'roboflow_download': 'E:/GraduationProject/datasets/roboflow_download',
    'merged_dataset': 'E:/GraduationProject/datasets/merged_dataset',
    'balanced_dataset': 'E:/GraduationProject/datasets/balanced_dataset',
}

print("=== 实际数据集文件数量统计 ===\n")

total_all = 0
for name, path in datasets.items():
    if not os.path.exists(path):
        print(f"{name}: 目录不存在")
        continue

    # 检查 train 目录下的图片数量
    train_images = f"{path}/train/images"
    train_labels = f"{path}/train/labels"

    img_count = 0
    lbl_count = 0

    if os.path.exists(train_images):
        img_count = len([f for f in os.listdir(train_images) if f.endswith(('.jpg', '.png', '.jpeg'))])

    if os.path.exists(train_labels):
        lbl_count = len([f for f in os.listdir(train_labels) if f.endswith('.txt')])

    print(f"{name}:")
    print(f"  train/images: {img_count}")
    print(f"  train/labels: {lbl_count}")
    total_all += img_count
    print()

print(f"总计 train 图片: {total_all}")
